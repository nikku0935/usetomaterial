"""Stage 3: the alginate route in Azotobacter vinelandii, checked against UniProt.

An accession is a claim, not a fact. Every gene below is verified against its own saved
UniProt record (data/uniprot/<acc>.json, fetched from the REST API) for organism, length,
protein name and reviewed status. Records are saved so the check is reproducible offline.

CLAUDE.md grades (high = checked against a primary source or an API this session):
    GENES[...]["conf"] is `high` only because the record was FETCHED on `fetched_on`.
    BLOCK_PATTERN_CLAIMS are `med`: search-result summaries, no original paper read.
    Which AlgE member makes which block pattern is NOT stated as fact anywhere in this file.

MUTATIONS: none is in use. The checker exists so that any mutation added later must pass it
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
# Block patterns: NOT fact
# --------------------------------------------------------------------------
_CLAIM_NOTE = ("from search-result summaries during the 2026-12-21 sourcing pass; none read "
               "individually; sources disagree on G-block length. Read the original papers "
               "before upgrading")


def _claim(pattern: str) -> dict:
    return {"pattern": pattern, "conf": "med", "verified_via": "search_summary",
            "papers_read": False, "paper": None, "note": _CLAIM_NOTE}


BLOCK_PATTERN_CLAIMS: dict[str, dict] = {
    "algE4": _claim("alternating MG blocks (reported)"),
    "algE1": _claim("G-blocks (reported)"),
    "algE6": _claim("G-blocks, and can convert MG blocks to G-blocks (reported)"),
}


def can_upgrade(claim: dict) -> bool:
    """A claim may be upgraded above `med` only when the original paper is named AND read."""
    return bool(claim.get("papers_read")) and bool(claim.get("paper"))


def epimerase_shortlist(target: str = "G-block") -> dict:
    """Shortlist the epimerase lever for a block-pattern target. conf: med, see the claims."""
    if target == "G-block":
        return {"target": target, "decided": True, "shortlist": ["algE1", "algE6"],
                "probably_wrong_lever": ["algE4"], "conf": "med",
                "note": ("AlgE4 is reported to make alternating MG blocks, so probably the wrong "
                         "lever for a G-block target. " + _CLAIM_NOTE)}
    if target == "open":
        return {"target": target, "decided": False, "shortlist": ["algE1", "algE4", "algE6"],
                "probably_wrong_lever": [], "conf": "med",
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
