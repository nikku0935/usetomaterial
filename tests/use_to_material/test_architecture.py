"""Stage 4: release architecture. Calibrate before ranking; here the gate says UNSCOREABLE and the
output is a design space and a bench test, not a ranking."""
import pytest

from tools.use_to_material.design import architecture as A
from tools.use_to_material.design import calibration as C
from tools.use_to_material.design import slow_release as S
from tools.use_to_material.design import targets as TG
from tools.use_to_material.design import transport as T


def test_the_objective_names_what_is_scored_and_what_is_not():
    o = A.OBJECTIVE
    assert "28 days" in o["real"] and "window" in o["real"]
    assert set(o["scored"]) == {"release_t90_days", "release_shape_exponent"}
    assert {"water_delivery_window", "nutrient_dose", "toxicity_indoor", "end_of_life", "cost"} <= set(o["not_scored"])
    assert o["objective_is_placeholder"] is True


def test_the_candidate_architectures_cover_every_lever_plus_the_baseline_and_the_stack():
    names = {a["name"] for a in A.architectures()}
    assert {"plain disc (baseline)", "stack of sealed pads"} <= names
    assert {l["lever"] for l in S.levers()} <= names


def test_every_candidate_says_what_was_scored_and_what_was_not():
    for a in A.architectures():
        assert a["scored"] == ["release_t90_days", "release_shape_exponent"], a["name"]
        assert "nutrient_dose" in a["not_scored"] and a["conf"] == "low", a["name"]


def test_the_baseline_is_the_sourced_plain_disc_about_five_days():
    base = next(a for a in A.architectures() if a["name"] == "plain disc (baseline)")
    assert base["t90_days"] == pytest.approx(5.0, abs=0.2) and base["shape_exponent"] == pytest.approx(0.5, abs=0.05)


def test_the_stack_is_flagged_as_worse_than_the_baseline_per_pad():
    st = next(a for a in A.architectures() if a["name"] == "stack of sealed pads")
    assert st["slowdown_needed"] > 15


def test_the_arm_has_no_independent_measured_release_curve_so_it_is_unscoreable():
    g = A.gate()
    assert A.N_INDEPENDENT_MEASURED_CURVES == 0
    assert g["status"] == "UNSCOREABLE" and g["emit"] == "design_space"
    assert any("no independent measured release curve" in r for r in g["reasons"])


def test_the_screen_discriminates_it_passes_some_cells_and_not_most():
    rate = A.screen_pass_rate()
    assert 0.0 < rate < 0.9


def test_no_order_package_is_produced_for_this_arm():
    with pytest.raises(C.NoOrderPackage):
        C.order_package(TG.load_target("release_architecture"), A.gate())


@pytest.fixture(scope="module")
def space():
    return A.design_space()


def test_the_design_space_covers_the_uncertain_diffusivity(space):
    assert sorted(space["by_D_multiplier"]) == [0.25, 0.5, 1.0, 2.0, 4.0]
    for m, row in space["by_D_multiplier"].items():
        assert "plain_t90_days" in row and "depot_depletion_days_passing" in row


def test_at_the_sourced_diffusivity_the_passing_depletion_times_bracket_about_29_days(space):
    row = space["by_D_multiplier"][1.0]
    lo, hi = min(row["depot_depletion_days_passing"]), max(row["depot_depletion_days_passing"])
    assert lo <= 30 <= hi and hi - lo < 25


def test_a_plain_disc_never_reaches_the_target_band_for_any_diffusivity_tried(space):
    band_lo = A.SPEED_BAND[0] * 28.0
    assert max(r["plain_t90_days"] for r in space["by_D_multiplier"].values()) < band_lo


def test_depots_are_far_less_sensitive_to_the_unknown_diffusivity_than_a_plain_disc():
    rb = A.robustness()
    assert rb["plain_span_ratio"] == pytest.approx(16.0, rel=0.05)       # t90 ~ 1/D
    assert rb["depot_span_ratio"] < 1.6
    assert rb["depot_t90_range_days"][0] < 28 < rb["depot_t90_range_days"][1]


def test_the_bench_spec_has_three_arms_and_simulation_targets_labelled_low():
    b = A.bench_spec()
    assert [a["arm"] for a in b["arms"]] == ["plain disc", "depot disc", "granule control"]
    assert b["conf"] == "low" and "simulation" in b["predictions"]["note"].lower()
    assert b["mechanism_supported_if"]


def test_the_report_states_unscoreable_design_space_not_a_ranking_and_the_side_arm():
    md = A.render_markdown()
    for need in ("UNSCOREABLE", "design space", "not a ranking", "side arm", "bench"):
        assert need.lower() in md.lower(), need
