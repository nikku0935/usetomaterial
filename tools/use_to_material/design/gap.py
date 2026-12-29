"""The remaining gap, its root cause, and the routes that might close it.

Nothing is typed in: the gap factor is computed from release.time_in_window(),
so every input inherits conf: low from the Stage 0 placeholders. Each route
declares whether it is biological and whether it is proven. Stage 3 adds the
host-specific routes; Stage 5's bench test decides whether biology is needed.
"""
from __future__ import annotations

from . import release


def release_shape_gap() -> dict:
    """How far a diffusion-controlled pad is from spending its whole life in the window."""
    tw = release.time_in_window(release.fickian())
    frac = tw["fraction"]
    return {
        "name": "release shape",
        "time_in_window_fraction": frac,
        "factor": 1.0 / frac,
        "root_cause": ("diffusion-controlled release is front-loaded: it breaches the rot-safe ceiling "
                       "early and falls below the plant's demand later"),
        "conf": "low",
        "note": ("factor = 1 / (fraction of life in the 2-3 mL/day window for a Fickian pad); every input "
                 "is a Stage 0 placeholder, and the square-root law is an early-time idealisation"),
    }


ROUTES: list[dict] = [
    {"name": "rate-limiting skin or barrier", "biological": False, "proven": "unproven",
     "closes": "release shape: moves the pad toward zero-order",
     "note": "architecture, not chemistry; not yet tested for this pad"},
    {"name": "stacked sequential pads with separators", "biological": False, "proven": "unproven",
     "closes": "bounds each excursion to one layer; may resemble repeated small waterings",
     "note": ("user proposal 2026-12-29, scored in design/stack.py. Centring the average rate, not "
              "stacking, is what raises the Fickian in-window fraction. Needs a separator so layers release "
              "one at a time, and that separator must itself pass non_toxic_indoor and end_of_life")},
    {"name": "tune crosslinker dose", "biological": False, "proven": "unproven",
     "closes": "release shape and window margin, via the gel network",
     "note": "process change; depends on the gel-network window, which is only a scaffold so far"},
    {"name": "blend commercial alginates to a target composition", "biological": False, "proven": "unproven",
     "closes": "composition drift between batches",
     "note": "unproven for this use; supplier-stated composition must be verified"},
    {"name": "tune epimerase expression to set composition", "biological": True, "proven": "unproven",
     "closes": "composition control, if composition turns out to matter",
     "note": "only justified if the Stage 5 bench test shows composition changes the result"},
]


def biology_still_justified() -> str:
    """UNDECIDED until the Stage 5 bench test. A non-biological route (a skin, a crosslinker
    dose, a blend) may close the gap without any strain work."""
    return "UNDECIDED"
