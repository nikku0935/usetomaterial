"""Uncertainty sweep on the Stage 0 placeholders. Every input range is conf: low: the sweep
explores 'what if', it does not find anything about the plant."""
import math

import pytest

from tools.use_to_material.design import release
from tools.use_to_material.design import uncertainty as U


def test_the_matched_fickian_cap_reproduces_the_stage_2_number():
    assert U.matched_fickian_fraction(1.5) == pytest.approx(0.1389, abs=1e-3)
    frac = release.time_in_window(release.fickian())["fraction"]
    assert U.matched_fickian_fraction(1.5) == pytest.approx(frac, rel=1e-6)


def test_the_cap_agrees_with_the_release_model_for_other_ceiling_factors():
    for c in (1.25, 2.0, 3.0):
        m = release.fickian()
        got = release.time_in_window(m, lower=2.0, upper=2.0 * c)["fraction"]
        assert U.matched_fickian_fraction(c) == pytest.approx(got, rel=1e-6), c


def test_a_matched_fickian_pad_can_never_beat_25_percent_whatever_the_ceiling():
    assert U.matched_fickian_fraction(1e6) < 0.25
    assert all(U.matched_fickian_fraction(c) < 0.25 for c in (1.1, 1.5, 3, 10))


def test_when_sized_to_demand_the_fraction_ignores_demand_duration_and_efficiency():
    base = U.evaluate(true_demand=2.0, true_eff=0.7, ceiling_factor=1.5, n=0.5, duration_days=28)
    for d in (1.0, 3.0, 5.0):
        for T in (14, 28, 56):
            for e in (0.4, 0.9):
                r = U.evaluate(true_demand=d, true_eff=e, ceiling_factor=1.5, n=0.5,
                               duration_days=T, design_demand=d, design_eff=e, design_days=T)
                assert r["window_fraction"] == pytest.approx(base["window_fraction"], rel=1e-6)


def test_evaluate_at_the_design_point_is_the_stage_2_result():
    r = U.evaluate()
    assert r["window_fraction"] == pytest.approx(0.1389, abs=1e-3)
    assert r["delivered_ml"] == pytest.approx(56.0)


def test_underdelivery_that_misses_the_window_scores_zero_for_zero_order():
    r = U.evaluate(true_eff=0.4, n=1.0)        # 80*0.4/28 = 1.14 mL/day < 2
    assert r["window_fraction"] == 0.0
    ok = U.evaluate(true_eff=0.7, n=1.0)       # exactly the demand, inside the window
    assert ok["window_fraction"] == pytest.approx(1.0)


def test_days_in_window_are_counted_against_the_28_day_target_life():
    r = U.evaluate(duration_days=7, n=1.0, true_eff=0.7)   # runs out in a week at 8 mL/day
    assert r["window_fraction"] == 0.0 or r["window_fraction"] <= 7 / 28 + 1e-9


def test_sweep_is_reproducible_with_a_seed_and_differs_across_seeds():
    a = U.sweep(n_samples=2000, seed=1)
    b = U.sweep(n_samples=2000, seed=1)
    c = U.sweep(n_samples=2000, seed=2)
    assert a["fickian"]["median"] == b["fickian"]["median"]
    assert a["fickian"]["median"] != c["fickian"]["median"]


def test_ranges_are_declared_conf_low_and_exploration_only():
    for k, r in U.RANGES.items():
        assert r["conf"] == "low" and r["note"] and r["low"] < r["high"], k
    assert "not findings" in U.RANGES_NOTE.lower()
    assert U.RANGES["demand"]["design"] == 2.0 and U.RANGES["efficiency"]["design"] == 0.7


def test_fickian_rarely_reaches_half_the_life_in_window_but_zero_order_often_does():
    s = U.sweep(n_samples=6000, seed=7)
    assert s["fickian"]["p_at_least_50pct"] < 0.25
    assert s["zero_order"]["p_in_window"] > s["fickian"]["p_at_least_50pct"]
    assert 0.0 <= s["zero_order"]["p_in_window"] <= 1.0


def test_one_at_a_time_ranks_the_inputs_by_how_far_they_move_the_fickian_result():
    oat = U.one_at_a_time()
    assert set(oat) == {"demand", "efficiency", "ceiling_factor", "n", "duration_days"}
    for k, v in oat.items():
        assert v["low_result"] is not None and v["high_result"] is not None and v["swing"] >= 0, k
    ranked = U.ranked_inputs()
    assert [r["input"] for r in ranked][0] in oat
    assert [r["swing"] for r in ranked] == sorted((r["swing"] for r in ranked), reverse=True)


def test_the_structural_finding_is_stated_with_its_assumption():
    t = U.structural_finding()
    assert "25%" in t["statement"] and "n = 0.5" in t["statement"] and "sized to demand" in t["statement"]
    assert t["conf"] == "high" and "derivation" in t["basis"].lower()   # arithmetic, not a measurement


def test_render_markdown_says_the_ranges_are_guesses_and_ends_with_what_to_measure():
    md = U.render_markdown(n_samples=1500, seed=3)
    assert "conf: low" in md and "not findings" in md.lower()
    assert "what to measure" in md.lower()
