"""Stage 4 side arm: the AlgE1 block-pattern arm. Almost nothing here can be scored, and it says so."""
import pytest

from tools.use_to_material.design import calibration as C
from tools.use_to_material.design import pathway as P
from tools.use_to_material.design import protein_arm as PA
from tools.use_to_material.design import targets as TG


def test_protected_residues_are_the_catalytic_five_and_are_verified_in_algE1():
    prot = PA.protected_residues()
    assert [(r["position"], r["wild_type"]) for r in prot] == [(149, "Y"), (152, "D"), (154, "H"), (155, "E"), (178, "D")]
    assert all(r["checked_against"] == "Q44494" and r["conf"] == "high" for r in prot)
    assert all("first A-module" in r["numbering"] for r in prot)


def test_protection_aborts_if_the_sequence_disagrees():
    recs = P.load_saved_records()
    s = recs["Q44494"]["sequence"]["value"]
    recs["Q44494"]["sequence"]["value"] = s[:148] + "W" + s[149:]        # break position 149
    with pytest.raises(P.MutationMismatch):
        PA.protected_residues(recs)


def test_position_307_is_already_tyrosine_in_algE1_so_the_known_gain_mutation_does_not_apply():
    pos = PA.position_of_interest()
    assert pos["position"] == 307 and pos["algE1_residue"] == "Y" and pos["algE4_residue"] == "F"
    assert "already" in pos["note"].lower()


def test_calibration_points_are_homolog_points_not_algE1_points():
    pts = PA.calibration_points()
    assert len(pts) == 2 and all(p["is_target_protein"] is False for p in pts)
    assert {p["mutation"] for p in pts} == {"Y307F", "F307Y"}


def test_the_arm_is_unscoreable_with_fewer_than_three_points_and_emits_a_design_space():
    g = PA.gate()
    assert g["status"] == "UNSCOREABLE" and g["emit"] == "design_space"
    ds = PA.design_space()
    assert ds["ranking"] is None and ds["protect"] and ds["note"]
    assert "no single substitution" in ds["recommendation"].lower()


def test_no_order_package_for_the_protein_arm():
    with pytest.raises(C.NoOrderPackage):
        C.order_package(TG.load_target("algE1_pattern"), PA.gate())


def test_structure_work_is_recorded_as_deferred_not_silently_skipped():
    d = PA.deferred()
    assert {"structure search", "mutant-in-coordinate-file check", "missing-structure fraction",
            "metal zone from coordinates", "language model"} <= set(d)
