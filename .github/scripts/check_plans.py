#!/usr/bin/env python3
"""Validate the analysis plans and keep the generated lists in sync.

The source of truth is the directory tree: an *area* is a directory under `ProcyonAnalyses/`
with a `README.md`, and a *plan* is a subdirectory of an area holding a `README.md` and an
`analysis.yaml`. This script checks, for every plan:

  * `analysis.yaml` validates against `schema/analysis.schema.json`;
  * its `id` is the plan's `<Area>/<AnalysisName>` path and its `title` is the README heading;
  * target and deliverable identifiers are unique, and every reference resolves: a target's
    `depends_on`, a systematic's `size_from_target` and `size_from_assumption`, and the tiers
    of targets and datasets;
  * the README and `analysis.yaml` name the same targets, and the README names every
    deliverable and every acceptance quantity, so that neither file can carry an item the
    other does not define.

It checks the register of stack requests, `StackRequests/requests.yaml`, against
`schema/stack-requests.schema.json`: its entries are ordered by a unique `id`, and every plan an
entry names exists. A plan's `stack` block is checked against the register: each entry names a
request that lists the plan, and runs the stack's version only where the register records that
the pinned container or campaign carries it.

It also checks the lists derived from the tree: the plan list in the root `README.md` (between
the `plans:begin` / `plans:end` markers) and the `plan` dropdown of the issue templates. GitHub
issue forms are static YAML, so the copies cannot be removed, but they can be checked and
regenerated.

Run with no arguments to check (exit 1 on any problem); run with `--fix` to regenerate the
derived lists. `--fix` never edits a plan.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

import jsonschema
import yaml

PLANS_DIRNAME = "ProcyonAnalyses"
COMPLETED_DIRNAME = "Completed"
LIST_BEGIN = "<!-- plans:begin -->"
LIST_END = "<!-- plans:end -->"
DROPDOWN_TEMPLATES = ("1-intention.yml", "2-plan-issue.yml")
STACK_REQUESTS = "StackRequests/requests.yaml"
STACK_REQUESTS_SCHEMA = "schema/stack-requests.schema.json"
HEADING_PREFIX = "# Analysis plan: "

_TARGET_TOKEN = re.compile(r"\bT[0-9]+\.[0-9]+\b")
_VERSION = re.compile(r"[0-9]+(?:\.[0-9]+)*")
# The campaign tag of a dataset identifier: `…/RECO/26.07.1/…` or `…/FULL/26.07.1/…`.
_CAMPAIGN = re.compile(r"/(?:RECO|FULL)/([0-9]+(?:\.[0-9]+)*)/")
# The delivery stages of a stack request, in the order they are reached.
STAGES = ("released", "in_container", "in_campaign")
# The `plan` dropdown's options: the run of `        - Name` lines after `options:` under
# `id: plan`. The `(?!^  - )` bound keeps the search inside that one form field.
_OPTIONS_BLOCK = re.compile(
    r"(?m)^(?P<indent> *)id: plan\n(?:(?!^  - )[\s\S])*?^ *options:\n(?P<options>(?: *- .*\n)+)"
)


class Plan:
    """One plan directory: `<root>/<base>/<Area>/<AnalysisName>/`."""

    def __init__(self, directory: pathlib.Path, base: pathlib.Path):
        self.directory = directory
        self.path_id = f"{directory.parent.name}/{directory.name}"
        self.relative = directory.relative_to(base.parent).as_posix()
        self.readme = directory / "README.md"
        self.yaml_path = directory / "analysis.yaml"
        self.data: dict | None = None


def heading(readme: pathlib.Path) -> str:
    """The text of a README's first `# ` heading, or '' if it has none."""
    for line in readme.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def areas(root: pathlib.Path) -> list[pathlib.Path]:
    base = root / PLANS_DIRNAME
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir() and (p / "README.md").is_file())


