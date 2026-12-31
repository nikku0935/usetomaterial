"""Sourced diffusion inputs for nutrient ions in Ca-alginate, and what they imply for the disc.

Source read this session: Gels 2022, 8(9):548 (doi 10.3390/gels8090548), open access, full text
fetched via NCBI E-utilities (PMC9498892). Amsden & Turner 1999 (abstract) and a 2026 review
(abstract) are used for direction only.
"""
import math

import pytest

from tools.use_to_material.design import process as P
from tools.use_to_material.design import release
from tools.use_to_material.design import transport as T

DAY = 86400.0


def _val(nutrient, source):
    return next(r["value"] for r in T.MEASUREMENTS
                if r["property"] == "diffusion_coefficient_in_gel"
                and r["nutrient"] == nutrient and r["alginate_source"] == source)


def test_every_measurement_passes_the_record_gate():
    table = []
    for rec in T.MEASUREMENTS:
        P.file_record(dict(rec), table=table)
    assert len(table) == len(T.MEASUREMENTS) > 0


def test_the_four_gel_values_are_the_papers_table_3():
    assert _val("K+", "LG") == 5.02e-6 and _val("K+", "IW") == 4.14e-6
    assert _val("NO3-", "LG") == 7.07e-6 and _val("NO3-", "IW") == 5.61e-6
    assert all(r["unit"] == "cm2/s" for r in T.MEASUREMENTS)


def test_every_value_carries_its_process_medium_and_geometry_not_the_pad():
    for r in T.MEASUREMENTS:
        if r["property"] != "diffusion_coefficient_in_gel":
            continue
        assert "deionised water" in r["medium"] and r["temperature_c"] == 25
        assert r["process"] == "calcium alginate ionic gelation"        # the record gate's process key
        assert "CaCl2" in r["basis"] and "500 rpm" in r["basis"] and "KCl" in r["basis"]
        assert r["geometry"] == "spherical beads" and r["conf"] == "high"
        assert "not a pad" in r["caveat"].lower() and "soil" in r["caveat"].lower()


def test_free_solution_values_are_med_because_the_paper_only_cites_them():
    free = [r for r in T.MEASUREMENTS if r["property"] == "diffusion_coefficient_free_water"]
    assert {r["nutrient"]: r["value"] for r in free} == {"K+": 1.96e-5, "NO3-": 1.90e-5}
    assert all(r["conf"] == "med" and "Lide" in r["basis"] for r in free)


def test_the_gel_values_are_about_a_quarter_to_a_third_of_free_water():
    ratio = _val("K+", "LG") / 1.96e-5
    assert 0.2 < ratio < 0.35


def test_the_alginate_concentration_behind_table_3_is_recorded_as_not_identified():
    assert any("concentration" in n.lower() and "table 3" in n.lower() for n in T.NOT_FOUND)


# ---- the physics: reproduce the paper's own fitting equation ---------------------------------

def test_sphere_fraction_starts_at_zero_and_tends_to_one():
    assert T.sphere_fraction(5e-6, 0.2, 0.0) == pytest.approx(0.0, abs=1e-9)
    assert T.sphere_fraction(5e-6, 0.2, 1e9) == pytest.approx(1.0, abs=1e-9)


def test_late_time_slope_of_ln_remaining_is_the_papers_minus_pi2_D_over_r2():
    D, r = 5.02e-6, 0.17
    t1, t2 = 2000.0, 3000.0
    f = lambda t: math.log(1.0 - T.sphere_fraction(D, r, t))
    slope = (f(t2) - f(t1)) / (t2 - t1)
    assert slope == pytest.approx(-math.pi ** 2 * D / r ** 2, rel=1e-3)


def test_slab_fraction_follows_a_square_root_law_early_and_is_monotonic():
    D, l = 5e-6, 1.59
    early = lambda t: T.slab_fraction(D, l, t, sides=1)
    assert early(2 * 3600) / early(0.5 * 3600) == pytest.approx(2.0, rel=0.02)  # sqrt(4)
    ts = [i * 3600.0 for i in range(0, 400, 20)]
    vals = [early(t) for t in ts]
    assert vals == sorted(vals) and vals[0] == pytest.approx(0.0, abs=1e-9)


