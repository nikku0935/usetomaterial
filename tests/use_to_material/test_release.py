"""Stage 1 tests: the release-shape arithmetic.

Hand check (delivered water = 2.0 mL/day x 28 days = 56 mL):
    day-1 release (Fickian) = 56 / sqrt(28)      = 10.58 mL
    rate = 3 mL/day (ceiling) at t = 28/9        = 3.11 days
    rate = 2 mL/day (demand)  at t = 28/4        = 7.00 days
    time in window           = 7.00 - 3.11        = 3.89 days = 13.9 %
"""
import math

import pytest

from tools.use_to_material.design import release as R
from tools.use_to_material.design import requirements_model as rm


def test_delivered_total_is_derived_from_stage_0_not_typed():
    assert R.delivered_total_ml() == pytest.approx(56.0)
    assert R.delivered_total_ml() == pytest.approx(
        rm.CONSTANTS["plant_demand_ml_per_day"]["value"] * rm.CONSTANTS["duration_days"]["value"]
    )


def test_first_day_fickian_release_is_10_58_ml():
    m = R.fickian()
    assert math.isclose(R.first_day_release(m), 10.58, rel_tol=0.01)


def test_fickian_is_above_the_ceiling_until_3_1_days_and_below_demand_after_7():
    m = R.fickian()
    assert math.isclose(R.time_at_rate(m, 3.0), 28 / 9, rel_tol=0.01)
    assert math.isclose(R.time_at_rate(m, 2.0), 7.0, rel_tol=0.01)


def test_fickian_time_in_window_is_3_89_days_13_9_percent():
    out = R.time_in_window(R.fickian())
    assert math.isclose(out["days"], 3.89, rel_tol=0.01)
    assert math.isclose(out["fraction"], 0.139, rel_tol=0.01)


def test_zero_order_is_in_the_window_for_the_whole_28_days():
    out = R.time_in_window(R.zero_order())
    assert math.isclose(out["days"], 28.0, rel_tol=1e-9)
    assert math.isclose(out["fraction"], 1.0, rel_tol=1e-9)


def test_power_law_with_n_half_is_fickian():
    a, b = R.power_law(n=0.5), R.fickian()
    for t in (1.0, 7.0, 20.0):
        assert a.cumulative(t) == pytest.approx(b.cumulative(t))


def test_power_law_n_above_one_is_back_loaded_and_still_computes():
    out = R.time_in_window(R.power_law(n=1.5))
    assert 0.0 <= out["fraction"] <= 1.0


def test_models_deliver_the_same_total_by_the_end():
    for m in (R.fickian(), R.zero_order(), R.power_law(n=0.8)):
        assert m.cumulative(28.0) == pytest.approx(56.0)


def test_window_bounds_come_from_the_stage_0_model():
    out = R.time_in_window(R.zero_order())
    assert (out["lower"], out["upper"]) == (2.0, 3.0)


def test_incumbent_check_reports_average_rate_and_its_blind_spot():
    out = R.sanity_check_incumbent()
    assert out["average_rate_ml_per_day"] == pytest.approx(2.0)
    assert out["in_window_on_average"] is True
    text = out["statement"].lower()
    assert "average" in text and "soak" in text
    # candidate back-edge to Stage 0, and no value invented for it
    assert out["candidate_back_edge"]["stage"] == 0
    assert out["candidate_back_edge"]["value"] is None


def test_incumbent_inputs_carry_conf_and_note():
    assert R.MANUAL_WATERING["conf"] == "low"
    assert R.MANUAL_WATERING["note"]


def _rel(**over):
    rec = dict(geometry="disc", thickness_mm=10, medium="nutrient solution")
    rec.update(over)
    return rec


def test_pair_or_refuse_accepts_matching_records():
    rel, cap = _rel(), _rel()
    assert R.pair_or_refuse(rel, cap) == (rel, cap)


def test_pair_or_refuse_refuses_mismatched_geometry():
    with pytest.raises(R.PairingRefused, match="geometry"):
        R.pair_or_refuse(_rel(geometry="film"), _rel(geometry="bead"))


def test_pair_or_refuse_refuses_mismatched_thickness():
    with pytest.raises(R.PairingRefused, match="thickness"):
        R.pair_or_refuse(_rel(thickness_mm=1), _rel(thickness_mm=10))


