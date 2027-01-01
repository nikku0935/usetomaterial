"""Stage 4 main arm: release ARCHITECTURE. Calibrate before ranking.

WHAT THE CODE CAN SCORE: how fast (t90) and in what shape (exponent) a DIFFUSIBLE NUTRIENT leaves an
idealised slab (design/slow_release.py). WHAT MATTERS: a succulent left alone 28 days inside the water
window, at a safe EC, from a non-toxic degradable material at acceptable cost. Those are different, so
the objective is a PLACEHOLDER (targets/release_architecture.yaml) and no order package may be produced.

THE GATE. There is no independent measured release curve for this system (the diffusivity is an input
from beads in stirred water, not a validation of the disc), so the arm is UNSCOREABLE. The output is a
DESIGN SPACE: the parameter values that would meet the speed and shape targets under the simulation,
across the uncertain diffusivity, plus a bench test that would supply the missing calibration point.
It is NOT a ranking. Every number here is conf: low.
"""
from __future__ import annotations

from functools import lru_cache

from . import calibration as C
from . import protein_arm as PA
from . import slow_release as S
from . import transport as T

TARGET_DAYS = 28.0
SPEED_BAND = (0.8, 1.2)          # fraction of the target life; chosen for the screen, not derived
SHAPE_MIN = 0.85
D_MULTIPLIERS = (0.25, 0.5, 1.0, 2.0, 4.0)
DEPLETION_GRID = tuple(range(10, 55, 5))
N_INDEPENDENT_MEASURED_CURVES = 0
_SCORED = ["release_t90_days", "release_shape_exponent"]
_NOT_SCORED = ["water_delivery_window", "nutrient_dose", "toxicity_indoor", "end_of_life", "cost"]

OBJECTIVE = {
    "real": ("a succulent left alone for 28 days inside the water-delivery window, with nutrient delivered at a "
             "safe EC, from a material that is non-toxic indoors and degrades at end of life, at an acceptable cost"),
    "scored": list(_SCORED), "not_scored": list(_NOT_SCORED), "objective_is_placeholder": True,
}

_D = S._K_LG


def _L0() -> float:
    return T._disc_thickness_cm()


@lru_cache(maxsize=1)
def architectures() -> list[dict]:
    base_r = S.simulate(D=_D, thickness_cm=_L0(), n_cells=24, t_end_days=40)
    rows = [{"name": "plain disc (baseline)", "kind": "baseline",
             "t90_days": T.release_time_days(_D, _L0(), 1, 0.9), "shape_exponent": S.shape_exponent(base_r)}]
    for l in S.levers():
        rows.append({"name": l["lever"], "kind": "lever", "t90_days": l["t90_days_check"],
                     "shape_exponent": l["shape_exponent"], "required": l["required"]})
    chk = S.stack_speed_check()
    pad = S.simulate(D=_D, thickness_cm=chk["pad_thickness_cm"], n_cells=16, t_end_days=10)
    rows.append({"name": "stack of sealed pads", "kind": "stack", "t90_days": chk["t90_days_per_pad"],
                 "shape_exponent": S.shape_exponent(pad), "slowdown_needed": chk["slowdown_needed"]})
    for r in rows:
        r.update(scored=list(_SCORED), not_scored=list(_NOT_SCORED), conf="low")
    return rows


@lru_cache(maxsize=1)
def design_space() -> dict:
    L0 = _L0()
    lo, hi = SPEED_BAND[0] * TARGET_DAYS, SPEED_BAND[1] * TARGET_DAYS
    by, passed, total = {}, 0, 0
    for m in D_MULTIPLIERS:
        cells, ok = [], []
        for dep in DEPLETION_GRID:
            r = S.simulate_dispersed(_D * m, L0, float(dep), n_cells=12, t_end_days=200)
            t90, n = S.t90_days(r), S.shape_exponent(r)
            p = t90 is not None and lo <= t90 <= hi and n > SHAPE_MIN
            cells.append({"depletion_days": dep, "t90_days": t90, "shape_exponent": n, "passes": p})
            total += 1
            if p:
                passed += 1
                ok.append(dep)
        by[m] = {"plain_t90_days": T.release_time_days(_D * m, L0, 1, 0.9),
                 "depot_depletion_days_passing": ok, "cells": cells}
    return {"by_D_multiplier": by, "pass_rate": passed / total, "band_days": (lo, hi),
            "shape_min": SHAPE_MIN, "conf": "low",
            "note": "pass = t90 inside the speed band AND shape exponent above the minimum; grid over D x depletion time"}


def screen_pass_rate() -> float:
    return design_space()["pass_rate"]


def _sized_depletion() -> float:
    return next(l for l in S.levers() if l["lever"] == "small coated depots dispersed in the gel"
                )["parameters"]["depletion_days"]


