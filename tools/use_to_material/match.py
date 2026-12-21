"""Check a material against each spec requirement.

Statuses
    PASS             a sourced value meets the target
    FAIL             a sourced value misses the target
    UNKNOWN          no usable value. evidence says whether the material is at
                     least documented as forming a gel (unknown_feasible) or not
                     (unknown). It is NEVER counted as a pass, silently or not.
    CANNOT_EVALUATE  the spec's target is null. A missing number must stay
                     visible; it is never a pass, even if a value exists.
"""
from __future__ import annotations

_REQUIRED_PROP_KEYS = ("value", "source", "conf", "note")


def _meets(direction: str, target, value) -> bool:
    if direction == "min":
        return value >= target
    if direction == "max":
        return value <= target
    # direction == "in"
    if isinstance(target, (list, tuple)):
        lo, hi = target
        return lo <= value <= hi
    return value == target


def evaluate(material: dict, requirement: dict) -> dict:
    rid = requirement["id"]
    if requirement["target"] is None:
        return {"id": rid, "status": "CANNOT_EVALUATE", "evidence": "n/a",
                "why": "spec target is null (no value supplied); none is invented"}

    prop = material["properties"].get(rid)
    documented = material.get("forms_gel_documented", False)
    unknown_evidence = "unknown_feasible" if documented else "unknown"
    if prop is None:
        return {"id": rid, "status": "UNKNOWN", "evidence": unknown_evidence,
                "why": "no value on file for this material"}

    missing = [k for k in _REQUIRED_PROP_KEYS if k not in prop or prop[k] in (None, "")]
    if missing:
        return {"id": rid, "status": "UNKNOWN", "evidence": unknown_evidence,
                "why": f"value is not usable: missing {missing} (needs a source, conf and note)"}

    ok = _meets(requirement["direction"], requirement["target"], prop["value"])
    return {"id": rid, "status": "PASS" if ok else "FAIL", "evidence": "measured",
            "why": f"value {prop['value']!r} vs target {requirement['target']!r} "
                   f"({requirement['direction']}), conf {prop['conf']}"}


def screen(material: dict, spec: dict) -> dict:
    """Screen a material against the HARD requirements."""
    hard = [r for r in spec["requirements"] if r["hard"]]
    results = [evaluate(material, r) for r in hard]
    counts = {"PASS": 0, "FAIL": 0, "UNKNOWN": 0, "CANNOT_EVALUATE": 0}
    for r in results:
        counts[r["status"]] += 1
    if counts["FAIL"]:
        verdict = "RULED OUT"
    else:
        verdict = "candidate"
    grades = {r["evidence"] for r in results if r["status"] == "UNKNOWN"}
    if counts["PASS"] and not counts["UNKNOWN"]:
        evidence = "measured"
    elif "unknown_feasible" in grades:
        evidence = "unknown_feasible"
    else:
        evidence = "unknown"
    return {"material": material["name"], "verdict": verdict, "counts": counts,
            "evidence": evidence, "results": results, "n_hard": len(hard)}
