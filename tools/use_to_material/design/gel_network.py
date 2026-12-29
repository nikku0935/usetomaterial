"""The gel-network window: ILLUSTRATIVE SCAFFOLD, NOT A FINDING.

User decision 2026-12-29: build a dimensionless 0-1 crosslink scale with an
illustrative range for the 'weeps' threshold, every number conf: low and clearly
marked as a placeholder. There is no crosslink-density data in this repository
or in the sourcing pass, so nothing here may be read as a result about real
alginate.

THE LOGIC BEING SCAFFOLDED
    The workable network sits in a window between two failures:
      too few crosslinks  -> the gel cannot hold its water, it weeps, the pad
                             dumps water and breaches the rot-safe ceiling
                             (x below the WEEP threshold)
      too many crosslinks -> water is held too tightly to reach the plant's
                             demand, the plant starves
                             (x above the STARVE threshold)
    The window is the OVERLAP of two one-sided conditions. Where 'weeps'
    begins is a judgement, so the threshold is swept across every value in the
    permitted range and the output is a RANGE of workable crosslink fractions,
    never one number. A single position would mean the judgement was fixed
    and hidden.

A FLORY-REHNER SWELLING MODEL WAS DELIBERATELY NOT BUILT
    It needs an interaction parameter and a crosslink density for the exact
    polymer in the exact medium. Fitting them here would produce a curve with
    the look of a first-principles result and the content of a guess. Knowing
    which model not to build is a skill. Replace this scaffold with measured
    thresholds, not with a fitted parameter.
"""
from __future__ import annotations

_NOTE = ("illustrative placeholder on a dimensionless 0-1 crosslink scale; no data supplied; "
         "NOT a finding; REPLACE with measured thresholds")

CONSTANTS: dict[str, dict] = {
    "weep_threshold_low": {"value": 0.2, "conf": "low", "note": _NOTE + " (low end of the swept 'weeps' range)"},
    "weep_threshold_high": {"value": 0.5, "conf": "low", "note": _NOTE + " (high end of the swept 'weeps' range)"},
    "starve_threshold": {"value": 0.8, "conf": "low", "note": _NOTE + " (above this the plant starves)"},
}


def network_window(weep_threshold: float, starve_threshold: float | None = None) -> dict:
    """The window between the two failures. `exists` is False if they overlap."""
    upper = CONSTANTS["starve_threshold"]["value"] if starve_threshold is None else starve_threshold
    lower = weep_threshold
    exists = lower < upper
    return {"lower": lower, "upper": upper,
            "width": (upper - lower) if exists else 0.0, "exists": exists}


def weep_sensitivity(steps: int = 7) -> dict:
    """Sweep the 'weeps' threshold across its whole range and report the RANGE.

    robust     workable under EVERY swept judgement (the intersection)
    permissive workable under AT LEAST ONE swept judgement (the union)
    """
    lo = CONSTANTS["weep_threshold_low"]["value"]
    hi = CONSTANTS["weep_threshold_high"]["value"]
    thresholds = [lo + (hi - lo) * i / (steps - 1) for i in range(steps)]
    windows = [network_window(x) for x in thresholds]
    widths = [w["width"] for w in windows]
    upper = CONSTANTS["starve_threshold"]["value"]
    return {
        "thresholds": thresholds,
        "windows": windows,
        "widths": {"min": min(widths), "max": max(widths)},
        "robust": {"lower": max(w["lower"] for w in windows), "upper": upper},
        "permissive": {"lower": min(w["lower"] for w in windows), "upper": upper},
        "placeholder": True,
        "is_finding": False,
        "conf": "low",
        "note": _NOTE,
    }
