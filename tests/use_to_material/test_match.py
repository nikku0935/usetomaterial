"""Stage 1 tests: matching materials to the spec, and the choose CLI.

A null target must be CANNOT_EVALUATE, never a pass. `unknown` must never
pass silently.
"""
import copy

from tools.use_to_material import choose, match, materials
from tools.use_to_material.spec import load_spec

SPEC = "succulent_gel_pad"


def _req(spec, rid):
    return next(r for r in spec["requirements"] if r["id"] == rid)


def _gel(**props):
    return {"name": "fixture", "forms_gel_documented": True, "properties": props}


def test_null_target_is_cannot_evaluate_not_a_pass():
    spec = load_spec(SPEC)
    out = match.evaluate(_gel(), _req(spec, "nutrient_solution_ec"))
    assert out["status"] == "CANNOT_EVALUATE"


def test_null_target_stays_cannot_evaluate_even_with_a_value():
    spec = load_spec(SPEC)
    prop = {"value": 1.0, "source": "x", "conf": "low", "note": "n"}
    out = match.evaluate(_gel(nutrient_solution_ec=prop), _req(spec, "nutrient_solution_ec"))
    assert out["status"] == "CANNOT_EVALUATE"


def test_missing_property_on_a_documented_gel_is_unknown_feasible_and_says_so():
    spec = load_spec(SPEC)
    out = match.evaluate(_gel(), _req(spec, "end_of_life"))
    assert out["status"] == "UNKNOWN"
    assert out["evidence"] == "unknown_feasible"


def test_missing_property_on_an_undocumented_gel_is_plain_unknown():
    spec = load_spec(SPEC)
    mat = _gel()
    mat["forms_gel_documented"] = False
    out = match.evaluate(mat, _req(spec, "end_of_life"))
    assert out["status"] == "UNKNOWN" and out["evidence"] == "unknown"


def test_categorical_requirement_pass_and_fail():
    spec = load_spec(SPEC)
    good = {"value": "pass", "source": "s", "conf": "med", "note": "n"}
    bad = {"value": "fail", "source": "s", "conf": "med", "note": "n"}
    assert match.evaluate(_gel(end_of_life=good), _req(spec, "end_of_life"))["status"] == "PASS"
    assert match.evaluate(_gel(end_of_life=bad), _req(spec, "end_of_life"))["status"] == "FAIL"


def test_window_requirement_pass_and_fail():
    spec = load_spec(SPEC)
    ok = {"value": 2.5, "source": "s", "conf": "med", "note": "n"}
    high = {"value": 4.0, "source": "s", "conf": "med", "note": "n"}
    assert match.evaluate(_gel(release_rate=ok), _req(spec, "release_rate"))["status"] == "PASS"
    assert match.evaluate(_gel(release_rate=high), _req(spec, "release_rate"))["status"] == "FAIL"


def test_min_requirement_pass_and_fail():
    spec = load_spec(SPEC)
    ok = {"value": 90.0, "source": "s", "conf": "med", "note": "n"}
    low = {"value": 50.0, "source": "s", "conf": "med", "note": "n"}
    assert match.evaluate(_gel(water_payload=ok), _req(spec, "water_payload"))["status"] == "PASS"
    assert match.evaluate(_gel(water_payload=low), _req(spec, "water_payload"))["status"] == "FAIL"


def test_a_value_with_no_source_is_refused():
    spec = load_spec(SPEC)
    bare = {"value": "pass"}
    out = match.evaluate(_gel(end_of_life=bare), _req(spec, "end_of_life"))
    assert out["status"] == "UNKNOWN"
    assert "source" in out["why"]


def test_a_failed_hard_requirement_rules_a_material_out():
    spec = load_spec(SPEC)
    mat = _gel(end_of_life={"value": "fail", "source": "s", "conf": "med", "note": "n"})
    assert match.screen(mat, spec)["verdict"] == "RULED OUT"


def test_a_material_with_no_values_is_a_candidate_never_a_pass():
    spec = load_spec(SPEC)
    out = match.screen(_gel(), spec)
    assert out["verdict"] == "candidate"
    assert out["counts"]["PASS"] == 0
    assert out["counts"]["CANNOT_EVALUATE"] >= 1


def test_library_loads_without_the_comparator_by_default():
    names = [m["name"] for m in materials.load_library()]
    assert "polyacrylate water crystals" not in names
    names = [m["name"] for m in materials.load_library(include_comparator=True)]
    assert "polyacrylate water crystals" in names


def test_choose_cli_writes_a_report_with_the_honest_gaps(tmp_path):
    out = tmp_path / "report.md"
    rc = choose.main(["--spec", SPEC, "--out", str(out), "--include-incumbent"])
    assert rc == 0
    text = out.read_text()
    assert "calcium alginate" in text
    assert "polyacrylate water crystals" in text
    assert "CANNOT_EVALUATE" in text
    assert "nutrient_solution_ec" in text
    assert "soak" in text.lower()          # the incumbent check is reported
    assert "13.9" in text                  # the release-shape result is reported
    assert "## Sourced evidence" in text   # what the sourcing pass found, and did not
    # nothing may pass: no values were seeded
    assert "PASS" not in text.split("## Screen")[1].split("##")[0]


def test_choose_cli_without_incumbent_flag_omits_the_comparator(tmp_path):
    out = tmp_path / "report.md"
    choose.main(["--spec", SPEC, "--out", str(out)])
    assert "polyacrylate water crystals" not in out.read_text().split("## Screen")[1].split("##")[0]


def test_choose_refuses_a_spec_that_failed_validation(tmp_path):
    import pytest
    with pytest.raises(SystemExit):
        choose.main(["--spec", "does_not_exist", "--out", str(tmp_path / "x.md")])
