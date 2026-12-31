"""Uncertainty sweep on the Stage 0 placeholders.

THE PAD IS SIZED ONCE, REALITY DRAWS THE REST. The pad is built from the Stage 0 placeholders
(demand 2.0 mL/day, efficiency 0.7, 28 days -> 80 mL). The sweep then draws a different "true"
demand, a different delivery efficiency, a different ceiling factor, a different release exponent
and a different release duration, and asks how many of the 28 target days the pad spends inside
the window [true demand, ceiling factor x true demand].

EVERY RANGE IS conf: low. They are exploration bounds I chose, not findings about any plant. The
sweep shows how fragile the Stage 2 result is to the placeholders; it does not make them known.

ONE RESULT IS NOT A GUESS (it is arithmetic). For a diffusion-controlled layer (n = 0.5) sized to
demand, rate(t) = (d/2) sqrt(T/t). That is inside [d, c d] for T/(4c^2) <= t <= T/4, i.e. for a
fraction (1/4)(1 - 1/c^2) of its life, which is always under 25%. With the placeholders c = 1.5
that is 13.9%, the Stage 2 number. It does not depend on demand, duration or efficiency.
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
from pathlib import Path

from . import release
from . import requirements_model as rm

_C = rm.CONSTANTS
DESIGN = {
    "demand": _C["plant_demand_ml_per_day"]["value"],
    "efficiency": _C["usable_efficiency"]["value"],
    "ceiling_factor": _C["rot_safe_ceiling_factor"]["value"],
    "n": 0.5,
    "duration_days": float(_C["duration_days"]["value"]),
}

RANGES_NOTE = ("these ranges are exploration bounds chosen for the sweep, not findings; every one is conf: low")


def _r(low, high, unit, why):
    return {"low": low, "high": high, "conf": "low", "unit": unit,
            "note": f"{why}; chosen for exploration, no source"}


RANGES: dict[str, dict] = {
    "demand": dict(_r(1.0, 4.0, "mL/day", "plant demand could be half to double the placeholder"),
                   design=DESIGN["demand"]),
    "efficiency": dict(_r(0.4, 0.9, "fraction", "usable fraction of the loaded water"),
                       design=DESIGN["efficiency"]),
    "ceiling_factor": dict(_r(1.25, 3.0, "x demand", "from a tight rot-safe limit to the ordinary-plant factor"),
                           design=DESIGN["ceiling_factor"]),
    "n": dict(_r(0.43, 0.60, "exponent", "release exponent around the Fickian 0.5; geometry-specific values "
                 "reported in the literature differ"), design=DESIGN["n"]),
    "duration_days": dict(_r(14.0, 56.0, "days", "time over which the payload is actually released; "
                             "the sourced diffusivities suggest it may be far shorter than 28"),
                          design=DESIGN["duration_days"]),
}


def matched_fickian_fraction(ceiling_factor: float) -> float:
    """Fraction of life in the window for an n = 0.5 layer whose average rate equals demand."""
    c = ceiling_factor
    return 0.25 * (1.0 - 1.0 / (c * c))


def structural_finding() -> dict:
    return {
        "statement": ("A diffusion-controlled layer (n = 0.5) sized to demand spends at most 25% of its life "
                      "inside the release window, whatever the ceiling factor c: the fraction is "
                      "(1/4)(1 - 1/c^2), 13.9% at c = 1.5. It does not depend on demand, duration or efficiency "
                      "when the pad is sized to demand."),
        "conf": "high",
        "basis": ("derivation: arithmetic on the Stage 2 power-law model, verified numerically against "
                  "release.time_in_window; not a measurement of any pad"),
    }


def evaluate(true_demand: float | None = None, true_eff: float | None = None,
             ceiling_factor: float | None = None, n: float = 0.5, duration_days: float | None = None,
             design_demand: float | None = None, design_eff: float | None = None,
             design_days: float | None = None, target_days: float | None = None) -> dict:
    """Days in window for a pad sized from the design values and judged by the true ones."""
    dd = DESIGN["demand"] if design_demand is None else design_demand
    de = DESIGN["efficiency"] if design_eff is None else design_eff
    dt = DESIGN["duration_days"] if design_days is None else design_days
    td = dd if true_demand is None else true_demand
    te = de if true_eff is None else true_eff
    c = DESIGN["ceiling_factor"] if ceiling_factor is None else ceiling_factor
    T = dt if duration_days is None else duration_days
    target = dt if target_days is None else target_days
    payload = dd * dt / de
    delivered = payload * te
    model = release.power_law(total_ml=delivered, duration_days=T, n=n)
    tw = release.time_in_window(model, lower=td, upper=c * td)
    days = min(tw["days"], target)
    return {"payload_ml": payload, "delivered_ml": delivered, "days_in_window": days,
            "window_fraction": days / target, "window": (td, c * td)}


def _sample(rng: random.Random) -> dict:
    return {k: rng.uniform(RANGES[k]["low"], RANGES[k]["high"]) for k in RANGES}


def _quantile(sorted_vals: list[float], q: float) -> float:
    return sorted_vals[min(len(sorted_vals) - 1, int(q * len(sorted_vals)))]


def sweep(n_samples: int = 20000, seed: int = 0) -> dict:
    rng = random.Random(seed)
    fick, spread, zero = [], [], []
    for _ in range(n_samples):
        s = _sample(rng)
        kw = dict(true_demand=s["demand"], true_eff=s["efficiency"], ceiling_factor=s["ceiling_factor"],
                  duration_days=s["duration_days"])
        fick.append(evaluate(n=0.5, **kw)["window_fraction"])
        spread.append(evaluate(n=s["n"], **kw)["window_fraction"])
        zero.append(evaluate(n=1.0, **kw)["window_fraction"])

    def stats(v):
        sv = sorted(v)
        return {"median": statistics.median(sv), "p10": _quantile(sv, 0.10), "p90": _quantile(sv, 0.90),
                "p_never_in_window": sum(1 for x in sv if x <= 0) / len(sv),
                "p_at_least_25pct": sum(1 for x in sv if x >= 0.25) / len(sv),
                "p_at_least_50pct": sum(1 for x in sv if x >= 0.50) / len(sv),
                "p_in_window": sum(1 for x in sv if x > 0) / len(sv)}

    return {"n_samples": n_samples, "seed": seed, "fickian": stats(fick), "fickian_n_spread": stats(spread),
            "zero_order": stats(zero), "conf": "low", "note": RANGES_NOTE}


def one_at_a_time() -> dict:
    """Move one input across its range, the rest at design, for the Fickian pad (n as stated)."""
    out = {}
    for k, r in RANGES.items():
        res = []
        for v in (r["low"], r["high"]):
            kw = {"demand": {"true_demand": v}, "efficiency": {"true_eff": v},
                  "ceiling_factor": {"ceiling_factor": v}, "n": {"n": v},
                  "duration_days": {"duration_days": v}}[k]
            kw.setdefault("n", 0.5)
            res.append(evaluate(**kw)["window_fraction"])
        out[k] = {"low_result": res[0], "high_result": res[1], "swing": abs(res[1] - res[0]),
                  "range": (r["low"], r["high"])}
    return out


def ranked_inputs() -> list[dict]:
    oat = one_at_a_time()
    return sorted(({"input": k, **v} for k, v in oat.items()), key=lambda r: r["swing"], reverse=True)


def render_markdown(n_samples: int = 20000, seed: int = 0) -> str:
    s = sweep(n_samples, seed)
    f, z, sp = s["fickian"], s["zero_order"], s["fickian_n_spread"]
    sf = structural_finding()
    L = ["# Stage 2 uncertainty sweep (every input range conf: low)", "",
         f"{RANGES_NOTE.capitalize()}. Samples: {n_samples}, seed {seed}.", "",
         "## Ranges explored", "", "| input | design | low | high | unit |", "|---|---|---|---|---|"]
    for k, r in RANGES.items():
        L.append(f"| {k} | {r['design']} | {r['low']} | {r['high']} | {r['unit']} |")
    L += ["", "## One result that is arithmetic, not a guess", "", sf["statement"], "",
          f"conf: {sf['conf']}; {sf['basis']}.", "",
          "## Fraction of the 28 target days inside the window", "",
          "| pad | median | p10 | p90 | never in window | at least 25% | at least 50% |", "|---|---|---|---|---|---|---|"]
    for name, v in (("Fickian n=0.5", f), ("power law, n varies", sp), ("zero-order", z)):
        L.append(f"| {name} | {v['median']:.3f} | {v['p10']:.3f} | {v['p90']:.3f} | "
                 f"{v['p_never_in_window']:.2f} | {v['p_at_least_25pct']:.2f} | {v['p_at_least_50pct']:.2f} |")
    L += ["", "A zero-order pad is in the window only if its constant rate happens to fall between the true "
          "demand and the true ceiling, so it is all-or-nothing: " f"{z['p_in_window']:.0%} of draws.", "",
          "## One input at a time (Fickian, others at design)", "",
          "| input | at low | at high | swing |", "|---|---|---|---|"]
    for r in ranked_inputs():
        L.append(f"| {r['input']} | {r['low_result']:.3f} | {r['high_result']:.3f} | {r['swing']:.3f} |")
    L += ["", "## What to measure first", "",
          "In order of swing above. The top inputs move the answer most; they are the ones to replace with a "
          "measured value before anything else (guide Stage 2, wet-lab section). The ranges themselves stay "
          "conf: low until then.", ""]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", help="write the markdown here")
    ap.add_argument("--samples", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    md = render_markdown(a.samples, a.seed)
    if a.out:
        Path(a.out).write_text(md)
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
