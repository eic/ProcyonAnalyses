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
    request(status="accepted", upstream=UPSTREAM, provides={"version": "1.44.0", "collections": ["TruthBorn"]}),
    request(status="released", upstream=UPSTREAM, delivery={"released": "EICrecon v1.44.0"}),
    request(status="in_container", upstream=UPSTREAM,
            delivery={"released": "EICrecon v1.44.0", "in_container": "26.12.0-stable"}),
    request(status="in_container", upstream=UPSTREAM, home="container", delivery={"in_container": "26.12.0-stable"}),
    request(status="in_campaign", upstream=UPSTREAM,
            delivery={"released": "EICrecon v1.44.0", "in_container": "26.12.0-stable", "in_campaign": "26.12.0"}),
    request(status="in_campaign", upstream=UPSTREAM, home="campaign", delivery={"in_campaign": "26.12.0"}),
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
    (request(status="delivered", upstream=UPSTREAM), "is not one of"),
    (request(status="released", upstream=UPSTREAM), "'delivery' is a required property"),
    (request(status="accepted", upstream=UPSTREAM, delivery={"released": "v1"}), "should not be valid"),
    (request(status="released", upstream=UPSTREAM, delivery={"in_container": "26.12.0-stable"}),
     "'released' is a required property"),
    (request(status="released", upstream=UPSTREAM, delivery={"released": "v1", "in_container": "26.12.0-stable"}),
     "should not be valid"),
    (request(status="in_container", upstream=UPSTREAM, delivery={"released": "v1"}),
     "'in_container' is a required property"),
    (request(status="in_container", upstream=UPSTREAM, delivery={"in_container": "26.12.0-stable", "in_campaign": "1"}),
     "should not be valid"),
    (request(status="in_campaign", upstream=UPSTREAM, delivery={"in_container": "26.12.0-stable"}),
     "'in_campaign' is a required property"),
    (request(status="in_container", upstream=UPSTREAM, delivery={"in_container": "latest"}), "does not match"),
    (request(status="accepted", upstream=UPSTREAM, provides={}), "should be non-empty"),
    (request(status="accepted", upstream=UPSTREAM, provides={"version": "v1.44.0"}), "does not match"),
    (request(status="accepted", upstream=UPSTREAM, provides={"collections": ["two words"]}), "does not match"),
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


# --- a plan's stack block: the pre-registered transition of a stand-in ---------------------------

def transition(**changes) -> dict:
    entry = {
        "request": "electron-finder",
        "targets": ["T1.1"],
        "source": "stand_in",
        "transition": "replace",
        "replacement": {"description": "The reconstruction's finder.", "collections": ["ScatteredElectrons"]},
        "cross_check": False,
        "equivalence": [{"quantity": "finder_disagreement", "relation": "<=", "value": 0.0}],
    }
    entry.update(changes)
    return entry


IN_CONTAINER = {"status": "in_container", "upstream": UPSTREAM,
                "delivery": {"released": "EICrecon v1.44.0", "in_container": "26.12.0-stable"}}
IN_CAMPAIGN = {"status": "in_campaign", "upstream": UPSTREAM,
               "delivery": {"released": "EICrecon v1.44.0", "in_container": "26.12.0-stable", "in_campaign": "26.12.0"}}


def stack_errors(root: pathlib.Path, entry: dict | None, register: dict | None = None, mutate=None) -> str:
    """The errors after the exemplar gains this stack entry, its README names the equivalence
    quantity, and the register holds `electron-finder` with the given changes."""
    readme = root / EXEMPLAR / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\n`finder_disagreement` is defined here.\n",
                      encoding="utf-8")
    path = root / "StackRequests" / "requests.yaml"
    path.write_text(yaml.safe_dump({"schema_version": 1, "requests": [request(**(register or {}))]}),
                    encoding="utf-8")

    def change(data):
        if entry is not None:
            data["stack"] = [entry]
        if mutate is not None:
            mutate(data)
    return errors_after(root, change)


def test_a_preregistered_transition_is_accepted(root):
    assert stack_errors(root, transition()) == ""


