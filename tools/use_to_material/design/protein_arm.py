"""Stage 4 side arm: AlgE1 block pattern. Almost nothing here can be scored, and it says so.

What exists: verified residue identities (design/pathway.py), two published HOMOLOG mutations, and the
catalytic residues. What does not: any code that scores a variant for block pattern, a structure search,
and a metal zone. The gate therefore returns UNSCOREABLE and the output is a DESIGN SPACE: what to
protect, and the one position the literature points at. No ranking, no order package.
"""
from __future__ import annotations

from . import calibration as C
from . import pathway as P

_ACC = P.GENES["algE1"]["accession"]
_NUMBERING = ("AlgE6 A-module numbering; AlgE1's first A-module shares it at these positions "
              "(checked against the saved Q44494 sequence)")


def protected_residues(records: dict | None = None) -> list[dict]:
    """The catalytic residues, verified in AlgE1 or aborted."""
    records = records or P.load_saved_records()
    out = []
    for r in P.LITERATURE_RESIDUES:
        if r["gene"] != "algE6" or r["role"] != "catalytic site":
            continue
        P.check_residue(records[_ACC], r["position"], r["wild_type"])       # aborts on mismatch
        out.append({"position": r["position"], "wild_type": r["wild_type"], "role": r["role"],
                    "numbering": _NUMBERING, "checked_against": _ACC, "conf": "high",
                    "note": "protect from substitution and from being recruited as a designed bonding partner"})
    return out


def position_of_interest(records: dict | None = None) -> dict:
    records = records or P.load_saved_records()
    e1 = P.residue_at(records[_ACC], 307)
    e4 = P.residue_at(records[P.GENES["algE4"]["accession"]], 307)
    return {"position": 307, "algE1_residue": e1, "algE4_residue": e4,
            "note": ("AlgE1 already carries tyrosine at 307, the residue the paper links to G-block formation, "
                     "so the AlgE4 F307Y gain does not apply to it"),
            "conf": "high"}


def calibration_points() -> list[dict]:
    names = {"algE6": "AlgE6", "algE4": "AlgE4"}
    return [{"protein": names[m["gene"]], "mutation": f"{m['wild_type']}{m['position']}{m['mutant']}",
             "effect": m["reported_effect"], "is_target_protein": False, "process": m["process"]}
            for m in P.CANDIDATE_MUTATIONS]


def gate() -> dict:
    return C.calibration_gate(n_points=len(calibration_points()), pass_rate=None)


def design_space() -> dict:
    return {"ranking": None, "protect": protected_residues(), "position_of_interest": position_of_interest(),
            "recommendation": ("no single substitution is recommended: the only calibrated position (307) is "
                               "already tyrosine in AlgE1, and nothing else can be scored"),
            "note": "a design space, not a ranking; UNSCOREABLE is a valid result"}


def deferred() -> dict:
    return {
        "structure search": "RCSB was not searched for AlgE1 entries",
        "mutant-in-coordinate-file check": "needs a structure; a trap-mutant entry would mislead residue reads",
        "missing-structure fraction": "AlgE1 has six modules; how much is in no structure is unknown",
        "metal zone from coordinates": "the family is calcium dependent; compute the zone from coordinates, not a table",
        "language model": "Evo 2 or similar only behind this gate, and only with a stated way to be wrong",
    }
