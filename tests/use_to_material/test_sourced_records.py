"""Sourcing-pass tests: what was found, how it was checked, and what was NOT found.

CLAUDE.md grades: high = checked this session against a primary source or an
API; med = a review or search result, not primary; low = unverified prior
knowledge. A search-result summary can never be `high`.
"""
import math

import pytest

from tools.use_to_material.design import process as P
from tools.use_to_material.design import sourced_records as S

VERIFIED_HIGH = {"api", "page_read"}
EVIDENCE_FIELDS = ("id", "topic", "requirement", "finding", "source",
                   "verified_via", "conf", "limitation")


def test_every_measurement_passes_the_record_gate():
    table = []
    for rec in S.MEASUREMENTS:
        P.file_record(dict(rec), table=table)
    assert len(table) == len(S.MEASUREMENTS) > 0


def test_every_evidence_item_carries_its_provenance():
    for ev in S.EVIDENCE:
        for f in EVIDENCE_FIELDS:
            assert ev.get(f), f"{ev.get('id')} is missing {f}"
        assert ev["conf"] in {"high", "med", "low"}, ev["id"]
        assert ev["verified_via"] in {"api", "page_read", "search_summary", "prior_knowledge"}, ev["id"]


def test_high_confidence_requires_an_api_or_a_page_actually_read():
    for ev in list(S.EVIDENCE) + list(S.MEASUREMENTS):
        if ev["conf"] == "high":
            assert ev["verified_via"] in VERIFIED_HIGH, (
                f"{ev.get('id') or ev.get('property')} is high but was only {ev['verified_via']}")


def test_a_search_summary_is_never_high():
    for ev in S.EVIDENCE:
        if ev["verified_via"] == "search_summary":
            assert ev["conf"] != "high", ev["id"]


def test_every_source_is_a_link_or_a_doi():
    for ev in list(S.EVIDENCE) + list(S.MEASUREMENTS):
        src = ev["source"].lower()
        assert "http" in src or "doi" in src, ev.get("id") or ev.get("property")


def test_salt_collapses_water_uptake_by_13x_in_the_measured_composite():
    """Kalaleh et al. (arXiv 1311.6445): 1002 g/g in water, 77 g/g in 0.9% NaCl."""
    ratio = S.salt_retention_ratio("NaCl", "0.9%")
    assert math.isclose(ratio, 77 / 1002, rel_tol=1e-9)
    assert math.isclose(1 / ratio, 13.0, rel_tol=0.01)


def test_multivalent_cations_collapse_it_further():
    assert S.salt_retention_ratio("CaCl2", "0.9%") < S.salt_retention_ratio("NaCl", "0.9%")
    assert S.salt_retention_ratio("AlCl3", "0.9%") < S.salt_retention_ratio("CaCl2", "0.9%")


def test_polyacrylate_backbone_biodegradation_is_nowhere_near_en_17033():
    """Wilske 2014: backbone 0.12-0.24 % per 6 months. EN 17033 asks for 90 % in 2 years.
    The two-year figure is OUR extrapolation (x4), not the authors', and is flagged so."""
    assert S.POLYACRYLATE_BACKBONE_PCT_PER_6_MONTHS == (0.12, 0.24)
    assert math.isclose(S.extrapolated_two_year_pct(), 0.96)      # 0.24 x 4
    assert S.extrapolated_two_year_pct() < 90.0 / 50
    assert S.EXTRAPOLATION_NOTE and "our own" in S.EXTRAPOLATION_NOTE.lower()


def test_what_was_not_found_is_recorded_with_a_next_step():
    ids = {nf["item"] for nf in S.NOT_FOUND}
    assert {"plant_demand_ml_per_day", "ceiling_factors", "succulent_ec_limit"} <= ids
    for nf in S.NOT_FOUND:
        assert nf["tried"] and nf["next_step"], nf["item"]


def test_succulent_ec_limit_is_not_invented_from_general_benchmarks():
    ev = {e["id"]: e for e in S.EVIDENCE}
    assert "succulent" in ev["ufifas_ec_thresholds"]["limitation"].lower()
    assert "not" in ev["ufifas_ec_thresholds"]["limitation"].lower()


def test_alginate_food_safety_is_not_claimed_as_pet_or_child_safety_of_the_pad():
    ev = {e["id"]: e for e in S.EVIDENCE}
    lim = ev["efsa_alginate_food_additive"]["limitation"].lower()
    assert "food" in lim and "pad" in lim


def test_epimerase_accessions_are_recorded_with_lengths():
    assert S.ACCESSIONS["algE4"] == ("Q44493", 553)
    assert S.ACCESSIONS["algE6"][0] == "Q9ZFH0"
    assert S.ACCESSIONS["algE1"][0] == "Q44494"
    for name, (acc, length) in S.ACCESSIONS.items():
        assert acc and length > 0, name


def test_algE4_is_recorded_as_an_alternating_block_maker_not_a_g_block_maker():
    ev = {e["id"]: e for e in S.EVIDENCE}["alge_block_patterns"]
    assert "alternating" in ev["finding"].lower()
    assert ev["conf"] == "med"


def test_markdown_report_lists_every_finding_and_every_gap():
    text = S.render_markdown()
    for ev in S.EVIDENCE:
        assert ev["id"] in text
    for nf in S.NOT_FOUND:
        assert nf["item"] in text
    assert "NOT FOUND" in text
    assert "high" in text and "med" in text


def test_markdown_report_states_that_no_spec_target_was_changed():
    assert "no spec target was changed" in S.render_markdown().lower()


def test_report_cli_writes_the_file(tmp_path):
    out = tmp_path / "sourcing.md"
    assert S.main(["--out", str(out)]) == 0
    assert "NOT FOUND" in out.read_text()
