"""The remaining gap, its root cause, and the routes that might close it.

Nothing is typed in: the gap factor is computed from release.time_in_window(),
so every input inherits conf: low from the Stage 0 placeholders. Each route
declares whether it is biological and whether it is proven. Stage 3 adds the
host-specific routes and the seaweed control. Whether biology is NEEDED stays UNDECIDED until the
bench test; it is pursued because novel engineering is the project goal (route_basis()).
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
    {"name": "rate-limiting skin or barrier", "kind": "architecture", "biological": False,
     "proven": "unproven", "control": False,
     "closes": "release shape: moves the pad toward zero-order",
     "note": "architecture, not chemistry; not yet tested for this pad"},
    {"name": "stacked sequential pads with separators", "kind": "architecture", "biological": False,
     "proven": "unproven", "control": False,
     "closes": "bounds each excursion to one layer; may resemble repeated small waterings",
     "note": ("user proposal 2026-12-29, scored in design/stack.py. Centring the average rate, not "
              "stacking, is what raises the Fickian in-window fraction. Needs a separator so layers release "
              "one at a time, and that separator must itself pass non_toxic_indoor and end_of_life")},
    {"name": "adjust the calcium dose", "kind": "process", "biological": False,
     "proven": "unproven", "control": False,
     "closes": "release shape and window margin, via the gel network",
     "note": ("process change; formerly 'tune crosslinker dose' (in alginate the crosslinker is "
              "calcium); depends on the gel-network window, which is only a scaffold so far")},
    {"name": "blend commercial alginates to a target composition", "kind": "material",
     "biological": False, "proven": "unproven", "control": False,
     "closes": "composition drift between batches",
     "note": "NOT biological; unproven for this use; supplier-stated composition must be verified"},
    {"name": "tune epimerase expression to set composition", "kind": "biological",
     "biological": True, "proven": "unproven", "control": False,
     "closes": "composition control, via the AlgE/AlgG lever (design/pathway.py)",
     "note": ("chosen by project goal (novel engineering), not shown necessary by evidence; "
              "G-block target shortlists AlgE1 and AlgE6, block patterns are conf: med")},
    {"name": "delete or vary the extracellular epimerases", "kind": "biological",
     "biological": True, "proven": "unproven", "control": False,
     "closes": "composition control, by removing or swapping members of the AlgE family",
     "note": ("biological; unproven. CAUTION: AlgE7 is both an epimerase and an alginate lyase (Svanem 2001, "
              "abstract read), so a change in the AlgE family can alter molecular weight, not only composition. "
              "Block patterns are in design/pathway.py (papers read 2026-12-31)")},
    {"name": "epimerise commercial alginate in vitro with a recombinant enzyme", "kind": "biological",
     "biological": True, "proven": "unproven", "control": False,
     "closes": "composition control, applying the AlgE1/AlgE6 lever to bought alginate with no production strain",
     "published_evidence": {
         "doi": "10.3390/md18110565",
         "summary": ("AlgE1 and AlgE4 raised guluronate from 32% up to 81% in seaweed and P. fluorescens "
                     "alginates in vitro (Tondervik 2020, abstract read)"),
         "scope": ("the product studied was low-molecular-weight oligomers for a drug candidate; NOT a gel pad, "
                   "so this is not evidence that it works for this pad")},
     "note": ("biological in that the enzyme is made by a microorganism, but no living strain goes into the "
              "pad. Unproven for this pad: gel strength, release and cost are untested")},
    {"name": "buy seaweed alginate as the control", "kind": "material", "biological": False,
     "proven": "proven", "control": True,
     "proven_scope": "proven as a material (commercial Ca-alginate gels exist); NOT proven for this pad",
     "closes": "nothing by itself: it is the benchmark an engineered result is measured against",
     "note": ("KEPT, NOT DELETED. The control is the cheapest way to learn what the pad can do before "
              "any fermenter, and the benchmark that gives an engineered result meaning. A route deleted "
              "for cost looks, six months later, like a route that does not work")},
]


def biology_still_justified() -> str:
    """UNDECIDED until the Stage 5 bench test. A non-biological route (a skin, a crosslinker
    dose, a blend) may close the gap without any strain work."""
    return "UNDECIDED"


def route_basis() -> dict:
    """Why biology is on the list at all. Not the same question as biology_still_justified()."""
    return {
        "biology_basis": "project goal: novel engineering",
        "shown_necessary_by_evidence": False,
        "control_kept_for": "measurement",
        "epimerase_lever_needs_living_strain": False,
        "note": ("user decision 2026-12-29: novel engineering is acceptable even if the product is not "
                 "novel. The evidence question stays UNDECIDED; the seaweed control stays so an "
                 "engineered result can be compared with it. Published work (Tondervik 2020) applies "
                 "AlgE1/AlgE4 to commercial alginate in vitro, so the epimerase lever does not require a "
                 "living production strain; a strain is a choice, not a necessity"),
    }
