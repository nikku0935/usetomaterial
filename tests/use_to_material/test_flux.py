"""Stage 2 tests: the glucose -> alginate stoichiometric model.

The tests do NOT pre-assert what the ceiling is. They check that the model is carbon-
balanced, bounded by the carbon limit, internally consistent, and that the phase-1 lesson
is both written down and reproducible inside this model.
"""
import math

import pytest

from tools.use_to_material.design import flux as F

TOL = 1e-7


def test_every_internal_reaction_is_carbon_balanced():
    for name, imbalance in F.carbon_balance().items():
        assert abs(imbalance) < TOL, f"{name} is not carbon balanced ({imbalance})"


def test_solution_closes_the_carbon_balance():
    sol = F.solve()
    assert sol["status"] == "optimal"
    c = F.CARBON
    fl = sol["fluxes"]
    carbon_in = c["GLC"] * fl["EX_GLC"]
    carbon_out = c["ALG"] * fl["EX_ALG"] + c["CO2"] * fl["EX_CO2"]
    assert carbon_in == pytest.approx(carbon_out, abs=1e-6)


def test_yield_never_exceeds_the_carbon_limit():
    assert F.solve()["yield"] <= 1.0 + TOL


def test_ceiling_report_is_consistent_with_the_solution_and_asserts_no_answer_in_advance():
    rep = F.ceiling()
    assert rep["carbon_limit"] == 1.0
    assert rep["below_carbon_limit"] == (rep["yield"] < 1.0 - 1e-6)
    assert rep["conf"] == "low" and rep["note"]
    assert "no biomass" in rep["scope"].lower()


def test_more_respiratory_atp_never_lowers_the_yield():
    curve = F.yield_curve([0.25, 0.5, 1.0, 2.0, 3.0])
    ys = [y for _, y in curve]
    assert all(b >= a - TOL for a, b in zip(ys, ys[1:]))
    assert ys[0] < ys[-1]


def test_maintenance_demand_never_raises_the_yield():
    base = F.solve()["yield"]
    for atpm in (0.1, 0.5):
        assert F.solve(atpm=atpm)["yield"] <= base + TOL


# --- the phase-1 lesson, reproduced inside this model -------------------------------
def test_forced_ed_flux_is_infeasible_when_the_transhydrogenase_is_irreversible():
    assert F.forced_ed_scenario(thd="irreversible")["status"] == "infeasible"


def test_the_same_scenario_is_feasible_when_the_transhydrogenase_is_reversible():
    assert F.forced_ed_scenario(thd="reversible")["status"] == "optimal"


def test_phase1_names_a_metabolite_but_that_is_the_cheapest_patch_not_the_cause():
    bad = F.phase1_diagnosis(thd="irreversible")
    assert bad["slack"], "phase-1 should name something to patch"
    assert set(bad["slack"]) <= set(F.METABOLITES)
    assert "THD" not in bad["slack"]            # it never names the reaction that caused it
    fixed = F.phase1_diagnosis(thd="reversible")
    assert fixed["slack"] == {}                 # the real fix needed no patch at all


def test_the_phase1_lesson_is_written_in_the_docstring():
    doc = " ".join(F.__doc__.lower().split())      # collapse the docstring's line wrapping
    assert "phase-1" in doc and "cheapest place to patch" in doc
    assert "not the reaction that caused" in doc
    assert "reversib" in doc


# --- provenance ---------------------------------------------------------------------
def test_every_constant_carries_conf_and_note():
    for name, c in F.CONSTANTS.items():
        assert c["conf"] in {"high", "med", "low"}, name
        assert c["note"], name


def test_pathway_evidence_records_accessions_and_how_they_were_checked():
    assert F.PATHWAY_EVIDENCE["algA"]["accession"] == "C1DP85"
    assert F.PATHWAY_EVIDENCE["algD"]["accession"] == "P51585"
    for gene, ev in F.PATHWAY_EVIDENCE.items():
        assert ev["verified_via"] == "api", gene
        assert ev["conf"] in {"high", "med", "low"} and ev["note"], gene


def test_absence_of_phosphofructokinase_is_not_treated_as_proof():
    pfk = F.PATHWAY_EVIDENCE["pfkA"]
    assert pfk["accession"] is None
    assert "not proof" in pfk["note"].lower()


def test_the_model_states_its_own_simplifications():
    doc = F.__doc__.lower()
    assert "glucose dehydrogenase" in doc          # the periplasmic route we left out
    assert "fadh2" in doc                          # folded into NADH
    assert "unreviewed" in doc                     # the annotations are automated
