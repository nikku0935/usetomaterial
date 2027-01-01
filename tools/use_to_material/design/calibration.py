"""Stage 4: calibrate BEFORE you rank.

A ranking that looks fine can still mislead: a model that separates good from bad on average can fail
exactly where the design is interesting. So before any ranking the arm must pass a HARD gate:
    - at least 3 calibration points (published results the filter should reproduce), and
    - a filter that does not pass more than 90% of everything (else it is not filtering).
Fail either and the arm is UNSCOREABLE: it emits a DESIGN SPACE, never a ranking, and no order package
can be produced. UNSCOREABLE is a valid, and here the expected, result. Thresholds are the guide's
("about three", "above 90%") and are conf: low.

Numbering is DERIVED from the sequence and a partial match aborts: a paper's residue numbers are a claim.
"""
from __future__ import annotations

from .pathway import MutationMismatch

GATE = {"min_points": 3, "max_pass_rate": 0.9, "conf": "low",
        "note": "thresholds taken from the guide ('about three points', 'above 90%'); not derived"}


class NoOrderPackage(Exception):
    """An order package was requested for an arm that must not produce one."""


def calibration_gate(n_points: int, pass_rate: float | None) -> dict:
    reasons = []
    if n_points < GATE["min_points"]:
        reasons.append(f"fewer than {GATE['min_points']} calibration points (have {n_points})")
    if pass_rate is None:
        reasons.append("pass rate not computed: calibrate before ranking")
    elif pass_rate > GATE["max_pass_rate"]:
        reasons.append(f"the filter passes {pass_rate:.0%}, above {GATE['max_pass_rate']:.0%}: it is not filtering")
    ok = not reasons
    return {"status": "SCOREABLE" if ok else "UNSCOREABLE", "emit": "ranking" if ok else "design_space",
            "reasons": reasons, "n_points": n_points, "pass_rate": pass_rate}


def order_package(target: dict, gate: dict) -> dict:
    """Only an honest, scoreable arm may order. Everything else raises."""
    if target.get("objective_is_placeholder"):
        raise NoOrderPackage(f"{target.get('name')}: the objective is a placeholder; the code scores a "
                             f"different property from the real objective ({target.get('real_objective')!r})")
    if gate["status"] != "SCOREABLE":
        raise NoOrderPackage(f"{target.get('name')}: arm is UNSCOREABLE ({'; '.join(gate['reasons'])})")
    return {"target": target["name"], "gate": gate}


def percentile_of(score: float, scores: list[float]) -> float:
    """Fraction of all scores at or below `score`. A published winner in the bottom decile means the
    model cannot see what you are trying to do."""
    return sum(1 for s in scores if s <= score) / len(scores)


def _seq(record: dict) -> str:
    return record["sequence"]["value"]


def check_offset(record: dict, anchors: list[tuple[int, str]], offset: int) -> None:
    """Every anchor (paper position, residue) must hold at position + offset, or abort."""
    seq = _seq(record)
    for pos, res in anchors:
        i = pos + offset
        if not 1 <= i <= len(seq) or seq[i - 1] != res:
            held = seq[i - 1] if 1 <= i <= len(seq) else "(outside the sequence)"
            raise MutationMismatch(f"offset {offset}: position {pos} -> {i} holds {held}, not {res}")


def derive_offset(record: dict, anchors: list[tuple[int, str]], search: range = range(-30, 31)) -> int:
    """The single offset at which ALL anchors match. Needs at least two independent anchors; none or
    several consistent offsets abort. A partial match is worse than none."""
    if len(anchors) < 2:
        raise MutationMismatch("need at least two independent anchors to derive a numbering offset")
    good = []
    for off in search:
        try:
            check_offset(record, anchors, off)
            good.append(off)
        except MutationMismatch:
            continue
    if not good:
        raise MutationMismatch("no offset makes all anchors match (a partial match is not accepted)")
    if len(good) > 1:
        raise MutationMismatch(f"anchors are consistent with several offsets {good}: ambiguous")
    return good[0]
