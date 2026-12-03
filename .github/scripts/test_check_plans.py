"""Tests for check_plans.py. Run with: python3 -m pytest .github/scripts"""

from __future__ import annotations

import pathlib
import shutil

import check_plans
import pytest
import yaml

REPO = pathlib.Path(__file__).resolve().parents[2]
EXEMPLAR = "ProcyonAnalyses/Inclusive/NeutralCurrentReducedCrossSection"


@pytest.fixture
def root(tmp_path: pathlib.Path) -> pathlib.Path:
    """A copy of the repository's checked content, free to be broken."""
    for name in ("README.md", "schema", "Template", "ProcyonAnalyses", "Completed", "StackRequests"):
        src = REPO / name
        if src.is_dir():
            shutil.copytree(src, tmp_path / name)
        else:
            shutil.copy(src, tmp_path / name)
    shutil.copytree(REPO / ".github" / "ISSUE_TEMPLATE", tmp_path / ".github" / "ISSUE_TEMPLATE")
    return tmp_path


def edit_yaml(root: pathlib.Path, mutate) -> None:
    path = root / EXEMPLAR / "analysis.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    mutate(data)
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def errors_after(root: pathlib.Path, mutate) -> str:
    edit_yaml(root, mutate)
    return "\n".join(check_plans.run(root))


def test_repository_is_clean():
    assert check_plans.run(REPO) == []


def test_copy_is_clean(root):
    assert check_plans.run(root) == []


def test_schema_violation_is_reported(root):
    out = errors_after(root, lambda d: d["environment"]["container"].update(digest="latest"))
    assert "digest" in out and "does not match" in out


def test_unknown_key_is_rejected(root):
    assert "Additional properties" in errors_after(root, lambda d: d.update(notes="x"))


def test_id_must_match_directory(root):
    out = errors_after(root, lambda d: d.update(id="Inclusive/SomethingElse"))
    assert "is not the directory path" in out


def test_title_must_match_readme_heading(root):
    assert "README heading is not" in errors_after(root, lambda d: d.update(title="Other"))


def test_target_missing_from_readme(root):
    def add(d):
        d["targets"].append({"id": "T9.1", "title": "Extra", "tier": "simulation",
                             "deliverables": [{"id": "extra_table", "kind": "table"}]})
    out = errors_after(root, add)
    assert "target T9.1 is in analysis.yaml but not in the README" in out
    assert "deliverable `extra_table` is not defined in the README" in out


def test_target_missing_from_yaml(root):
    out = errors_after(root, lambda d: d["targets"].pop())
    assert "is in the README but not in analysis.yaml" in out


def test_duplicate_target(root):
    out = errors_after(root, lambda d: d["targets"].append(dict(d["targets"][0])))
    assert "duplicate target id T0.1" in out


def test_unknown_dependency(root):
    out = errors_after(root, lambda d: d["targets"][1].update(depends_on=["T7.7"]))
    assert "depends on unknown target T7.7" in out


def test_unknown_cross_plan_dependency(root):
    out = errors_after(root, lambda d: d["targets"][1].update(depends_on=["Inclusive/Nope:T0.1"]))
    assert "depends on unknown target Inclusive/Nope:T0.1" in out


def test_cross_plan_dependency_resolves(root):
    other = root / "ProcyonAnalyses" / "Inclusive" / "Other"
    shutil.copytree(root / EXEMPLAR, other)
    path = other / "analysis.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["id"] = "Inclusive/Other"
    data["targets"][0]["depends_on"] = ["Inclusive/NeutralCurrentReducedCrossSection:T0.1"]
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert check_plans.run(root, fix=True) == []


def test_target_tier_must_be_a_plan_tier(root):
    out = errors_after(root, lambda d: d.update(tiers=["simulation"]))
    assert "not one of the plan's tiers" in out


def test_data_tier_requires_blinding(root):
    out = errors_after(root, lambda d: d["tiers"].append("data"))
    assert "'blinding' is a required property" in out


def test_systematic_references_must_resolve(root):
    def break_refs(d):
        d["systematics"][0]["size_from_assumption"] = "nonexistent"
        d["systematics"][-1]["size_from_target"] = "T8.8"
    out = errors_after(root, break_refs)
    assert "unknown assumption nonexistent" in out
    assert "unknown target T8.8" in out


def test_undefined_acceptance_quantity(root):
    def add(d):
        d["targets"][0]["acceptance"].append(
            {"quantity": "undefined_quantity", "relation": ">", "value": 0})
    assert "acceptance quantity `undefined_quantity` is not defined" in errors_after(root, add)


def test_missing_yaml_is_reported(root):
    (root / EXEMPLAR / "analysis.yaml").unlink()
    assert any("missing analysis.yaml" in e for e in check_plans.run(root))


