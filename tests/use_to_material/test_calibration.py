"""Stage 4: calibrate BEFORE you rank. The gate is hard: an arm that cannot be scored emits a design
space, never a ranking."""
import pytest

from tools.use_to_material.design import calibration as C
from tools.use_to_material.design import pathway as P


def test_gate_thresholds_are_the_guides_and_labelled_conf_low():
    assert C.GATE["min_points"] == 3 and C.GATE["max_pass_rate"] == 0.9
    assert C.GATE["conf"] == "low" and C.GATE["note"]


def test_fewer_than_three_calibration_points_is_unscoreable():
    g = C.calibration_gate(n_points=2, pass_rate=0.4)
    assert g["status"] == "UNSCOREABLE" and g["emit"] == "design_space"
    assert any("fewer than 3" in r for r in g["reasons"])


def test_a_filter_that_passes_more_than_90_percent_is_unscoreable():
    g = C.calibration_gate(n_points=6, pass_rate=0.95)
    assert g["status"] == "UNSCOREABLE" and any("90%" in r for r in g["reasons"])


def test_a_pass_rate_never_computed_is_unscoreable_because_you_must_calibrate_first():
    g = C.calibration_gate(n_points=6, pass_rate=None)
    assert g["status"] == "UNSCOREABLE" and any("pass rate" in r for r in g["reasons"])


def test_enough_points_and_a_discriminating_filter_is_scoreable():
    g = C.calibration_gate(n_points=4, pass_rate=0.4)
    assert g["status"] == "SCOREABLE" and g["emit"] == "ranking" and g["reasons"] == []


def test_exactly_90_percent_is_still_acceptable_but_above_is_not():
    assert C.calibration_gate(3, 0.9)["status"] == "SCOREABLE"
    assert C.calibration_gate(3, 0.9001)["status"] == "UNSCOREABLE"


def test_a_placeholder_objective_never_produces_an_order_package():
    target = {"name": "x", "objective_is_placeholder": True, "real_objective": "something else"}
    with pytest.raises(C.NoOrderPackage) as e:
        C.order_package(target, C.calibration_gate(6, 0.4))
    assert "placeholder" in str(e.value)


def test_an_unscoreable_arm_never_produces_an_order_package():
    target = {"name": "x", "objective_is_placeholder": False, "real_objective": None}
    with pytest.raises(C.NoOrderPackage) as e:
        C.order_package(target, C.calibration_gate(1, 0.4))
    assert "UNSCOREABLE" in str(e.value)


def test_a_scoreable_honest_arm_may_order():
    target = {"name": "x", "objective_is_placeholder": False, "real_objective": None}
    pkg = C.order_package(target, C.calibration_gate(4, 0.4))
    assert pkg["target"] == "x"


def test_percentile_of_a_published_winner():
    scores = list(range(100))
    assert C.percentile_of(95, scores) == pytest.approx(0.95, abs=0.011)
    assert C.percentile_of(3, scores) < 0.1          # bottom decile: the model cannot see it


# ---- numbering: derived from the sequence, aborts on a partial match --------------------------

ANCHORS = [(149, "Y"), (152, "D"), (154, "H"), (155, "E"), (178, "D"), (307, "Y")]


def _rec(gene="algE6"):
    return P.load_saved_records()[P.GENES[gene]["accession"]]


def test_the_offset_is_derived_and_is_zero_for_the_papers_numbering():
    assert C.derive_offset(_rec(), ANCHORS) == 0
    assert C.derive_offset(_rec("algE1"), ANCHORS) == 0       # AlgE1's first A-module shares the numbering


def test_a_shifted_numbering_is_derived_not_assumed():
    shifted = [(p + 1, r) for p, r in ANCHORS]
    assert C.derive_offset(_rec(), shifted) == -1


def test_a_deliberately_wrong_offset_aborts_rather_than_returning_a_partial_match():
    with pytest.raises(P.MutationMismatch):
        C.check_offset(_rec(), ANCHORS, offset=3)


def test_one_wrong_anchor_aborts_the_whole_derivation():
    bad = ANCHORS[:-1] + [(307, "F")]
    with pytest.raises(P.MutationMismatch):
        C.derive_offset(_rec(), bad)


def test_fewer_than_two_independent_anchors_is_refused():
    with pytest.raises(P.MutationMismatch):
        C.derive_offset(_rec(), ANCHORS[:1])