def discover(root: pathlib.Path, dirname: str) -> list[Plan]:
    """Every plan directory two levels below `<root>/<dirname>/`: a subdirectory of an area
    that holds a `README.md` or an `analysis.yaml` (a plan missing one of them is reported)."""
    base = root / dirname
    plans = []
    if not base.is_dir():
        return plans
    for area in sorted(p for p in base.iterdir() if p.is_dir()):
        for child in sorted(p for p in area.iterdir() if p.is_dir()):
            if (child / "README.md").is_file() or (child / "analysis.yaml").is_file():
                plans.append(Plan(child, base))
    return plans


def load(plan: Plan, validator: jsonschema.Draft202012Validator) -> list[str]:
    """Parse and schema-validate one plan's `analysis.yaml`; sets `plan.data` when it parses."""
    where = plan.relative
    errors = []
    for required in (plan.readme, plan.yaml_path):
        if not required.is_file():
            errors.append(f"{where}: missing {required.name}")
    if not plan.yaml_path.is_file():
        return errors
    try:
        data = yaml.safe_load(plan.yaml_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return errors + [f"{where}/analysis.yaml: not valid YAML: {exc}"]
    if not isinstance(data, dict):
        return errors + [f"{where}/analysis.yaml: top level must be a mapping"]
    plan.data = data
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        location = "/".join(str(p) for p in err.absolute_path) or "(top level)"
        errors.append(f"{where}/analysis.yaml: {location}: {err.message}")
    return errors


def _duplicates(items: list[str]) -> list[str]:
    seen, dup = set(), []
    for item in items:
        if item in seen and item not in dup:
            dup.append(item)
        seen.add(item)
    return dup


def version(text: object) -> tuple[int, ...] | None:
    """The leading dotted number of a tag (`26.12.0-stable` -> (26, 12, 0)), or None."""
    match = _VERSION.match(text) if isinstance(text, str) else None
    return tuple(int(part) for part in match.group().split(".")) if match else None


def check_stack(data: dict, target_ids: list[str], requests: dict[str, dict] | None, path_id: str) -> list[str]:
    """A plan's `stack` block against its own targets and pins, and against the register.

    The block pre-registers how each analysis-level stand-in gives way to the stack. What it says
    the targets run must be something the register records as delivered, in a container or a
    campaign the plan pins. `requests` is None when the register itself is malformed; its errors
    are reported once, there, and nothing here is checked against it."""
    errors = []
    entries = [entry for entry in data.get("stack", []) if isinstance(entry, dict)]
    for dup in _duplicates([entry.get("request") for entry in entries if isinstance(entry.get("request"), str)]):
        errors.append(f"stack request {dup} appears more than once")
    container = version(data.get("environment", {}).get("container", {}).get("tag"))
    campaigns = [
        version(match.group(1))
        for dataset in data.get("datasets", [])
        if isinstance(dataset, dict) and isinstance(dataset.get("identifier"), str)
        for match in _CAMPAIGN.finditer(dataset["identifier"])
    ]
    for entry in entries:
        name = entry.get("request")
        for target in entry.get("targets", []):
            if target not in target_ids:
                errors.append(f"stack request {name} names unknown target {target}")
        if requests is None:
            continue
        request = requests.get(name)
        if request is None:
            errors.append(f"stack request {name} is not in {STACK_REQUESTS}")
            continue
        if path_id not in request.get("plans", []):
            errors.append(f"stack request {name} does not list this plan in {STACK_REQUESTS}")
        status, delivery = request.get("status"), request.get("delivery", {})
        reached = STAGES.index(status) if status in STAGES else -1
        source = entry.get("source")
        needed = {"in_workflow": "in_container", "campaign": "in_campaign"}.get(source)
        if needed is not None and reached < STAGES.index(needed):
            errors.append(
                f"stack request {name}: source is {source}, but the register records the request as "
                f"{status}, not yet {needed}"
            )
            continue
        if entry.get("cross_check") is True and reached < STAGES.index("in_container"):
            errors.append(
                f"stack request {name}: cross_check needs the stack's version, but the register records "
                f"the request as {status}"
            )
            continue
        runs_stack = source in ("in_workflow", "campaign") or entry.get("cross_check") is True
        carried = version(delivery.get("in_container"))
        if runs_stack and source != "campaign" and carried and container and container < carried:
            errors.append(
                f"stack request {name}: the plan pins a container older than "
                f"{delivery['in_container']}, the first that carries the capability"
            )
        carried = version(delivery.get("in_campaign"))
        if source == "campaign" and carried and not any(tag and tag >= carried for tag in campaigns):
            errors.append(
                f"stack request {name}: no dataset of the plan is from campaign "
                f"{delivery['in_campaign']} or later, the first that carries the capability"
            )
    return errors


def check_plan(plan: Plan, known_targets: dict[str, set[str]], requests: dict[str, dict] | None) -> list[str]:
    """Cross-checks that the schema cannot express. `known_targets` maps every plan id (active
    or completed) to its target ids, for resolving cross-plan dependencies; `requests` is the
    register of stack requests by id."""
    data, where = plan.data, plan.relative
    if data is None:
        return []
    errors = []

    def err(message: str) -> None:
        errors.append(f"{where}: {message}")

    if data.get("id") != plan.path_id:
        err(f"analysis.yaml id {data.get('id')!r} is not the directory path {plan.path_id!r}")

    targets = [t for t in data.get("targets", []) if isinstance(t, dict)]
    target_ids = [t.get("id") for t in targets if isinstance(t.get("id"), str)]
    for dup in _duplicates(target_ids):
        err(f"duplicate target id {dup}")
    deliverables = [
        d.get("id")
        for t in targets
        for d in t.get("deliverables", [])
        if isinstance(d, dict) and isinstance(d.get("id"), str)
    ]
    for dup in _duplicates(deliverables):
        err(f"duplicate deliverable id {dup}")
    quantities = [
        a.get("quantity")
        for t in targets
        for a in t.get("acceptance", [])
        if isinstance(a, dict) and isinstance(a.get("quantity"), str)
    ]
    equivalences = [
        c.get("quantity")
        for s in data.get("stack", [])
        if isinstance(s, dict)
        for c in s.get("equivalence", [])
        if isinstance(c, dict) and isinstance(c.get("quantity"), str)
    ]
    for dup in _duplicates(quantities + equivalences):
        err(f"duplicate acceptance or equivalence quantity {dup}")
    for message in check_stack(data, target_ids, requests, plan.path_id):
        err(message)
    for key_list, what in (
        ([d.get("key") for d in data.get("datasets", []) if isinstance(d, dict)], "dataset"),
        ([a.get("key") for a in data.get("assumptions", []) if isinstance(a, dict)], "assumption"),
        ([s.get("key") for s in data.get("systematics", []) if isinstance(s, dict)], "systematic"),
        ([e.get("key") for e in data.get("external_inputs", []) if isinstance(e, dict)],
         "external input"),
    ):
        for dup in _duplicates([k for k in key_list if isinstance(k, str)]):
            err(f"duplicate {what} key {dup}")

    tiers = set(data.get("tiers", []))
    for t in targets:
        if t.get("tier") not in tiers:
            err(f"target {t.get('id')} has tier {t.get('tier')!r}, not one of the plan's tiers")
        for dep in t.get("depends_on", []):
            if not isinstance(dep, str):
                continue
            plan_id, _, target = dep.rpartition(":")
            if not plan_id:
                if target == t.get("id"):
                    err(f"target {target} depends on itself")
                elif target not in target_ids:
                    err(f"target {t.get('id')} depends on unknown target {target}")
            elif target not in known_targets.get(plan_id, set()):
                err(f"target {t.get('id')} depends on unknown target {dep}")
    for d in data.get("datasets", []):
        if isinstance(d, dict) and d.get("tier") not in tiers:
            err(f"dataset {d.get('key')} has tier {d.get('tier')!r}, not one of the plan's tiers")

    assumption_keys = {a.get("key") for a in data.get("assumptions", []) if isinstance(a, dict)}
    for s in data.get("systematics", []):
        if not isinstance(s, dict):
            continue
        if "size_from_target" in s and s["size_from_target"] not in target_ids:
            err(f"systematic {s.get('key')} takes its size from unknown target "
                f"{s['size_from_target']}")
        if "size_from_assumption" in s and s["size_from_assumption"] not in assumption_keys:
            err(f"systematic {s.get('key')} takes its size from unknown assumption "
                f"{s['size_from_assumption']}")

    if plan.readme.is_file():
        text = plan.readme.read_text(encoding="utf-8")
        expected = HEADING_PREFIX + str(data.get("title", ""))
        if "# " + heading(plan.readme) != expected:
            err(f"README heading is not {expected!r}")
        in_readme = set(_TARGET_TOKEN.findall(text))
        for missing in sorted(set(target_ids) - in_readme):
            err(f"target {missing} is in analysis.yaml but not in the README")
        for extra in sorted(in_readme - set(target_ids)):
            err(f"target {extra} is in the README but not in analysis.yaml")
        for name in deliverables:
            if f"`{name}`" not in text:
                err(f"deliverable `{name}` is not defined in the README")
        for name in quantities:
            if f"`{name}`" not in text:
                err(f"acceptance quantity `{name}` is not defined in the README")
        for name in equivalences:
            if f"`{name}`" not in text:
                err(f"equivalence quantity `{name}` is not defined in the README")
    return errors


def render_list(root: pathlib.Path, plans: list[Plan]) -> str:
    """The generated plan list of the root README: one section per area, in directory order."""
    lines = []
    for area in areas(root):
        rel = area.relative_to(root).as_posix()
        lines += ["", f"### [{heading(area / 'README.md') or area.name}]({rel}/README.md)", ""]
        mine = [p for p in plans if p.directory.parent == area and p.data is not None]
        if not mine:
            lines.append("No plans yet.")
        for p in mine:
            title = p.data.get("title", p.directory.name)
            status = p.data.get("status", "draft")
            suffix = " — *draft*" if status == "draft" else ""
            lines.append(f"- [{title}]({p.relative}/README.md){suffix}")
    return "\n".join(lines).strip("\n")


def sync_readme(root: pathlib.Path, plans: list[Plan], fix: bool) -> list[str]:
    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8")
    if text.count(LIST_BEGIN) != 1 or text.count(LIST_END) != 1:
        return [f"README.md: expected exactly one {LIST_BEGIN} and one {LIST_END}"]
    head, rest = text.split(LIST_BEGIN)
    _, tail = rest.split(LIST_END)
    new = f"{head}{LIST_BEGIN}\n{render_list(root, plans)}\n{LIST_END}{tail}"
    if new == text:
        return []
    if fix:
        readme.write_text(new, encoding="utf-8")
        return []
    return ["README.md: the plan list is stale; run check_plans.py --fix"]


def sync_dropdowns(root: pathlib.Path, plans: list[Plan], fix: bool) -> list[str]:
    errors = []
    ids = sorted(p.path_id for p in plans if p.data is not None)
    for name in DROPDOWN_TEMPLATES:
        path = root / ".github" / "ISSUE_TEMPLATE" / name
        if not path.is_file():
            errors.append(f".github/ISSUE_TEMPLATE/{name}: missing")
            continue
        text = path.read_text(encoding="utf-8")
        match = _OPTIONS_BLOCK.search(text)
        if match is None:
            errors.append(f".github/ISSUE_TEMPLATE/{name}: no `id: plan` dropdown found")
            continue
        if not ids:
            continue  # an issue form cannot have an empty dropdown; leave it as it is
        indent = re.match(r" *", match.group("options")).group(0)
        options = "".join(f"{indent}- {i}\n" for i in ids)
        if options == match.group("options"):
            continue
        if fix:
            new = text[: match.start("options")] + options + text[match.end("options"):]
            path.write_text(new, encoding="utf-8")
        else:
            errors.append(f".github/ISSUE_TEMPLATE/{name}: the plan dropdown is stale; "
                          "run check_plans.py --fix")
    return errors


def check_stack_requests(root: pathlib.Path, plan_ids: set[str]) -> tuple[dict[str, dict] | None, list[str]]:
    """The register of stack requests is well-formed, ordered by unique id, and names real plans.

    Returns the requests by id, or None when the register is malformed, and the errors."""
    requests, errors = _stack_requests(root, plan_ids)
    return (None if errors else {request["id"]: request for request in requests}), errors


def _stack_requests(root: pathlib.Path, plan_ids: set[str]) -> tuple[list[dict], list[str]]:
    path = root / STACK_REQUESTS
    if not path.is_file():
        return [], [f"{STACK_REQUESTS}: missing"]
    schema = json.loads((root / STACK_REQUESTS_SCHEMA).read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [], [f"{STACK_REQUESTS}: not valid YAML: {exc}"]
    found = sorted(jsonschema.Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.absolute_path))
    if found:
        return [], [
            f"{STACK_REQUESTS}: {'/'.join(str(part) for part in err.absolute_path) or '(top level)'}: {err.message}"
            for err in found
        ]
    errors = []
    ids = [request["id"] for request in data["requests"]]
    for dup in _duplicates(ids):
        errors.append(f"{STACK_REQUESTS}: request id {dup} appears more than once")
    if ids != sorted(ids):
        errors.append(f"{STACK_REQUESTS}: requests are not ordered by id")
    for request in data["requests"]:
        for plan in request["plans"]:
            if plan not in plan_ids:
                errors.append(f"{STACK_REQUESTS}: request {request['id']} names the plan {plan}, which does not exist")
        delivery = request.get("delivery", {})
        reached = [stage for stage in STAGES if stage in delivery]
        if request["status"] in STAGES and reached and reached[-1] != request["status"]:
            errors.append(
                f"{STACK_REQUESTS}: request {request['id']} has status {request['status']}, "
                f"but its delivery reaches {reached[-1]}"
            )
    return data["requests"], errors


def run(root: pathlib.Path, fix: bool = False) -> list[str]:
    schema = json.loads((root / "schema" / "analysis.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)

    errors = []
    active = discover(root, PLANS_DIRNAME)
    completed = discover(root, COMPLETED_DIRNAME)
    for plan in active + completed:
        errors += load(plan, validator)
    for area in sorted(p for p in (root / PLANS_DIRNAME).iterdir() if p.is_dir()):
        if not (area / "README.md").is_file():
            errors.append(f"{area.relative_to(root).as_posix()}: area has no README.md")
    for dup in _duplicates([p.path_id for p in active + completed]):
        errors.append(f"plan id {dup} exists more than once (active and completed)")

    known = {
        p.path_id: {t["id"] for t in p.data.get("targets", [])
                    if isinstance(t, dict) and isinstance(t.get("id"), str)}
        for p in active + completed
        if p.data is not None
    }
    requests, request_errors = check_stack_requests(root, {p.path_id for p in active + completed})
    for plan in active + completed:
        errors += check_plan(plan, known, requests)
    errors += request_errors

    template = root / "Template" / "analysis.yaml"
    if template.is_file():
        try:
            data = yaml.safe_load(template.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"Template/analysis.yaml: not valid YAML: {exc}")
        else:
            for err in validator.iter_errors(data):
                errors.append(f"Template/analysis.yaml: {err.message}")

    errors += sync_readme(root, active, fix)
    errors += sync_dropdowns(root, active, fix)
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--fix", action="store_true", help="regenerate the derived lists")
    parser.add_argument("--root", type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parents[2])
    args = parser.parse_args(argv)
    errors = run(args.root, fix=args.fix)
    for message in errors:
        print(f"error: {message}", file=sys.stderr)
    if errors:
        print(f"{len(errors)} problem(s) found.", file=sys.stderr)
        return 1
    print("All analysis plans are valid and the generated lists are current.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