def test_stale_lists_are_detected_and_fixed(root):
    """Flipping the exemplar's status, whichever it is, makes the generated list stale."""
    path = root / EXEMPLAR / "analysis.yaml"
    before = yaml.safe_load(path.read_text(encoding="utf-8"))["status"]
    after = "draft" if before == "active" else "active"
    edit_yaml(root, lambda d: d.update(status=after))
    assert any("plan list is stale" in e for e in check_plans.run(root))
    assert check_plans.run(root, fix=True) == []
    listed_as_draft = "— *draft*" in (root / "README.md").read_text(encoding="utf-8")
    assert listed_as_draft == (after == "draft")
    assert check_plans.run(root) == []


def test_new_plan_enters_dropdowns(root):
    other = root / "ProcyonAnalyses" / "SemiInclusive" / "Another"
    shutil.copytree(root / EXEMPLAR, other)
    path = other / "analysis.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["id"] = "SemiInclusive/Another"
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert any("dropdown is stale" in e for e in check_plans.run(root))
    assert check_plans.run(root, fix=True) == []
    for name in check_plans.DROPDOWN_TEMPLATES:
        text = (root / ".github" / "ISSUE_TEMPLATE" / name).read_text(encoding="utf-8")
        assert "        - SemiInclusive/Another\n" in text
        assert yaml.safe_load(text)["body"][1]["attributes"]["options"] == [
            "Inclusive/NeutralCurrentReducedCrossSection", "SemiInclusive/Another"]


def test_area_without_readme(root):
    (root / "ProcyonAnalyses" / "Orphan").mkdir()
    assert any("area has no README.md" in e for e in check_plans.run(root))


# --- the register of stack requests ------------------------------------------------------------

PLAN = "Inclusive/NeutralCurrentReducedCrossSection"
UPSTREAM = "https://github.com/eic/EICrecon/issues/1"


def request(**changes) -> dict:
    entry = {"id": "electron-finder", "title": "Scattered-electron finder", "home": "EICrecon",
             "status": "proposed", "plans": [PLAN]}
    entry.update(changes)
    return {key: value for key, value in entry.items() if value is not None}


def requests_errors(root: pathlib.Path, *entries: dict) -> str:
    path = root / "StackRequests" / "requests.yaml"
    path.write_text(yaml.safe_dump({"schema_version": 1, "requests": list(entries)}), encoding="utf-8")
    return "\n".join(check_plans.run(root))


@pytest.mark.parametrize("entry", [
    request(),
    request(status="requested", upstream=UPSTREAM),
    request(status="accepted", upstream=UPSTREAM, notes="planned for the next release"),
    request(status="delivered", upstream=UPSTREAM, delivered_in="EICrecon v1.40.0; eic_xl 27.01.0-stable"),
    request(status="declined", upstream=UPSTREAM, notes="out of scope for the reconstruction"),
    request(status="withdrawn", notes="the plan no longer needs it"),
    request(home="other", notes="belongs in the algorithms library"),
])
def test_wellformed_requests_are_accepted(root, entry):
    assert requests_errors(root, entry) == ""


@pytest.mark.parametrize("entry, fragment", [
    (request(id="Electron_Finder"), "does not match"),
    (request(home="Geant4"), "is not one of"),
    (request(status="filed"), "is not one of"),
    (request(plans=[]), "should be non-empty"),
    (request(owner="someone"), "Additional properties"),
    (request(upstream="see the tracker"), "does not match"),
    (request(upstream=UPSTREAM), "should not be valid"),                    # proposed: nothing is filed yet
    (request(status="requested"), "'upstream' is a required property"),
    (request(status="delivered", upstream=UPSTREAM), "'delivered_in' is a required property"),
    (request(status="accepted", upstream=UPSTREAM, delivered_in="v1"), "should not be valid"),
    (request(status="declined", upstream=UPSTREAM), "'notes' is a required property"),
    (request(status="withdrawn"), "'notes' is a required property"),
])
def test_malformed_requests_are_rejected(root, entry, fragment):
    out = requests_errors(root, entry)
    assert "StackRequests/requests.yaml" in out and fragment in out


def test_request_ids_are_unique_and_ordered(root):
    assert "appears more than once" in requests_errors(root, request(), request())
    out = requests_errors(root, request(id="b-second"), request(id="a-first"))
    assert "not ordered by id" in out


def test_a_request_names_plans_that_exist(root):
    out = requests_errors(root, request(plans=[PLAN, "Inclusive/NoSuchPlan"]))
    assert out == ("StackRequests/requests.yaml: request electron-finder names the plan "
                   "Inclusive/NoSuchPlan, which does not exist")


def test_the_register_must_exist_and_parse(root):
    path = root / "StackRequests" / "requests.yaml"
    path.write_text("requests: [", encoding="utf-8")
    assert "not valid YAML" in "\n".join(check_plans.run(root))
    path.unlink()
    assert "StackRequests/requests.yaml: missing" in check_plans.run(root)
