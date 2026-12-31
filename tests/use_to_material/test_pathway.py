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

def test_block_pattern_claims_now_cite_papers_that_were_read():
    # Stage 3 (first pass) used to assert: every claim is conf med, verified_via search_summary,
    # papers_read False, and NOT upgradable. The epimerase-papers pass (2026-12-31) read the
    # original papers via the Europe PMC / NCBI APIs, so the claims are upgraded, but only as far
    # as each paper's own text supports, and only with the process that produced them.
    claims = P.BLOCK_PATTERN_CLAIMS
    assert {"algE4", "algE1", "algE6"} <= set(claims)
    for g, c in claims.items():
        assert c["conf"] == "high", g
        assert c["verified_via"] in {"paper_abstract_api", "paper_full_text_api"}, g
        assert c["papers_read"] is True and c["paper"].startswith("doi:10."), g
        assert c["process"] and c["scope"] and c["note"], g
        assert P.can_upgrade(c), g
        assert c["sources"] and all(src["doi"].startswith("10.") and src["read"] in {"abstract", "full_text"}
                                    for src in c["sources"]), g


def test_a_claim_without_a_named_paper_that_was_read_is_not_upgradable():
    c = dict(P.BLOCK_PATTERN_CLAIMS["algE1"])
    c["papers_read"] = False
    assert not P.can_upgrade(c)
    c["papers_read"] = True
    c["paper"] = None
    assert not P.can_upgrade(c)


def test_what_each_epimerase_makes_matches_what_the_papers_say():
    c = P.BLOCK_PATTERN_CLAIMS
    assert "alternating" in c["algE4"]["pattern"].lower()
    assert "long" in c["algE1"]["pattern"].lower() and "G-block" in c["algE1"]["pattern"]
    assert "shorter" in c["algE6"]["pattern"].lower()


def test_the_claims_say_they_are_in_vitro_and_never_a_property_of_the_pad():
    for g, c in P.BLOCK_PATTERN_CLAIMS.items():
        assert "in vitro" in c["scope"].lower(), g
        assert "not a measurement on the pad" in c["scope"].lower(), g


def test_the_shortlist_follows_the_g_block_target_and_flags_algE4():
    s = P.epimerase_shortlist(target="G-block")
    assert s["shortlist"] == ["algE1", "algE6"]      # algE1 first: longest G-blocks reported
    assert s["preferred"] == "algE1"
    assert "algE4" in s["probably_wrong_lever"]
    assert s["conf"] == "high"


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


# ---- residues named by the papers: checked against OUR sequences ------------------------------

def test_every_literature_residue_holds_what_the_paper_says_in_our_sequences():
    recs = P.load_saved_records()
    P.check_mutations(P.LITERATURE_RESIDUES, recs)      # raises on any single mismatch


def test_the_gatekeeper_residue_is_Y_in_G_block_formers_and_F_in_algE4():
    recs = P.load_saved_records()
    held = {g: P.residue_at(recs[P.GENES[g]["accession"]], 307) for g in ("algE1", "algE6", "algE4")}
    assert held == {"algE1": "Y", "algE6": "Y", "algE4": "F"}


def test_the_catalytic_residues_named_in_the_paper_hold_in_algE6():
    recs = P.load_saved_records()
    held = "".join(P.residue_at(recs["Q9ZFH0"], i) for i in (149, 152, 154, 155, 178))
    assert held == "YDHED"


def test_a_misnumbered_literature_residue_aborts():
    recs = P.load_saved_records()
    bad = [dict(P.LITERATURE_RESIDUES[0], position=P.LITERATURE_RESIDUES[0]["position"] + 1)]
    with pytest.raises(P.MutationMismatch):
        P.check_mutations(bad, recs)


def test_literature_residues_carry_source_numbering_and_conf():
    for r in P.LITERATURE_RESIDUES:
        assert r["source"]["doi"] and r["numbering"] and r["conf"] == "high" and r["note"], r


def test_candidate_mutations_pass_the_residue_check_but_are_not_in_use():
    recs = P.load_saved_records()
    assert {(m["gene"], m["position"], m["wild_type"], m["mutant"]) for m in P.CANDIDATE_MUTATIONS} == {
        ("algE6", 307, "Y", "F"), ("algE4", 307, "F", "Y")}
    P.check_mutations(P.CANDIDATE_MUTATIONS, recs)
    assert P.MUTATIONS_IN_USE == []
    assert all(m["in_use"] is False for m in P.CANDIDATE_MUTATIONS)


def test_a_reported_effect_is_stored_only_with_the_process_that_produced_it():
    for m in P.CANDIDATE_MUTATIONS:
        assert m["reported_effect"] and "NMR" in m["process"] and "in vitro" in m["process"].lower(), m
        assert m["source"]["read"] == "full_text"


def test_f307y_in_algE4_is_reported_as_a_minor_gain_so_it_is_not_the_g_block_route():
    m = next(m for m in P.CANDIDATE_MUTATIONS if m["gene"] == "algE4")
    assert "minor" in m["reported_effect"].lower()
    assert "algE1" in m["note"] or "AlgE1" in m["note"]


# ---- other findings from the papers -----------------------------------------------------------

def test_published_evidence_records_each_finding_with_process_and_scope():
    ev = P.EVIDENCE
    assert {"epimerase_on_commercial_alginate", "algE7_is_epimerase_and_lyase",
            "algE1_two_catalytic_modules"} <= set(ev)
    for k, e in ev.items():
        assert e["conf"] == "high" and e["source"]["doi"] and e["source"]["read"] == "abstract", k
        assert e["process"] and e["scope"] and e["note"], k


def test_epimerase_on_commercial_alginate_records_the_numbers_with_their_process():
    e = P.EVIDENCE["epimerase_on_commercial_alginate"]
    assert e["values"] == {"g_content_before_pct": 32, "g_content_after_pct_max": 81}
    assert "AlgE1" in e["process"] and "AlgE4" in e["process"]
    assert "oligomer" in e["scope"].lower() and "not" in e["scope"].lower()
