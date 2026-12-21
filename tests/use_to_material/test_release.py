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