def test_two_sided_release_is_four_times_faster_than_one_sided_for_the_same_slab():
    t1 = T.release_time_days(5e-6, 1.59, sides=1, fraction=0.9)
    t2 = T.release_time_days(5e-6, 1.59, sides=2, fraction=0.9)
    assert t1 / t2 == pytest.approx(4.0, rel=1e-6)


def test_time_to_fraction_inverts_the_fraction_function():
    t = T.release_time_days(5e-6, 1.59, sides=1, fraction=0.5)
    assert T.slab_fraction(5e-6, 1.59, t * DAY, sides=1) == pytest.approx(0.5, abs=1e-6)


def test_required_diffusivity_round_trips():
    D = T.required_diffusivity(1.59, sides=1, fraction=0.9, days=28)
    assert T.release_time_days(D, 1.59, sides=1, fraction=0.9) == pytest.approx(28, rel=1e-6)


# ---- what the sourced numbers imply for OUR disc ---------------------------------------------

def test_the_disc_thickness_comes_from_the_stage_2_geometry_not_a_new_number():
    imp = T.disc_implication()
    expect = release.centred_payload()["design_target_ml"] / (math.pi * (release.DISC_DIAMETER_CM["value"] / 2) ** 2)
    assert imp["thickness_cm"] == pytest.approx(expect)


def test_at_the_sourced_diffusivity_most_of_the_nutrient_leaves_in_days_not_weeks():
    imp = T.disc_implication()
    k = imp["by_nutrient"]["K+"]
    assert 4.0 < k["t90_days_one_sided"] < 6.0
    assert k["t90_days_one_sided"] < 28
    assert k["t90_days_two_sided"] < k["t90_days_one_sided"]
    assert k["slowdown_needed_for_28_days_one_sided"] > 4


def test_the_implication_is_labelled_low_with_the_reasons_it_is_not_a_prediction():
    imp = T.disc_implication()
    assert imp["conf"] == "low"
    text = imp["note"].lower()
    assert "beads" in text and "stirred" in text and "soil" in text and "nutrient" in text
    assert "not water" in text   # it says nothing about water delivery


# ---- G content and direction: the two sources do NOT agree ------------------------------------

def test_amsden_says_high_g_gels_slow_a_protein_but_it_is_not_an_ion_and_has_no_number():
    e = T.EVIDENCE["amsden_turner_1999"]
    assert "lower" in e["finding"].lower() and "guluronic" in e["finding"].lower()
    assert e["solute"] == "bovine serum albumin" and e["values"] is None
    assert e["conf"] == "high" and e["source"]["read"] == "abstract"


def test_the_ion_data_point_the_other_way_but_are_confounded_so_no_direction_is_claimed():
    g = T.g_content_effect()
    assert g["protein_study_says_higher_G_slows_diffusion"] is True
    assert g["ion_study_lower_G_slowed_diffusion"] is True       # IW (G/M 0.36) < LG (0.53)
    assert g["signs_agree"] is False
    assert g["confounded"] is True and "crude" in g["why"].lower()
    assert g["direction_claimed"] is None


def test_lab_vs_soil_mismatch_is_recorded_as_med_from_a_review():
    e = T.EVIDENCE["lab_soil_mismatch_2026"]
    assert e["conf"] == "med" and e["source"]["type"] == "review"
    assert "faster" in e["finding"].lower()


def test_gap_in_the_data_is_listed_not_hidden():
    joined = " ".join(T.NOT_FOUND).lower()
    for need in ("fertiliser mixture", "soil", "water delivery", "geometry"):
        assert need in joined


def test_the_report_states_the_numbers_their_limits_and_the_gaps():
    md = T.render_markdown()
    assert "5.02e-06" in md and "7.07e-06" in md
    assert "not a pad" in md.lower() and "not found" in md.lower()
    assert "days" in md and "conf: low" in md
    assert "do not agree" in md.lower()   # the G-content sources disagree and the report says so
