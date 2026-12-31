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
    # Stage 3 renamed "tune crosslinker dose" to "adjust the calcium dose": in alginate the
    # crosslinker IS calcium, and the Stage 3 brief names the route that way.
    names = {r["name"] for r in GAP.ROUTES}
    assert {"rate-limiting skin or barrier", "adjust the calcium dose",
            "blend commercial alginates to a target composition",
            "tune epimerase expression to set composition"} <= names


def test_only_the_epimerase_routes_are_biological_and_only_the_control_is_proven():
    # Stage 2 used to assert: exactly ONE route is biological (epimerase expression) and NOTHING
    # is proven. Stage 3 overturns both: it adds a second biological route (delete or vary the
    # extracellular epimerases) and the seaweed-alginate control, which is proven as a material.
    # The epimerase-papers pass (2026-12-31) adds a third: epimerising commercial alginate in
    # vitro with recombinant enzyme, which the literature shows needs no living production strain.
    bio = sorted(r["name"] for r in GAP.ROUTES if r["biological"])
    assert bio == sorted(["tune epimerase expression to set composition",
                          "delete or vary the extracellular epimerases",
                          "epimerise commercial alginate in vitro with a recombinant enzyme"])
    proven = [r["name"] for r in GAP.ROUTES if r["proven"] == "proven"]
    assert proven == ["buy seaweed alginate as the control"]


def test_biology_is_not_yet_justified():
    """A non-biological route may close the gap; the bench test (Stage 5) decides."""
    assert GAP.biology_still_justified() == "UNDECIDED"


# ---- Stage 3 additions ------------------------------------------------------------------------

STAGE3_KINDS = {
    "tune epimerase expression to set composition": ("biological", "unproven"),
    "delete or vary the extracellular epimerases": ("biological", "unproven"),
    "epimerise commercial alginate in vitro with a recombinant enzyme": ("biological", "unproven"),
    "blend commercial alginates to a target composition": ("material", "unproven"),
    "adjust the calcium dose": ("process", "unproven"),
    "rate-limiting skin or barrier": ("architecture", "unproven"),
    "buy seaweed alginate as the control": ("material", "proven"),
}


def test_every_route_has_a_kind_and_the_stage3_routes_have_the_briefed_labels():
    by = {r["name"]: r for r in GAP.ROUTES}
    for r in GAP.ROUTES:
        assert r["kind"] in {"biological", "process", "architecture", "material"}, r["name"]
    for name, (kind, proven) in STAGE3_KINDS.items():
        assert by[name]["kind"] == kind and by[name]["proven"] == proven, name
        assert by[name]["biological"] is (kind == "biological"), name


def test_the_seaweed_control_is_present_with_its_reason_and_survives_in_the_file():
    r = next(x for x in GAP.ROUTES if x["name"] == "buy seaweed alginate as the control")
    assert r["control"] is True and "benchmark" in r["note"].lower()
    src = open(GAP.__file__).read()
    assert "buy seaweed alginate as the control" in src


def test_proven_applies_to_the_material_only_not_to_its_use_in_this_pad():
    r = next(x for x in GAP.ROUTES if x["name"] == "buy seaweed alginate as the control")
    assert "as a material" in r["proven_scope"].lower()


def test_biology_is_chosen_by_project_goal_not_shown_necessary():
    # User decision 2026-12-29: novel engineering is acceptable even if the product is not novel.
    # The evidence question stays UNDECIDED; the basis for pursuing biology is the project goal.
    assert GAP.biology_still_justified() == "UNDECIDED"
    b = GAP.route_basis()
    assert b["biology_basis"] == "project goal: novel engineering"
    assert b["shown_necessary_by_evidence"] is False
    assert b["control_kept_for"] == "measurement"


def test_the_in_vitro_route_cites_the_published_result_without_calling_it_proven_for_the_pad():
    r = next(x for x in GAP.ROUTES
             if x["name"] == "epimerise commercial alginate in vitro with a recombinant enzyme")
    assert r["proven"] == "unproven"                     # proven only for the cited scope, not this pad
    assert "10.3390/md18110565" in r["published_evidence"]["doi"]
    assert "32" in r["published_evidence"]["summary"] and "81" in r["published_evidence"]["summary"]
    assert "not" in r["published_evidence"]["scope"].lower()


def test_deleting_epimerases_carries_the_algE7_lyase_caution():
    r = next(x for x in GAP.ROUTES if x["name"] == "delete or vary the extracellular epimerases")
    assert "AlgE7" in r["note"] and "lyase" in r["note"]


def test_the_epimerase_lever_does_not_need_a_living_production_strain():
    b = GAP.route_basis()
    assert b["epimerase_lever_needs_living_strain"] is False
    assert "in vitro" in b["note"]
