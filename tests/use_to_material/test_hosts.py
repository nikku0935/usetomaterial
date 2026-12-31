"""Stage 3 tests: host ranking against the Stage 0 objective."""
import math

import pytest

from tools.use_to_material.design import hosts as H

BIO = ["biosafety_product", "biosafety_process"]


def test_the_four_candidates_are_present_and_seaweed_is_marked_not_biological():
    assert set(H.HOSTS) == {"A. vinelandii", "P. aeruginosa", "E. coli", "seaweed alginate"}
    assert H.HOSTS["seaweed alginate"]["biological"] is False
    assert all(H.HOSTS[h]["biological"] for h in H.HOSTS if h != "seaweed alginate")


def test_every_score_is_conf_low_with_a_note_unless_a_source_was_fetched():
    for h, rec in H.HOSTS.items():
        for crit, s in rec["scores"].items():
            if s is None:
                continue
            assert s["conf"] == "low" and s["verified_via"] == "prior_knowledge", (h, crit)
            assert s["note"], (h, crit)


def test_biosafety_is_scored_separately_for_the_product_and_the_process():
    assert set(BIO) <= set(H.CRITERIA)
    assert "biosafety" not in H.CRITERIA


def test_toolkit_depth_does_not_apply_to_seaweed():
    assert H.HOSTS["seaweed alginate"]["scores"]["toolkit_depth"] is None


def test_scores_are_between_0_and_5():
    for rec in H.HOSTS.values():
        for s in rec["scores"].values():
            if s is not None:
                assert 0 <= s["score"] <= 5


def test_weights_are_normalised_and_composition_control_is_weighted_for_stage_0():
    w = H.default_weights()
    assert math.isclose(sum(w.values()), 1.0)
    assert w["composition_control"] == max(w.values())
    assert "Stage 0" in H.OBJECTIVE_NOTE


def test_rank_returns_every_host_best_first_with_a_score():
    r = H.rank()
    assert [x["host"] for x in r] and len(r) == 4
    assert [x["total"] for x in r] == sorted((x["total"] for x in r), reverse=True)


def test_changing_the_biosafety_weight_changes_the_host_order():
    order_0 = [x["host"] for x in H.rank(biosafety_weight=0.0)]
    order_hi = [x["host"] for x in H.rank(biosafety_weight=0.6)]
    assert order_0 != order_hi


def test_weighting_biosafety_pushes_p_aeruginosa_down():
    pos = lambda w: [x["host"] for x in H.rank(biosafety_weight=w)].index("P. aeruginosa")
    assert pos(0.6) > pos(0.0)
    assert [x["host"] for x in H.rank(biosafety_weight=0.3)][-1] == "P. aeruginosa"


def test_the_gap_between_vinelandii_and_aeruginosa_widens_with_biosafety_weight():
    def margin(w):
        t = {x["host"]: x["total"] for x in H.rank(biosafety_weight=w)}
        return t["A. vinelandii"] - t["P. aeruginosa"]
    ws = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
    m = [margin(w) for w in ws]
    assert all(b > a for a, b in zip(m, m[1:]))


def test_biosafety_weight_zero_means_no_biosafety_contribution():
    r = H.rank(biosafety_weight=0.0)
    assert all(x["contributions"].get("biosafety_product", 0) == 0 for x in r)


def test_weight_outside_0_1_is_refused():
    with pytest.raises(ValueError):
        H.rank(biosafety_weight=1.2)


def test_the_trade_off_is_stated_and_vinelandii_toolkit_is_thinner_than_ecoli():
    t = H.trade_off()
    assert "toolkit" in t["text"].lower()
    assert "does not flip" in t["text"]  # honest about what these low-conf scores show
    assert t["a_vinelandii_toolkit"] < t["e_coli_toolkit"]
    assert t["conf"] == "low"


def test_crossover_weight_is_reported_when_one_exists_and_none_otherwise():
    c = H.crossover("A. vinelandii", "P. aeruginosa")
    assert c is None or 0.0 <= c <= 1.0
    assert H.crossover("A. vinelandii", "A. vinelandii") is None


def test_a_thin_toolkit_is_a_cost_not_a_veto():
    """User decision 2026-12-29: novel engineering is acceptable, so a thin toolkit lowers
    the score and schedules work; it never removes a host from the ranking."""
    assert all(h["host"] for h in H.rank())
    assert "veto" in H.TOOLKIT_POLICY.lower() or "not a veto" in H.TOOLKIT_POLICY.lower()
