"""Slowing nutrient release: a 1D finite-volume simulation of the disc, validated against the
analytic results before it is used to size any lever. Idealised slab, constant D, no soil, no
swelling, a diffusible nutrient (NOT water delivery). Everything it says is conf: low."""
import math
from functools import lru_cache

import pytest

from tools.use_to_material.design import slow_release as S
from tools.use_to_material.design import transport as T

DAY = 86400.0
D_K = 5.02e-6                   # cm2/s, Gels 2022 Table 3, K+ in LG alginate beads
L0 = T._disc_thickness_cm()     # the Stage 2 disc, cm


@lru_cache(maxsize=None)
def _run(**kw):
    return S.simulate(**kw)


@lru_cache(maxsize=None)
def _run_dispersed(**kw):
    return S.simulate_dispersed(**kw)


# ---- validation against analytic results -----------------------------------------------------

def test_perfect_sink_slab_matches_the_crank_series():
    r = _run(D=D_K, thickness_cm=L0, t_end_days=6, n_cells=40)
    for day in (1, 3, 5):
        assert S.fraction_at(r, day) == pytest.approx(T.slab_fraction(D_K, L0, day * DAY, sides=1), abs=0.015)


def test_a_very_permeable_skin_behaves_like_a_perfect_sink():
    sink = _run(D=D_K, thickness_cm=L0, t_end_days=4, n_cells=40)
    skin = _run(D=D_K, thickness_cm=L0, t_end_days=4, n_cells=40, k_skin=1.0)
    assert S.fraction_at(skin, 3) == pytest.approx(S.fraction_at(sink, 3), abs=0.02)


def test_a_tight_skin_gives_first_order_release():
    L, D = 0.2, 5e-6
    Bi = 0.05
    k = Bi * D / L
    tau_days = L / k / DAY
    r = _run(D=D, thickness_cm=L, k_skin=k, t_end_days=2.5 * tau_days, n_cells=20)
    for mult in (1.0, 2.0):
        assert S.fraction_at(r, mult * tau_days) == pytest.approx(1 - math.exp(-mult), abs=0.06)


def test_mass_is_conserved():
    r = _run(D=D_K, thickness_cm=L0, t_end_days=3, n_cells=30, k_skin=2e-6)
    assert r["mass_error"] < 1e-9


def test_release_time_scales_with_thickness_squared_and_with_retardation():
    a = S.t90_days(_run(D=D_K, thickness_cm=0.4, t_end_days=10, n_cells=20))
    b = S.t90_days(_run(D=D_K, thickness_cm=0.8, t_end_days=10, n_cells=20))
    assert b / a == pytest.approx(4.0, rel=0.03)
    c = S.t90_days(_run(D=D_K, thickness_cm=0.4, t_end_days=10, n_cells=20, retardation=3.0))
    assert c / a == pytest.approx(3.0, rel=0.02)


def test_a_sparingly_soluble_depot_follows_the_higuchi_time_law():
    # First written as "release time is proportional to loading" (ratio 2 for loadings 2 and 4). That
    # was wrong: Higuchi gives t proportional to A^2 / (2A - 1), linear only for A >> 1, so the ratio for
    # A = 4 against A = 2 is (16/7) / (4/3) = 1.714. The simulation gives 1.68, which agrees.
    t2 = S.t90_days(_run(D=D_K, thickness_cm=0.4, t_end_days=20, n_cells=20, depot_ratio=2.0))
    t4 = S.t90_days(_run(D=D_K, thickness_cm=0.4, t_end_days=20, n_cells=20, depot_ratio=4.0))
    higuchi = lambda A: A * A / (2 * A - 1)
    assert t4 / t2 == pytest.approx(higuchi(4.0) / higuchi(2.0), rel=0.06)


def test_depot_alone_keeps_the_square_root_shape():
    r = _run(D=D_K, thickness_cm=0.4, t_end_days=20, n_cells=20, depot_ratio=4.0)
    assert 0.4 < S.shape_exponent(r) < 0.65


def test_a_depot_behind_a_skin_gives_near_zero_order_release():
    r = _run(D=D_K, thickness_cm=0.4, t_end_days=8, n_cells=20, depot_ratio=10.0, k_skin=1e-5)
    assert 0.85 < S.shape_exponent(r) < 1.1


def test_a_skin_alone_does_not_give_zero_order():
    r = _run(D=D_K, thickness_cm=0.4, t_end_days=20, n_cells=20, k_skin=1e-5)
    assert S.shape_exponent(r) < 0.8


def test_dispersed_simulation_refuses_nonsense():
    with pytest.raises(ValueError):
        S.simulate_dispersed(D=D_K, thickness_cm=1.0, depletion_days=0)


def test_simulate_refuses_nonsense():
    with pytest.raises(ValueError):
        S.simulate(D=-1, thickness_cm=1.0)
    with pytest.raises(ValueError):
        S.simulate(D=D_K, thickness_cm=1.0, depot_ratio=0.5)       # a depot must exceed its solubility
    with pytest.raises(ValueError):
        S.simulate(D=D_K, thickness_cm=1.0, retardation=2.0, depot_ratio=3.0)   # not combined


# ---- sizing the levers ------------------------------------------------------------------------

def test_required_thickness_is_about_two_and_a_half_times_the_disc():
    th = S.required_thickness_cm(D_K, days=28)
    assert th / L0 == pytest.approx(math.sqrt(28 / T.release_time_days(D_K, L0, 1, 0.9)), rel=1e-6)
    assert 2.2 < th / L0 < 2.6
    assert T.release_time_days(D_K, th, 1, 0.9) == pytest.approx(28, rel=1e-6)