def test_pair_or_refuse_refuses_mismatched_medium():
    with pytest.raises(R.PairingRefused, match="medium"):
        R.pair_or_refuse(_rel(medium="air"), _rel(medium="distilled water"))


def test_pair_or_refuse_refuses_when_a_field_is_missing():
    rec = _rel()
    del rec["geometry"]
    with pytest.raises(R.PairingRefused, match="geometry"):
        R.pair_or_refuse(rec, _rel())


# ---------------------------------------------------------------------------
# Stage 2: window margin and the binding constraint
# ---------------------------------------------------------------------------
def test_user_decision_keeps_80_ml_as_the_design_target():
    """2026-12-29 user decision: 80 mL stays the design target. The centred 100 mL is
    INFORMATIONAL (margin analysis), not a replacement. The guide's earlier plan to move
    the target to 100 mL was overruled."""
    out = R.centred_payload()
    assert out["design_target_ml"] == pytest.approx(80.0)
    assert out["design_target_ml"] == pytest.approx(rm.water_payload())
    assert out["centred_ml"] == pytest.approx(100.0)
    assert "decision" in out["decision_note"].lower()


def test_design_point_has_no_margin_against_starving_but_half_against_the_ceiling():
    m = R.centred_payload()["margins_at_design"]
    assert m["starve_margin"] == pytest.approx(0.0, abs=1e-9)
    assert m["ceiling_margin"] == pytest.approx(0.5)
    assert m["efficiency_floor"] == pytest.approx(rm.CONSTANTS["usable_efficiency"]["value"])
    # a 25 % drop in usable efficiency delivers 1.5 mL/day and starves the plant
    assert m["rate_if_efficiency_drops_25pct"] == pytest.approx(1.5)


def test_binding_constraint_is_the_release_shape_for_a_diffusion_pad():
    out = R.binding_constraint()
    assert out["binding"] == "RELEASE_SHAPE"
    assert math.isclose(out["time_in_window_fraction"], 0.139, rel_tol=0.01)


def test_once_the_shape_is_fixed_the_zero_margin_binds_next():
    out = R.binding_constraint(model=R.zero_order())
    assert out["binding"] == "WINDOW_MARGIN"
    assert out["time_in_window_fraction"] == pytest.approx(1.0)


def test_capacity_is_reported_as_a_thickness_and_never_judged():
    out = R.binding_constraint()
    cap = out["capacity"]
    assert cap["status"] == "NOT_JUDGED"
    assert math.isclose(cap["disc_thickness_cm"], 80 / (math.pi * 4 ** 2), rel_tol=1e-6)
    assert math.isclose(cap["disc_thickness_cm"], 1.59, rel_tol=0.01)
    assert R.DISC_DIAMETER_CM["conf"] == "low" and R.DISC_DIAMETER_CM["note"]


def test_nutrient_ec_cannot_be_evaluated_because_its_target_is_null():
    assert R.binding_constraint()["nutrient_ec"] == "CANNOT_EVALUATE"


def test_the_rejected_bigger_pad_argument_is_kept_in_the_module():
    doc = R.__doc__.lower()
    assert "bigger pad" in doc and "rejected" in doc


def test_a_bigger_diffusion_pad_overshoots_the_ceiling_for_longer():
    """The rejected 'bigger pad lasts longer' argument, refuted by arithmetic.
    Doubling a diffusion pad (56 -> 112 mL) doubles day-1 release, quadruples the time spent
    ABOVE the ceiling (3.11 -> 12.44 days), and its average rate is 4 mL/day, over the 3 mL/day
    ceiling. (Its in-window FRACTION does rise, to about 55.6 %, which is exactly why the
    argument is tempting; it gets there by over-delivering.)"""
    small, big = R.fickian(total_ml=56), R.fickian(total_ml=112)
    assert R.first_day_release(big) == pytest.approx(2 * R.first_day_release(small))
    ceiling = rm.release_window()["upper"]
    assert R.time_at_rate(big, ceiling) == pytest.approx(4 * R.time_at_rate(small, ceiling))
    assert R.time_at_rate(big, ceiling) == pytest.approx(12.44, rel=0.01)
    assert big.total_ml / big.duration_days == pytest.approx(4.0)
    assert big.total_ml / big.duration_days > ceiling