@lru_cache(maxsize=1)
def robustness() -> dict:
    plain = [T.release_time_days(_D * m, _L0(), 1, 0.9) for m in D_MULTIPLIERS]
    dep = _sized_depletion()
    depot = []
    for m in D_MULTIPLIERS:
        r = S.simulate_dispersed(_D * m, _L0(), dep, n_cells=12, t_end_days=200)
        depot.append(S.t90_days(r))
    return {"plain_span_ratio": max(plain) / min(plain), "depot_span_ratio": max(depot) / min(depot),
            "plain_t90_range_days": (min(plain), max(plain)), "depot_t90_range_days": (min(depot), max(depot)),
            "depletion_days": dep, "D_multipliers": D_MULTIPLIERS, "conf": "low",
            "note": ("plain-disc release time scales as 1/D, so a 16x uncertainty in D is a 16x uncertainty in "
                     "release time; depot release time is set by the coating, with the gel adding only a lag")}


def gate() -> dict:
    g = C.calibration_gate(N_INDEPENDENT_MEASURED_CURVES, screen_pass_rate())
    if N_INDEPENDENT_MEASURED_CURVES == 0:
        g["reasons"].append("no independent measured release curve for this system: the diffusivity is an input, "
                            "not a validation of the disc")
    return g


def bench_spec() -> dict:
    ds, rb = design_space(), robustness()
    return {
        "arms": [
            {"arm": "plain disc", "what": "fertiliser dissolved in the gel, same alginate and calcium dose"},
            {"arm": "depot disc", "what": "the same fertiliser dose in commercial coated slow-release granules "
                                           "mixed into the alginate before it sets"},
            {"arm": "granule control", "what": "the granules alone on the same substrate"},
        ],
        "measure": "nutrient or conductivity reaching the substrate water, daily, about five weeks, replicated",
        "predictions": {
            "plain_t90_days_over_D_range": rb["plain_t90_range_days"],
            "depot_t90_days_over_D_range": rb["depot_t90_range_days"],
            "note": "from the idealised simulation at the bead diffusivity times 0.25 to 4; not a prediction of a pad",
        },
        "mechanism_supported_if": ("the depot disc's t90 is longer than the plain disc's AND its shape exponent is "
                                   "higher, with replicates; this is the first independent calibration point"),
        "conf": "low",
    }


def render_markdown() -> str:
    g, ds, rb, b = gate(), design_space(), robustness(), bench_spec()
    pg, pds = PA.gate(), PA.design_space()
    L = ["# Stage 4: release architecture (calibrate before ranking; every number conf: low)", "",
         "## Objective fidelity", "",
         f"The code scores {', '.join(_SCORED)}. It does not score {', '.join(_NOT_SCORED)}. So the objective is a "
         "placeholder and **no order package is produced**.", "",
         "## Calibration gate", "",
         f"Status: **{g['status']}**. Emits: **{g['emit']}**, not a ranking.", ""]
    L += [f"- {r}" for r in g["reasons"]]
    L += ["", f"The screen itself discriminates: it passes {g['pass_rate']:.0%} of the design-space cells (the gate "
          "rejects a filter above 90%).", "",
          "## Candidate architectures (simulated; not ranked)", "",
          "| architecture | t90 (days) | shape exponent |", "|---|---|---|"]
    for a in architectures():
        t = "n/a" if a["t90_days"] is None else f"{a['t90_days']:.1f}"
        L.append(f"| {a['name']} | {t} | {a['shape_exponent']:.2f} |")
    L += ["", "Every lever was sized to reach 28 days, so the release times match by construction. What separates "
          "them is the shape exponent and the side effects, not the time."]
    L += ["", "## Design space: small coated depots dispersed in the gel", "",
          f"Passing = t90 between {ds['band_days'][0]:.1f} and {ds['band_days'][1]:.1f} days and exponent above "
          f"{ds['shape_min']}.", "", "| D multiplier | plain disc t90 (days) | depletion times that pass (days) |",
          "|---|---|---|"]
    for m, row in ds["by_D_multiplier"].items():
        ok = row["depot_depletion_days_passing"]
        L.append(f"| {m} | {row['plain_t90_days']:.1f} | {', '.join(map(str, ok)) if ok else 'none on the grid'} |")
    L += ["", f"Robustness to the unknown diffusivity: the plain disc's t90 moves {rb['plain_span_ratio']:.0f}x across "
          f"the D range, the depot disc's {rb['depot_span_ratio']:.2f}x "
          f"({rb['depot_t90_range_days'][0]:.1f} to {rb['depot_t90_range_days'][1]:.1f} days).", "",
          "## Bench test that would calibrate it", "", f"Three arms: {', '.join(a['arm'] for a in b['arms'])}. "
          f"{b['measure'].capitalize()}. Supported if: {b['mechanism_supported_if']}.", "",
          "## Side arm: AlgE1 block pattern", "",
          f"Status: **{pg['status']}** ({'; '.join(pg['reasons'])}). Emits a design space, not a ranking: "
          f"{pds['recommendation']}.", "",
          "Protected residues (AlgE6 numbering, verified in AlgE1): "
          + ", ".join(f"{r['wild_type']}{r['position']}" for r in pds["protect"]) + ".", "",
          "Deferred, not skipped:", ""]
    L += [f"- {k}: {v}" for k, v in PA.deferred().items()]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    print(render_markdown())
