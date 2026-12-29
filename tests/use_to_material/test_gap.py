"""Stage 2 tests: the remaining gap, its root cause, and the routes that might close it."""
import math

import pytest

from tools.use_to_material.design import gap as GAP
from tools.use_to_material.design import release


def test_gap_factor_is_computed_from_time_in_window_not_typed():
    g = GAP.release_shape_gap()
    frac = release.time_in_window(release.fickian())["fraction"]
    assert math.isclose(g["time_in_window_fraction"], frac)
    assert math.isclose(g["factor"], 1 / frac)
    assert math.isclose(g["factor"], 7.2, rel_tol=0.01)


def test_every_gap_input_is_labelled_conf_low():
    g = GAP.release_shape_gap()
    assert g["conf"] == "low" and g["note"]


def test_the_root_cause_is_named():
    assert "diffusion" in GAP.release_shape_gap()["root_cause"].lower()


def test_each_route_declares_biological_and_proven():
    assert len(GAP.ROUTES) >= 4
    for r in GAP.ROUTES:
        assert isinstance(r["biological"], bool), r["name"]
        assert r["proven"] in {"proven", "unproven"}, r["name"]
        assert r["closes"] and r["note"], r["name"]


def test_the_seeded_routes_are_the_four_from_the_guide():
    names = {r["name"] for r in GAP.ROUTES}
    assert {"rate-limiting skin or barrier", "tune crosslinker dose",
            "blend commercial alginates to a target composition",
            "tune epimerase expression to set composition"} <= names


def test_only_the_epimerase_route_is_biological_and_nothing_is_proven():
    bio = [r["name"] for r in GAP.ROUTES if r["biological"]]
    assert bio == ["tune epimerase expression to set composition"]
    assert all(r["proven"] == "unproven" for r in GAP.ROUTES)


def test_biology_is_not_yet_justified():
    """A non-biological route may close the gap; the bench test (Stage 5) decides."""
    assert GAP.biology_still_justified() == "UNDECIDED"
