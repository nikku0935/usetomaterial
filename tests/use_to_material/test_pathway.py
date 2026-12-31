"""Stage 3 tests: the alginate route in A. vinelandii, checked against saved UniProt records.

The tests read data/uniprot/*.json (fetched from the UniProt REST API and committed) so the
check is reproducible offline. Fetching itself is tested with a stub: no network in pytest.
"""
import json
import re
from pathlib import Path

import pytest

from tools.use_to_material.design import pathway as P

ROOT = Path(__file__).resolve().parents[2]
SIX = {"alg8": "P94199", "alg44": "P94200", "algG": "P70805",
       "algE4": "Q44493", "algE1": "Q44494", "algE6": "Q9ZFH0"}


def test_the_six_accessions_are_the_guides_six():
    assert {g: v["accession"] for g, v in P.GENES.items()} == SIX


def test_every_asserted_fact_carries_conf_and_note():
    for g, v in P.GENES.items():
        assert v["conf"] in {"high", "med", "low"}, g
        assert v["note"], g


def test_saved_records_exist_for_every_accession():
    for acc in SIX.values():
        assert (ROOT / "data" / "uniprot" / f"{acc}.json").is_file(), acc


def test_the_accession_check_has_an_empty_disagreement_list():
    records = P.load_saved_records()
    assert P.verify_all(records) == []


def test_a_wrong_length_is_reported_not_ignored():
    records = P.load_saved_records()
    records["P94199"]["sequence"]["length"] = 491
    out = P.verify_all(records)
    assert any("P94199" in d and "length" in d for d in out)


def test_a_wrong_organism_is_reported():
    records = P.load_saved_records()
    records["P70805"]["organism"]["scientificName"] = "Pseudomonas aeruginosa"
    assert any("P70805" in d and "organism" in d for d in P.verify_all(records))


def test_a_wrong_protein_name_is_reported():
    records = P.load_saved_records()
    records["Q44494"]["proteinDescription"]["recommendedName"]["fullName"]["value"] = "Lysozyme"
    assert any("Q44494" in d and "name" in d for d in P.verify_all(records))


def test_a_missing_record_is_a_disagreement():
    records = P.load_saved_records()
    del records["Q44493"]
    assert any("Q44493" in d for d in P.verify_all(records))


def test_a_length_that_disagrees_with_the_sequence_itself_is_reported():
    records = P.load_saved_records()
    records["P94200"]["sequence"]["value"] = records["P94200"]["sequence"]["value"][:-1]
    assert any("P94200" in d for d in P.verify_all(records))


def test_every_entry_is_reviewed():
    for acc, rec in P.load_saved_records().items():
        assert "reviewed" in rec["entryType"].lower() and "unreviewed" not in rec["entryType"].lower(), acc


# ---- residue check: a partial match is worse than none, so it aborts -------------------------

def test_position_1_is_methionine_in_every_fetched_protein():
    for acc, rec in P.load_saved_records().items():
        P.check_residue(rec, 1, "M")


def test_asserting_position_1_is_not_M_raises():
    rec = P.load_saved_records()["P94199"]
    with pytest.raises(P.MutationMismatch):
        P.check_residue(rec, 1, "K")


def test_position_zero_and_past_the_end_raise():
    rec = P.load_saved_records()["P94200"]
    with pytest.raises(P.MutationMismatch):
        P.check_residue(rec, 0, "M")
    with pytest.raises(P.MutationMismatch):
        P.check_residue(rec, rec["sequence"]["length"] + 1, "M")


def test_positions_are_one_based():
    rec = P.load_saved_records()["P94199"]
    assert P.residue_at(rec, 1) == rec["sequence"]["value"][0]
    assert P.residue_at(rec, rec["sequence"]["length"]) == rec["sequence"]["value"][-1]


def test_a_mutation_list_aborts_if_any_single_entry_mismatches():
    recs = P.load_saved_records()
    good = {"gene": "alg8", "position": 1, "wild_type": "M", "mutant": "A"}
    bad = {"gene": "alg44", "position": 1, "wild_type": "K", "mutant": "A"}
    P.check_mutations([good], recs)
    with pytest.raises(P.MutationMismatch) as e:
        P.check_mutations([good, bad], recs)
    assert "alg44" in str(e.value)


def test_no_mutation_is_in_use_and_the_module_says_so():
    assert P.MUTATIONS_IN_USE == []
    assert "no mutation" in P.mutation_status().lower()
    P.check_mutations(P.MUTATIONS_IN_USE, P.load_saved_records())  # empty list passes trivially


# ---- block patterns: never stated as fact -----------------------------------------------------

def test_block_pattern_claims_are_med_search_summaries_and_not_upgradable():
    claims = P.BLOCK_PATTERN_CLAIMS
    assert {"algE4", "algE1", "algE6"} <= set(claims)
    for g, c in claims.items():
        assert c["conf"] == "med", g
        assert c["verified_via"] == "search_summary", g
        assert c["papers_read"] is False, g
        assert c["note"], g
        assert not P.can_upgrade(c), g


def test_a_claim_upgrades_only_once_the_original_paper_is_recorded_as_read():
    c = dict(P.BLOCK_PATTERN_CLAIMS["algE1"])
    c["papers_read"] = True
    c["paper"] = "doi:10.xxxx/placeholder"
    assert P.can_upgrade(c)
    c["paper"] = None
    assert not P.can_upgrade(c)


def test_the_shortlist_follows_the_g_block_target_and_flags_algE4():
    s = P.epimerase_shortlist(target="G-block")
    assert set(s["shortlist"]) == {"algE1", "algE6"}
    assert "algE4" in s["probably_wrong_lever"]
    assert s["conf"] == "med"


def test_the_shortlist_for_an_open_target_lists_everything_undecided():
    s = P.epimerase_shortlist(target="open")
    assert s["decided"] is False and set(s["shortlist"]) >= {"algE1", "algE4", "algE6"}


# ---- fetching: plain User-Agent, no personal detail, no network in tests ---------------------

def test_fetch_url_is_the_uniprot_rest_json_endpoint():
    assert P.record_url("P94199") == "https://rest.uniprot.org/uniprotkb/P94199.json"


def test_user_agent_is_plain_and_carries_no_personal_detail():
    ua = P.USER_AGENT
    assert re.fullmatch(r"[A-Za-z0-9_.\-/ ]+", ua)
    assert "@" not in ua and "nishu" not in ua.lower() and "pranshu" not in ua.lower()


def test_fetch_all_saves_one_file_per_accession_and_a_manifest(tmp_path):
    seen = []

    def stub(url, headers):
        seen.append((url, dict(headers)))
        acc = url.rsplit("/", 1)[1].removesuffix(".json")
        return json.dumps({"primaryAccession": acc}).encode()

    P.fetch_all(tmp_path, fetcher=stub, fetched_on="2026-12-29")
    assert sorted(p.name for p in tmp_path.glob("*.json")) == sorted(
        [f"{a}.json" for a in SIX.values()] + ["manifest.json"])
    assert all(h["User-Agent"] == P.USER_AGENT for _, h in seen)
    assert all("@" not in str(h) for _, h in seen)
    man = json.loads((tmp_path / "manifest.json").read_text())
    assert man["fetched_on"] == "2026-12-29" and set(man["accessions"]) == set(SIX.values())