def test_required_retardation_equals_the_speed_up_ratio():
    R = S.required_retardation(D_K, L0, days=28)
    assert R == pytest.approx(28 / T.release_time_days(D_K, L0, 1, 0.9), rel=1e-6)
    assert 5.3 < R < 6.0


@pytest.fixture(scope="module")
def table():
    return S.levers()


def test_the_lever_table_has_the_seven_levers_with_shape_size_and_evidence(table):
    # First written with six levers, the sixth being "depot behind a skin" in the whole slab, and
    # asserting it was the one that fixed speed AND shape. The simulation showed it does not (Biot number
    # about 1.8, shape exponent 0.81), so it is kept as a row that shows the limit, and a seventh lever,
    # small coated depots dispersed in the gel, is the one that fixes both.
    names = {l["lever"] for l in table}
    assert names == {"thicker disc", "bind the nutrient in the gel", "denser gel (lower D)",
                     "skin only", "sparingly soluble depot", "depot behind a skin (one slab)",
                     "small coated depots dispersed in the gel"}
    for l in table:
        assert l["required"] and l["shape_exponent"] is not None and l["evidence"] and l["side_effect"]
        assert l["conf"] == "low"


def test_only_small_coated_depots_dispersed_in_the_gel_fix_both_speed_and_shape(table):
    fixed = [l["lever"] for l in table if l["fixes_speed"] and l["fixes_shape"]]
    assert fixed == ["small coated depots dispersed in the gel"]
    for l in table:
        assert l["fixes_speed"] is True        # every lever is sized to reach 28 days


def test_every_sized_lever_really_reaches_about_28_days_in_the_simulation(table):
    for l in table:
        assert l["t90_days_check"] == pytest.approx(28, rel=0.08), l["lever"]


def test_a_single_slab_depot_behind_a_skin_is_limited_by_its_biot_number(table):
    d = next(l for l in table if l["lever"] == "depot behind a skin (one slab)")
    p = d["parameters"]
    assert p["depot_ratio"] > 1 and p["k_skin_cm_per_s"] > 0
    assert p["biot"] > 1.0 and d["shape_exponent"] < 0.9
    assert "biot" in d["side_effect"].lower()


def test_the_biot_limit_is_derived_not_just_observed():
    lim = S.slab_depot_limit()
    assert lim["biot_per_depot_ratio"] == pytest.approx(0.9 * L0 ** 2 / (28 * DAY * D_K), rel=1e-6)
    assert lim["max_depot_ratio_for_zero_order"] < 2.0          # Bi <= 0.3 allows only rho <= ~1.6
    assert "depot" in lim["note"].lower() and "granule" in lim["note"].lower()


def test_dispersed_depots_give_a_constant_rate_between_the_lag_and_the_end():
    r = _run_dispersed(D=D_K, thickness_cm=L0, depletion_days=28.0)
    slope = (S.fraction_at(r, 22) - S.fraction_at(r, 12)) / 10
    assert slope == pytest.approx(1 / 28.0, rel=0.04)
    assert S.shape_exponent(r) > 0.85
    assert r["mass_error"] < 1e-9


def test_the_gel_adds_a_lag_and_a_tail_of_about_its_own_diffusion_time():
    r = _run_dispersed(D=D_K, thickness_cm=L0, depletion_days=28.0)
    t90 = S.t90_days(r)
    lag = T.release_time_days(D_K, L0, 1, 0.9)       # ~5 days: the gel's own timescale
    assert 28 * 0.9 < t90 < 28 + lag


def test_the_dispersed_lever_reports_its_depletion_time_and_says_what_it_does_not_size(table):
    d = next(l for l in table if l["lever"] == "small coated depots dispersed in the gel")
    # t90 lands at 0.9 x depletion time plus the gel's lag, so the depletion time can sit a little above 28
    assert 25 < d["parameters"]["depletion_days"] < 32
    assert d["shape_exponent"] > 0.85
    assert "granule" in d["required"].lower() and "coating" in d["required"].lower()
    assert "review" in d["evidence"].lower()


def test_the_levers_say_what_has_and_has_not_been_found_in_the_literature(table):
    by = {l["lever"]: l for l in table}
    assert "not found" in by["denser gel (lower D)"]["evidence"].lower()
    assert "not found" in by["bind the nutrient in the gel"]["evidence"].lower()
    assert "6-7 days" in by["sparingly soluble depot"]["evidence"]


# ---- stacking ---------------------------------------------------------------------------------

def test_thin_sealed_pads_make_the_speed_problem_worse_not_better():
    s = S.stack_speed_check(n_pads=5, pad_days=4)
    assert s["pad_thickness_cm"] == pytest.approx(L0 / 5)
    assert s["t90_days_per_pad"] < 0.5
    assert s["slowdown_needed"] > 15
    assert s["slowdown_needed"] > S.required_retardation(D_K, L0, days=28)


# ---- evidence ---------------------------------------------------------------------------------

def test_evidence_records_carry_conf_scope_and_what_they_do_not_show():
    ev = S.EVIDENCE
    assert {"struvite_hydrogel_2025", "coated_fertiliser_mechanism_2021"} <= set(ev)
    st = ev["struvite_hydrogel_2025"]
    assert st["conf"] == "high" and "not alginate" in st["scope"].lower() and "6-7 days" in st["finding"]
    cr = ev["coated_fertiliser_mechanism_2021"]
    assert cr["conf"] == "med" and cr["source"]["type"] == "review"
    for e in ev.values():
        assert e["process"] and e["scope"] and e["source"]["doi"]


def test_the_report_says_idealised_and_names_the_open_gap():
    md = S.render_markdown()
    assert "idealised" in md.lower() and "conf: low" in md
    assert "nutrient demand" in md.lower()       # the spec has no nutrient demand: the dose is unsized
    assert "small coated depots dispersed in the gel" in md and "biot" in md.lower()
