"""Stage 0 tests: the derived hard numbers for the succulent gel pad.

Hand check (see requirements_model docstring):
    water_payload          = 2 * 28 / 0.7 = 80 mL
    ordinary ceiling       = 3.0 * 2      = 6 mL/day
    rot-safe ceiling       = 1.5 * 2      = 3 mL/day
"""
import math

from tools.use_to_material.design import requirements_model as rm


def test_water_payload_is_80_ml_within_1_percent():
    assert math.isclose(rm.water_payload(), 80.0, rel_tol=0.01)


def test_rot_safe_ceiling_is_exactly_half_the_ordinary_one():
    ordinary = rm.release_rate_ceiling(rot_safe=False)
    safe = rm.release_rate_ceiling(rot_safe=True)
    assert safe == 0.5 * ordinary
    assert ordinary == 6.0 and safe == 3.0


def test_release_window_contains_the_design_rate():
    w = rm.release_window()
    assert w["lower"] == 2.0 and w["upper"] == 3.0
    assert w["inside"] is True


def test_shorter_pad_life_with_same_payload_breaks_the_ceiling():
    # 80 mL spread over 14 days would deliver 4 mL/day > 3 mL/day ceiling.
    s = rm.sensitivity()
    assert s["duration_days"][14]["rate_if_payload_fixed"] > s["duration_days"][14]["ceiling_rot_safe"]


def test_sensitivity_moves_the_right_way():
    s = rm.sensitivity()
    assert s["plant_demand"]["+25%"]["payload"] > s["plant_demand"]["-25%"]["payload"]
    assert s["efficiency"]["+25%"]["payload"] < s["efficiency"]["-25%"]["payload"]


def test_every_constant_carries_conf_and_note():
    for name, c in rm.CONSTANTS.items():
        assert c["conf"] in {"high", "med", "low"}, name
        assert c["note"], name


def test_summarise_mentions_both_derived_numbers():
    text = rm.summarise()
    assert "80" in text and "3.0" in text
