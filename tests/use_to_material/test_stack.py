"""Stage 2 tests: stacked sequential pads (user design, 2026-12-29).

User proposal: 5 pads stacked, each lasting 4 days at 10 mL/day (40 mL per pad), consumed
one after another for 20 days. These tests score THAT design against the Stage 0 window and
a variant fitted to the window. All inputs are Stage 0 placeholders (conf: low).
"""
import math

import pytest

from tools.use_to_material.design import requirements_model as rm
from tools.use_to_material.design import stack as S

EFF = rm.CONSTANTS["usable_efficiency"]["value"]


# --- the user's design, as stated -------------------------------------------------
def test_user_design_totals():
    d = S.evaluate(n_pads=5, pad_days=4, per_pad_ml=40, quantity_is="loaded")
    assert d["total_days"] == 20
    assert d["total_loaded_ml"] == pytest.approx(200.0)
    assert d["total_delivered_ml"] == pytest.approx(200.0 * EFF)
    assert d["average_delivered_ml_per_day"] == pytest.approx(7.0)


def test_user_design_is_above_the_rot_safe_ceiling_under_the_current_placeholders():
    d = S.evaluate(n_pads=5, pad_days=4, per_pad_ml=40, quantity_is="loaded")
    ceiling = rm.release_window()["upper"]
    assert d["average_delivered_ml_per_day"] > ceiling
    assert d["average_over_ceiling_factor"] == pytest.approx(7.0 / ceiling)


def test_user_design_spends_none_of_its_life_inside_the_window():
    for layer in ("fickian", "zero_order"):
        d = S.evaluate(5, 4, 40, "loaded", layer=layer)
        assert d["time_in_window_fraction"] == pytest.approx(0.0), layer


def test_the_design_implies_a_plant_demand_range_not_the_placeholder():
    """For 7 mL/day to sit inside [demand, 1.5 x demand], demand must be 4.67 to 7.0 mL/day."""
    lo, hi = S.evaluate(5, 4, 40, "loaded")["implied_demand_ml_per_day"]
    assert lo == pytest.approx(7.0 / rm.CONSTANTS["rot_safe_ceiling_factor"]["value"])
    assert hi == pytest.approx(7.0)
    assert lo > rm.CONSTANTS["plant_demand_ml_per_day"]["value"]


def test_reading_the_40_ml_as_delivered_instead_of_loaded_is_also_scored():
    d = S.evaluate(5, 4, 40, "delivered")
    assert d["average_delivered_ml_per_day"] == pytest.approx(10.0)
    assert d["total_loaded_ml"] == pytest.approx(200.0 / EFF)
    lo, hi = d["implied_demand_ml_per_day"]
    assert (lo, hi) == pytest.approx((10.0 / 1.5, 10.0))


# --- a stack fitted to the window ----------------------------------------------------
def test_fit_to_window_sizes_each_pad_for_the_midpoint_rate():
    f = S.fit_to_window(n_pads=5, pad_days=4)
    assert f["per_pad_delivered_ml"] == pytest.approx(2.5 * 4)
    assert f["per_pad_loaded_ml"] == pytest.approx(2.5 * 4 / EFF)
    assert f["total_loaded_ml"] == pytest.approx(5 * 2.5 * 4 / EFF)
    assert S.fit_to_window(7, 4)["total_loaded_ml"] == pytest.approx(100.0)


def test_fitted_fickian_layers_spend_21_7_percent_in_window_and_zero_order_spends_all():
    f = S.fit_to_window(5, 4)
    fick = S.evaluate(5, 4, f["per_pad_loaded_ml"], "loaded", layer="fickian")
    zero = S.evaluate(5, 4, f["per_pad_loaded_ml"], "loaded", layer="zero_order")
    assert math.isclose(fick["time_in_window_fraction"], 0.217, rel_tol=0.01)
    assert zero["time_in_window_fraction"] == pytest.approx(1.0)


def test_stacking_alone_does_not_change_the_fickian_in_window_fraction():
    """The Fickian fraction depends only on the average rate against the window, not on how long
    one layer lasts. Honest finding: stacking is not what improves it; centring is."""
    per_pad = S.fit_to_window(5, 4)["per_pad_loaded_ml"]
    stacked = S.evaluate(5, 4, per_pad, "loaded")
    single = S.evaluate(1, 20, 5 * per_pad, "loaded")
    assert stacked["time_in_window_fraction"] == pytest.approx(single["time_in_window_fraction"])


def test_stacking_does_bound_how_long_any_single_excursion_lasts():
    per_pad = S.fit_to_window(5, 4)["per_pad_loaded_ml"]
    stacked = S.evaluate(5, 4, per_pad, "loaded")
    single = S.evaluate(1, 20, 5 * per_pad, "loaded")
    assert stacked["longest_below_demand_days"] < single["longest_below_demand_days"]
    assert stacked["longest_above_ceiling_days"] < single["longest_above_ceiling_days"]
    assert stacked["longest_below_demand_days"] <= 4.0


# --- honesty ---------------------------------------------------------------------------
def test_the_sequencing_assumption_and_its_risk_are_stated():
    d = S.evaluate(5, 4, 40, "loaded")
    text = " ".join(d["risks"]).lower()
    assert "separator" in text and "migrat" in text
    assert d["conf"] == "low" and d["note"]


def test_every_constant_carries_conf_and_note():
    for name, c in S.CONSTANTS.items():
        assert c["conf"] == "low" and c["note"], name


@pytest.mark.parametrize("kwargs", [
    dict(n_pads=0, pad_days=4, per_pad_ml=40),
    dict(n_pads=5, pad_days=0, per_pad_ml=40),
    dict(n_pads=5, pad_days=4, per_pad_ml=0),
])
def test_bad_inputs_raise(kwargs):
    with pytest.raises(ValueError):
        S.evaluate(**kwargs)


def test_unknown_quantity_or_layer_raises():
    with pytest.raises(ValueError):
        S.evaluate(5, 4, 40, quantity_is="mystery")
    with pytest.raises(ValueError):
        S.evaluate(5, 4, 40, layer="mystery")


def test_report_scores_the_users_numbers_and_the_fitted_variant():
    text = S.render_markdown()
    assert "5 pads" in text and "40 mL" in text
    assert "implied" in text.lower() and "fitted" in text.lower()
    assert "separator" in text.lower()
