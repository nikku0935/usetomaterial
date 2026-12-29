"""Stage 2 tests: the gel-network window (dimensionless scaffold, ILLUSTRATIVE).

User decision 2026-12-29: build a 0-1 crosslink scale with an illustrative range for the
'weeps' threshold, all conf: low and marked as a placeholder. The point under test is the
LOGIC (a window between two failures, reported as a range), not any real finding.
"""
import pytest

from tools.use_to_material.design import gel_network as G


def test_window_is_the_overlap_of_two_one_sided_conditions():
    w = G.network_window(weep_threshold=0.3, starve_threshold=0.8)
    assert (w["lower"], w["upper"]) == (0.3, 0.8)
    assert w["width"] == pytest.approx(0.5)
    assert w["exists"] is True


def test_overlapping_failures_leave_no_window():
    w = G.network_window(weep_threshold=0.9, starve_threshold=0.8)
    assert w["exists"] is False
    assert w["width"] == 0.0


def test_sweep_returns_a_range_not_a_single_number():
    s = G.weep_sensitivity()
    assert s["widths"]["min"] < s["widths"]["max"]
    assert s["robust"]["lower"] > s["permissive"]["lower"]
    assert s["robust"]["upper"] == s["permissive"]["upper"]


def test_robust_window_is_inside_every_swept_window():
    s = G.weep_sensitivity(steps=9)
    for w in s["windows"]:
        assert w["lower"] <= s["robust"]["lower"] and s["robust"]["upper"] <= w["upper"]


def test_output_is_flagged_as_a_placeholder_and_not_a_finding():
    s = G.weep_sensitivity()
    assert s["placeholder"] is True
    assert s["is_finding"] is False


def test_every_constant_carries_conf_and_note():
    for name, c in G.CONSTANTS.items():
        assert c["conf"] == "low", name
        assert c["note"], name


def test_the_flory_rehner_refusal_is_written_down():
    doc = G.__doc__.lower()
    assert "flory" in doc and "deliberately not built" in doc
    assert "interaction parameter" in doc
