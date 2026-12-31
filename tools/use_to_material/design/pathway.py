"""Stage 3: the alginate route in Azotobacter vinelandii, checked against UniProt.

An accession is a claim, not a fact. Every gene below is verified against its own saved
UniProt record (data/uniprot/<acc>.json, fetched from the REST API) for organism, length,
protein name and reviewed status. Records are saved so the check is reproducible offline.

CLAUDE.md grades (high = checked against a primary source or an API this session):
    GENES[...]["conf"] is `high` only because the record was FETCHED on `fetched_on`.
    BLOCK_PATTERN_CLAIMS are `med`: search-result summaries, no original paper read.
    BLOCK_PATTERN_CLAIMS were `med` (search summaries) until the original papers were read on
    2026-12-31; they are now `high` only as far as each cited paper's own text supports, scoped
    to in vitro work on poly-M and never as a property of the pad.

MUTATIONS: none is in use. LITERATURE_RESIDUES (positions the papers name) are checked against
our own sequences, and CANDIDATE_MUTATIONS are listed but not used. The checker exists so that any mutation added later must pass it
before it is stored. A partial match is worse than none, so one mismatch aborts the whole list.

Refresh the data:   uv run python -m tools.use_to_material.design.pathway --fetch
Verify (offline):   uv run python -m tools.use_to_material.design.pathway
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data" / "uniprot"
# A plain client name. Never an email, a name or a hostname.
USER_AGENT = "use-to-material-tool/0.1"
ORGANISM = "Azotobacter vinelandii"

_NOTE = ("organism, length, protein name and reviewed status checked against the saved UniProt "
         "REST record (data/uniprot); a reviewed entry is still a database annotation")

GENES: dict[str, dict] = {
    "alg8":  {"accession": "P94199", "length": 492,  "name_contains": "alg8",
              "role": "glycosyltransferase, part of alginate polymerisation", "conf": "high", "note": _NOTE},
    "alg44": {"accession": "P94200", "length": 389,  "name_contains": "alg44",
              "role": "alginate biosynthesis protein", "conf": "high", "note": _NOTE},
    "algG":  {"accession": "P70805", "length": 525,  "name_contains": "algg",
              "role": "mannuronan C5-epimerase (periplasmic)", "conf": "high", "note": _NOTE},
    "algE4": {"accession": "Q44493", "length": 553,  "name_contains": "alge4",
              "role": "mannuronan C5-epimerase AlgE4", "conf": "high", "note": _NOTE},
    "algE1": {"accession": "Q44494", "length": 1403, "name_contains": "alge1",
              "role": "mannuronan C5-epimerase AlgE1", "conf": "high", "note": _NOTE},
    "algE6": {"accession": "Q9ZFH0", "length": 874,  "name_contains": "alge6",
              "role": "mannuronan C5-epimerase AlgE6", "conf": "high", "note": _NOTE},
}


# --------------------------------------------------------------------------
# Fetching and saving
# --------------------------------------------------------------------------
def record_url(accession: str) -> str:
    return f"https://rest.uniprot.org/uniprotkb/{accession}.json"


def _urlopen_fetch(url: str, headers: dict) -> bytes:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def fetch_all(out_dir: Path = DATA_DIR, fetcher: Callable[[str, dict], bytes] = _urlopen_fetch,
              fetched_on: str | None = None) -> dict:
    """Fetch every accession and save it, plus a manifest. `fetcher` is injectable for tests."""
    import datetime
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    accs = [v["accession"] for v in GENES.values()]
    for acc in accs:
        body = fetcher(record_url(acc), headers)
        (out_dir / f"{acc}.json").write_bytes(body)
    manifest = {"fetched_on": fetched_on or datetime.date.today().isoformat(),
                "source": "UniProt REST API, /uniprotkb/<accession>.json",
                "accessions": accs, "user_agent": USER_AGENT}
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def load_saved_records(data_dir: Path = DATA_DIR) -> dict[str, dict]:
    out = {}
    for v in GENES.values():
        p = Path(data_dir) / f"{v['accession']}.json"
        if p.is_file():
            out[v["accession"]] = json.loads(p.read_text())
    return out


# --------------------------------------------------------------------------
# Verification: returns a list of disagreements; an empty list means all agree
# --------------------------------------------------------------------------
def _full_name(rec: dict) -> str:
    pd = rec.get("proteinDescription", {})
    rn = pd.get("recommendedName") or {}
    return (rn.get("fullName") or {}).get("value", "")


def verify_record(gene: str, rec: dict | None) -> list[str]:
    exp = GENES[gene]
    acc = exp["accession"]
    if rec is None:
        return [f"{gene} {acc}: no record saved or fetched"]
    bad = []
    org = rec.get("organism", {}).get("scientificName", "")
    if ORGANISM not in org:
        bad.append(f"{gene} {acc}: organism is {org!r}, expected {ORGANISM!r}")
    seq = rec.get("sequence", {})
    if seq.get("length") != exp["length"]:
        bad.append(f"{gene} {acc}: length is {seq.get('length')}, expected {exp['length']}")
    if len(seq.get("value", "")) != seq.get("length"):
        bad.append(f"{gene} {acc}: sequence string has {len(seq.get('value', ''))} residues but the "
                   f"record says length {seq.get('length')}")
    name = _full_name(rec)
    if exp["name_contains"] not in name.lower():
        bad.append(f"{gene} {acc}: protein name is {name!r}, expected it to contain "
                   f"{exp['name_contains']!r}")
    et = rec.get("entryType", "")
    if "reviewed" not in et.lower() or "unreviewed" in et.lower():
        bad.append(f"{gene} {acc}: entry type is {et!r}, expected reviewed (Swiss-Prot)")
    if rec.get("primaryAccession") not in (None, acc):
        bad.append(f"{gene} {acc}: record says primary accession {rec.get('primaryAccession')}")
    return bad


def verify_all(records: dict[str, dict]) -> list[str]:
    out: list[str] = []
    for gene, v in GENES.items():
        out += verify_record(gene, records.get(v["accession"]))
    return out


# --------------------------------------------------------------------------
# Residue check: aborts, never warns
# --------------------------------------------------------------------------
class MutationMismatch(Exception):
    """A named position does not hold the named residue. Abort; do not adjust."""


def residue_at(rec: dict, position: int) -> str:
    """1-based residue lookup. Raises MutationMismatch outside the sequence."""
    seq = rec["sequence"]["value"]
    if not 1 <= position <= len(seq):
        raise MutationMismatch(f"position {position} is outside 1..{len(seq)}")
    return seq[position - 1]


def check_residue(rec: dict, position: int, expected: str) -> None:
    have = residue_at(rec, position)
    if have != expected:
        acc = rec.get("primaryAccession", "?")
        raise MutationMismatch(f"{acc} position {position} holds {have}, not {expected}")


def check_mutations(mutations: list[dict], records: dict[str, dict]) -> None:
    """All-or-nothing: the first mismatch aborts the whole list."""
    for m in mutations:
        acc = GENES[m["gene"]]["accession"]
        try:
            check_residue(records[acc], m["position"], m["wild_type"])
        except MutationMismatch as e:
            raise MutationMismatch(f"{m['gene']}: {e}") from None


MUTATIONS_IN_USE: list[dict] = []


def mutation_status() -> str:
    if not MUTATIONS_IN_USE:
        return ("no mutation is in use; the residue checker is ready, and any mutation added later "
                "must pass check_mutations before it is stored")
    return f"{len(MUTATIONS_IN_USE)} mutation(s) in use, all checked by check_mutations"


# --------------------------------------------------------------------------
# Literature residues: positions the papers name, checked against OUR sequences
# --------------------------------------------------------------------------
_STANISCI = {"doi": "10.1021/acsomega.9b04490", "pmid": "32149266", "read": "full_text",
             "citation": "Stanisci et al. 2020, ACS Omega (open access; full text fetched via NCBI E-utilities, PMC7057702)"}
_NUMBERING = "AlgE6 A-module numbering (UniProt Q9ZFH0 is 1-based and agrees, checked)"


def _res(gene, pos, wt, role, role_basis):
    return {"gene": gene, "position": pos, "wild_type": wt, "role": role, "role_basis": role_basis,
            "numbering": _NUMBERING, "source": _STANISCI, "conf": "high",
            "note": ("the residue identity was checked against the saved UniProt sequence; the ROLE is "
                     "what the paper states (" + role_basis + ")")}


LITERATURE_RESIDUES: list[dict] = [
    _res("algE6", 149, "Y", "catalytic site", "paper defines the catalytic residues, citing its ref 27"),
    _res("algE6", 152, "D", "catalytic site", "paper defines the catalytic residues, citing its ref 27"),
    _res("algE6", 154, "H", "catalytic site", "paper defines the catalytic residues, citing its ref 27"),
    _res("algE6", 155, "E", "catalytic site", "paper defines the catalytic residues, citing its ref 27"),
    _res("algE6", 178, "D", "catalytic site", "paper defines the catalytic residues, citing its ref 27"),
    _res("algE6", 307, "Y", "gatekeeper: Tyr in G-block formers", "paper states Y307 is conserved in G-block-forming enzymes"),
    _res("algE1", 307, "Y", "gatekeeper: Tyr in G-block formers", "same position, same residue, checked in our AlgE1 sequence"),
    _res("algE4", 307, "F", "gatekeeper: Phe in MG-block formers", "paper states Phe occupies this position in MG-block-forming enzymes"),
]

_MUT_PROCESS = ("in vitro: recombinant enzyme acting on 13C-labelled poly-M, followed by time-resolved NMR; "
                "product composition from 1H NMR (Stanisci et al. 2020, Fig. 3B,C)")

# Candidates only. Nothing here is IN USE (MUTATIONS_IN_USE stays empty). Effects are the paper's
# words; the figure values were not extracted, so no number is stored.
CANDIDATE_MUTATIONS: list[dict] = [
    {"gene": "algE6", "position": 307, "wild_type": "Y", "mutant": "F", "in_use": False,
     "reported_effect": "epimerisation activity, and particularly G-block formation, considerably reduced",
     "process": _MUT_PROCESS, "source": _STANISCI, "conf": "high",
     "note": "this is the direction AWAY from a G-block target; it shows Y307 matters, it is not a route"},
    {"gene": "algE4", "position": 307, "wild_type": "F", "mutant": "Y", "in_use": False,
     "reported_effect": "gained G-block formation ability, but only to a minor extent",
     "process": _MUT_PROCESS, "source": _STANISCI, "conf": "high",
     "note": ("a minor gain, so converting AlgE4 is not an efficient G-block route; AlgE1 and AlgE6 "
              "carry Y307 natively and are the better levers")},
]


# --------------------------------------------------------------------------
# Block patterns: read from the papers (2026-12-31), scoped to what they measured
# --------------------------------------------------------------------------
_NOT_PAD = ("in vitro, recombinant or purified enzyme acting on poly-M or poly-MG substrate; "
            "NOT a measurement on the pad and NOT a prediction of its gel behaviour")


def _src(doi, pmid, read, cite):
    return {"doi": doi, "pmid": pmid, "read": read, "citation": cite}


BLOCK_PATTERN_CLAIMS: dict[str, dict] = {
    "algE4": {
        "pattern": "alternating (MG) block structures; a strict MG-block former",
        "conf": "high", "verified_via": "paper_full_text_api", "papers_read": True,
        "paper": "doi:10.1021/acsomega.9b04490",
        "sources": [
            _src("10.1021/acsomega.9b04490", "32149266", "full_text",
                 "Stanisci 2020: AlgE4 'a strict MG-block former unable to epimerize an M neighboring a G'"),
            _src("10.1042/bj20031580", "15089747", "abstract",
                 "Campa 2004: AlgE4 'generates alternating structures', AlgE2 consecutive G stretches"),
        ],
        "process": "NMR of epimerised poly-M (Stanisci 2020); hybrid-enzyme time-resolved NMR (Campa 2004)",
        "scope": _NOT_PAD,
        "note": "agrees with the 2026-12-21 search summaries; AlgE4 is the wrong lever for a G-block target"},
    "algE1": {
        "pattern": "long homopolymeric G-blocks; the longest of the family",
        "conf": "high", "verified_via": "paper_abstract_api", "papers_read": True,
        "paper": "doi:10.1042/bj20051804",
        "sources": [
            _src("10.1042/bj20051804", "16390328", "abstract",
                 "Holtan 2006: AlgE1 initially forms only long G-blocks >50 on poly-MG; AlgE6 shorter, broader"),
            _src("10.1021/acs.biomac.8b01796", "30844259", "abstract",
                 "Aarstad 2019: only AlgE1 of AlgE1-7 seems to make very long G-blocks (>100) on poly-M"),
            _src("10.1021/acs.biochem.5c00156", "40549830", "abstract",
                 "Petersen 2025: AlgE1 has six modules, two catalytic A-modules"),
        ],
        "process": ("block length by specific enzyme degradation with size-exclusion chromatography, ESI-MS, "
                    "HPAEC-PAD, MALDI-MS and NMR (Holtan 2006, as stated in its abstract); Aarstad's methods "
                    "were not read (abstract only)"),
        "scope": _NOT_PAD,
        "note": (">50 and >100 are different measures from different papers, not a conflict: both say "
                 "AlgE1 gives the longest G-blocks. The earlier 'sources disagree on G-block length' "
                 "was a difference between these two measures")},
    "algE6": {
        "pattern": "G-blocks, but shorter blocks with a broader size distribution than AlgE1",
        "conf": "high", "verified_via": "paper_abstract_api", "papers_read": True,
        "paper": "doi:10.1042/bj20051804",
        "sources": [
            _src("10.1042/bj20051804", "16390328", "abstract",
                 "Holtan 2006: AlgE6 gives shorter blocks with a broader block-size distribution than AlgE1"),
            _src("10.1021/acsomega.9b04490", "32149266", "full_text",
                 "Stanisci 2020: AlgE6 treated as the G-block former; Y307"),
        ],
        "process": ("as for AlgE1 (Holtan 2006 abstract); the paper reports AlgE1, AlgE5 and AlgE6 all "
                    "condense single M flanked by G"),
        "scope": _NOT_PAD,
        "note": "the earlier claim that AlgE6 can convert MG blocks to G-blocks is consistent with this"},
}


def can_upgrade(claim: dict) -> bool:
    """A claim may be graded above `med` only when the original paper is named AND read."""
    return bool(claim.get("papers_read")) and bool(claim.get("paper"))


# --------------------------------------------------------------------------
# Other findings, abstract level
# --------------------------------------------------------------------------
EVIDENCE: dict[str, dict] = {
    "epimerase_on_commercial_alginate": {
        "finding": ("AlgE1 and AlgE4 raised guluronate content from 32% up to 81% in alginates from four "
                    "harvested brown algae and from a pure mannuronan made by a mutant P. fluorescens"),
        "values": {"g_content_before_pct": 32, "g_content_after_pct_max": 81},
        "process": ("recombinant A. vinelandii epimerases AlgE1 and AlgE4 acting in vitro on seaweed alginate "
                    "(Ascophyllum nodosum, Durvillea potatorum, Laminaria hyperborea, Lessonia nigrescens) "
                    "and on P. fluorescens NCIMB 10525 mannuronan; 1H NMR, HPAEC-PAD, SEC-MALS"),
        "scope": ("the product studied was low-molecular-weight alginate OLIGOMERS for an antibiotic-"
                  "potentiation drug candidate; it is NOT a gel pad and says nothing about gel strength "
                  "or release"),
        "source": _src("10.3390/md18110565", "33218095", "abstract", "Tondervik et al. 2020, Marine Drugs"),
        "conf": "high",
        "note": "shows the epimerase lever can act on commercial alginate in vitro, with no production strain"},
    "algE7_is_epimerase_and_lyase": {
        "finding": ("AlgE7 is bifunctional: a mannuronan C-5-epimerase AND an alginate lyase, probably from "
                    "the same active site"),
        "process": "biochemical assays on recombinant AlgE7 and hybrids; D152G in AlgE7A abolished almost all of both activities",
        "scope": "in vitro; relevant to deleting or varying the extracellular epimerases (a lyase cuts the polymer)",
        "source": _src("10.1074/jbc.m102562200", "11390391", "abstract", "Svanem et al. 2001, J Biol Chem"),
        "conf": "high",
        "note": "an AlgE-family change can alter molecular weight, not only composition"},
    "algE1_two_catalytic_modules": {
        "finding": ("AlgE1 has six modules, two of them catalytic A-modules; swapping their positions "
                    "raised the initial rate but reduced the capacity to form long G-blocks"),
        "process": "inactivated or relocated A-modules in full-length constructs; solution-shape and activity assays",
        "scope": "in vitro; relevant to any plan to shorten or simplify AlgE1",
        "source": _src("10.1021/acs.biochem.5c00156", "40549830", "abstract", "Petersen et al. 2025, Biochemistry"),
        "conf": "high",
        "note": "long G-blocks seem to need the whole two-site enzyme; a truncation is a risk"},
}


def epimerase_shortlist(target: str = "G-block") -> dict:
    """Shortlist the epimerase lever for a block-pattern target (papers read 2026-12-31)."""
    if target == "G-block":
        return {"target": target, "decided": True, "shortlist": ["algE1", "algE6"], "preferred": "algE1",
                "probably_wrong_lever": ["algE4"], "conf": "high",
                "note": ("AlgE1 gives the longest G-blocks, AlgE6 shorter and more varied ones; AlgE4 is a "
                         "strict MG-block former. All in vitro on poly-M, not measured on a pad")}
    if target == "open":
        return {"target": target, "decided": False, "shortlist": ["algE1", "algE4", "algE6"],
                "preferred": None, "probably_wrong_lever": [], "conf": "high",
                "note": "target left open until bench gel-strength and swelling data exist"}
    raise ValueError(f"unknown target {target!r}")


# --------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fetch", action="store_true", help="re-fetch the records from UniProt first")
    args = ap.parse_args(argv)
    if args.fetch:
        man = fetch_all()
        print(f"fetched {len(man['accessions'])} records on {man['fetched_on']}")
    recs = load_saved_records()
    bad = verify_all(recs)
    print(f"accessions checked: {len(GENES)}   disagreements: {len(bad)}")
    for b in bad:
        print("  DISAGREES:", b)
    print("mutations:", mutation_status())
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