@pytest.mark.parametrize("entry, register, fragment", [
    (transition(source="stand_in", cross_check=True), None, "False was expected"),
    (transition(transition="keep", source="in_workflow"), IN_CONTAINER, "'stand_in' was expected"),
    (transition(equivalence=[]), None, "should be non-empty"),
    (transition(replacement={"collections": ["ScatteredElectrons"]}), None, "'description' is a required property"),
    (transition(source="upstream"), None, "is not one of"),
    (transition(request="another-request"), None, "stack request another-request is not in StackRequests/requests.yaml"),
    (transition(targets=["T9.9"]), None, "stack request electron-finder names unknown target T9.9"),
    (transition(source="in_workflow"), None, "source is in_workflow, but the register records the request as proposed"),
    (transition(source="campaign"), IN_CONTAINER, "source is campaign, but the register records the request as in_container"),
    (transition(transition="keep", cross_check=True), None, "cross_check needs the stack's version"),
    (transition(source="in_workflow"), IN_CONTAINER, "the plan pins a container older than 26.12.0-stable"),
    (transition(source="campaign"), IN_CAMPAIGN, "no dataset of the plan is from campaign 26.12.0 or later"),
])
def test_a_transition_that_the_plan_or_the_register_does_not_support_is_rejected(root, entry, register, fragment):
    assert fragment in stack_errors(root, entry, register)


def test_a_request_lists_the_plans_that_preregister_its_transition():
    entry = {"request": "electron-finder", "targets": ["T1.1"], "source": "stand_in", "cross_check": False}
    register = {"electron-finder": request(plans=["Inclusive/AnotherPlan"])}
    assert check_plans.check_stack({"stack": [entry]}, ["T1.1"], register, "Inclusive/ThisPlan") == [
        "stack request electron-finder does not list this plan in StackRequests/requests.yaml"
    ]
    register = {"electron-finder": request(plans=["Inclusive/ThisPlan"])}
    assert check_plans.check_stack({"stack": [entry]}, ["T1.1"], register, "Inclusive/ThisPlan") == []


def test_a_malformed_register_is_reported_once_and_not_per_plan(root):
    out = stack_errors(root, transition(), {"plans": ["Inclusive/NoSuchPlan"]})
    assert out == ("StackRequests/requests.yaml: request electron-finder names the plan "
                   "Inclusive/NoSuchPlan, which does not exist")


def with_container(tag: str):
    return lambda data: data["environment"]["container"].update(tag=tag)


def with_campaign(tag: str):
    def move(data):
        for dataset in data["datasets"]:
            dataset["identifier"] = dataset["identifier"].replace("/RECO/26.07.1/", f"/RECO/{tag}/")
    return move


def test_the_stacks_version_runs_once_the_plan_pins_what_carries_it(root):
    assert stack_errors(root, transition(source="in_workflow", cross_check=True), IN_CONTAINER,
                        with_container("26.12.0-stable")) == ""
    assert stack_errors(root, transition(transition="keep", cross_check=True), IN_CAMPAIGN,
                        with_container("27.01.0-stable")) == ""
    assert stack_errors(root, transition(source="campaign"), IN_CAMPAIGN, with_campaign("27.01.0")) == ""


def test_an_equivalence_quantity_is_defined_once_and_in_the_readme(root):
    out = stack_errors(root, transition(equivalence=[{"quantity": "undefined_quantity", "relation": "<=", "value": 0}]))
    assert "equivalence quantity `undefined_quantity` is not defined in the README" in out

    def reuse(data):
        taken = next(c["quantity"] for target in data["targets"] for c in target.get("acceptance", []))
        data["stack"][0]["equivalence"][0]["quantity"] = taken
    assert "duplicate acceptance or equivalence quantity" in stack_errors(root, transition(), None, reuse)


def test_a_request_appears_once_in_a_plan(root):
    out = stack_errors(root, None, None, lambda data: data.update(stack=[transition(), transition()]))
    assert "stack request electron-finder appears more than once" in out


def test_the_registers_status_is_its_furthest_stage(root):
    out = requests_errors(root, request(status="released", upstream=UPSTREAM, delivery={"released": "v1"}))
    assert out == ""
