"""Stage 4: target files. The honest flag matters more than the schema."""
from pathlib import Path

import pytest

from tools.use_to_material.design import targets as TG

ROOT = Path(__file__).resolve().parents[2]


def test_both_arms_load_and_are_flagged_as_placeholder_objectives():
    for name in ("release_architecture", "algE1_pattern"):
        t = TG.load_target(name)
        assert t["objective_is_placeholder"] is True, name
        assert t["real_objective"], name


def test_the_dishonest_line_is_labelled_in_the_file_itself():
    for name in ("release_architecture", "algE1_pattern"):
        raw = (ROOT / "targets" / f"{name}.yaml").read_text()
        assert "the only dishonest line in this file" in raw, name


def test_a_placeholder_without_a_real_objective_is_refused():
    t = dict(TG.load_target("release_architecture"))
    t["real_objective"] = None
    with pytest.raises(TG.TargetError):
        TG.validate(t)


def test_a_missing_required_key_is_refused():
    t = dict(TG.load_target("algE1_pattern"))
    del t["calibration"]
    with pytest.raises(TG.TargetError):
        TG.validate(t)


def test_the_architecture_arm_lists_what_it_scores_and_what_it_does_not():
    t = TG.load_target("release_architecture")
    assert t["kind"] == "architecture"
    assert "release_t90_days" in t["scored"] and "release_shape_exponent" in t["scored"]
    for need in ("water_delivery_window", "nutrient_dose", "toxicity_indoor", "end_of_life", "cost"):
        assert need in t["not_scored"], need
    assert t["calibration"]["independent_measured_release_curves"] == 0


def test_the_protein_arm_is_algE1_and_records_its_homolog_calibration_points():
    t = TG.load_target("algE1_pattern")
    assert t["kind"] == "protein" and t["sequences"]["uniprot"] == "Q44494"
    assert t["sequences"]["length"] == 1403
    pts = t["calibration"]["points"]
    assert len(pts) == 2 and all(p["protein"] in {"AlgE6", "AlgE4"} for p in pts)
    assert all(p["is_target_protein"] is False for p in pts)
    assert t["structure"]["status"] == "not_searched"
    assert t["mutations_in_use"] == []


def test_the_protein_arm_sequence_matches_the_saved_uniprot_record():
    from tools.use_to_material.design import pathway as P
    t = TG.load_target("algE1_pattern")
    rec = P.load_saved_records()["Q44494"]
    assert rec["sequence"]["length"] == t["sequences"]["length"]
