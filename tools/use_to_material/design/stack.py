"""Stacked sequential pads: a proposed answer to the release-shape problem.

User proposal (2026-12-29): instead of one large disc, stack N thin pads and consume them
one after another. Their numbers: 5 pads, each lasting 4 days at 10 mL/day (40 mL per pad),
20 days in total. This module scores that design, and a variant fitted to the window,
against the Stage 0 window. Every input is a Stage 0 placeholder (conf: low).

WHAT THE ARITHMETIC SAYS
    1. Fit. 5 x 40 mL = 200 mL loaded; at the assumed 70 % usable efficiency that delivers
       7 mL/day on average, 3.5x the assumed 2 mL/day demand and 2.3x the 3 mL/day rot-safe
       ceiling. The design only sits inside the window if plant demand is between
       7 / 1.5 = 4.67 and 7.0 mL/day. The 2 mL/day demand is an UNSOURCED placeholder (the
       sourcing pass found no value), so the right response is to measure demand, not to
       assume either number.
    2. Centring, not stacking, is what raises the Fickian in-window fraction. For a layer
       whose delivered average is a mL/day, the Fickian fraction in [r_lo, r_hi] is
           (a / 2)^2 * (1 / r_lo^2 - 1 / r_hi^2)
       which depends only on a, never on how long one layer lasts. A single 20-day pad and
       five 4-day pads with the same average spend the same fraction in the window.
    3. What stacking DOES change is how long any one excursion lasts. A single front-loaded
       pad decays for its whole life; a stack restarts every layer, so the longest
       continuous stretch above the ceiling or below the demand is bounded by one layer.
       The sawtooth also resembles repeated small waterings, closer to the soak-and-dry
       routine than a steady drip. That is a HYPOTHESIS (conf: low), not a measured benefit.

THE KEY RISK: SEQUENCING
    The design only works if layers release one at a time. Without a separator between pads,
    water migrates from the wet upper layers into the drier lower one and the sequence is
    lost. Each separator is itself a material that must pass non_toxic_indoor and
    end_of_life. This is the 'rate-limiting skin or barrier' route in design/gap.py.
"""
from __future__ import annotations

import math

from . import release
from . import requirements_model as rm

CONSTANTS: dict[str, dict] = {
    "fickian_exponent": {
        "value": 0.5, "conf": "low",
        "note": "idealised layer release n = 0.5; thin-film support is conf med (sourcing pass) but the "
                "square-root law is an early-time idealisation, so it is used here as a bound, not a prediction",
    },
    "zero_order_exponent": {
        "value": 1.0, "conf": "low",
        "note": "best case: a layer that releases at a constant rate; nothing found says a real layer does",
    },
}

RISKS = [
    "layers must release ONE AT A TIME: without a separator between pads, water will migrate from the "
    "wet upper layers into the drier lower one and the sequencing is lost",
    "each separator is itself a material that must pass non_toxic_indoor and end_of_life",
    "the sawtooth resembling repeated small waterings (closer to soak-and-dry) is a hypothesis "
    "(conf: low), not a measured benefit",
]


def _layer_model(delivered_ml: float, pad_days: float, layer: str):
    exps = {"fickian": CONSTANTS["fickian_exponent"]["value"],
            "zero_order": CONSTANTS["zero_order_exponent"]["value"]}
    if layer not in exps:
        raise ValueError(f"layer must be one of {sorted(exps)}, got {layer!r}")
    return release.power_law(total_ml=delivered_ml, duration_days=pad_days, n=exps[layer])


def evaluate(n_pads: float, pad_days: float, per_pad_ml: float,
             quantity_is: str = "loaded", layer: str = "fickian") -> dict:
    """Score a stack of identical sequential pads against the Stage 0 window.

    per_pad_ml is the water in ONE pad. quantity_is says whether that is water LOADED into the
    pad ('loaded') or water the plant actually RECEIVES ('delivered')."""
    if n_pads < 1 or pad_days <= 0 or per_pad_ml <= 0:
        raise ValueError("n_pads must be >= 1 and pad_days and per_pad_ml must be > 0")
    if quantity_is not in {"loaded", "delivered"}:
        raise ValueError(f"quantity_is must be 'loaded' or 'delivered', got {quantity_is!r}")

    eff = rm.CONSTANTS["usable_efficiency"]["value"]
    w = rm.release_window()
    lower, upper = w["lower"], w["upper"]
    factor = rm.CONSTANTS["rot_safe_ceiling_factor"]["value"]

    loaded_pad = per_pad_ml if quantity_is == "loaded" else per_pad_ml / eff
    delivered_pad = loaded_pad * eff
    avg = delivered_pad / pad_days

    model = _layer_model(delivered_pad, pad_days, layer)
    tw = release.time_in_window(model, lower, upper)
    if model.n < 1.0:
        above = min(release.time_at_rate(model, upper), pad_days)
        below = pad_days - min(release.time_at_rate(model, lower), pad_days)
    else:
        above = pad_days if avg > upper else 0.0
        below = pad_days if avg < lower else 0.0

    return {
        "n_pads": n_pads, "pad_days": pad_days, "total_days": n_pads * pad_days,
        "layer": layer, "quantity_is": quantity_is,
        "per_pad_loaded_ml": loaded_pad, "per_pad_delivered_ml": delivered_pad,
        "total_loaded_ml": n_pads * loaded_pad, "total_delivered_ml": n_pads * delivered_pad,
        "average_delivered_ml_per_day": avg,
        "average_over_ceiling_factor": avg / upper,
        "average_over_demand_factor": avg / lower,
        "window": (lower, upper),
        "time_in_window_fraction": tw["fraction"],
        "longest_above_ceiling_days": above,
        "longest_below_demand_days": below,
        "implied_demand_ml_per_day": (avg / factor, avg),
        "risks": list(RISKS),
        "conf": "low",
        "note": "every input is a Stage 0 placeholder; layers are identical; layer release is idealised",
    }


def fit_to_window(n_pads: int, pad_days: float) -> dict:
    """Size each pad for the MIDPOINT of the window (2.5 mL/day delivered with the Stage 0
    numbers), so the stack sits in the middle of the window rather than on an edge."""
    w = rm.release_window()
    eff = rm.CONSTANTS["usable_efficiency"]["value"]
    mid = (w["lower"] + w["upper"]) / 2
    delivered = mid * pad_days
    loaded = delivered / eff
    return {
        "n_pads": n_pads, "pad_days": pad_days, "total_days": n_pads * pad_days,
        "midpoint_rate_ml_per_day": mid,
        "per_pad_delivered_ml": delivered, "per_pad_loaded_ml": loaded,
        "total_loaded_ml": n_pads * loaded,
        "conf": "low", "note": "midpoint of the Stage 0 window; every input is a placeholder",
    }


def _row(label: str, d: dict) -> str:
    return (f"| {label} | {d['layer']} | {d['total_loaded_ml']:.1f} | {d['average_delivered_ml_per_day']:.2f} | "
            f"{d['average_over_ceiling_factor']:.2f}x | {d['time_in_window_fraction'] * 100:.1f}% | "
            f"{d['longest_above_ceiling_days']:.2f} | {d['longest_below_demand_days']:.2f} |")


def render_markdown() -> str:
    lo, hi = rm.release_window()["lower"], rm.release_window()["upper"]
    out = [
        "# Stacked sequential pads: scored against the Stage 0 window",
        "",
        f"Window: {lo:.1f} to {hi:.1f} mL/day delivered. Every input is a Stage 0 placeholder (conf: low). "
        "Layers are consumed one after another, bottom first.",
        "",
        "| design | layer release | loaded mL | avg delivered mL/day | vs ceiling | in window | longest above ceiling (d) | longest below demand (d) |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for layer in ("fickian", "zero_order"):
        out.append(_row("YOUR DESIGN: 5 pads x 4 days x 40 mL, read as loaded", evaluate(5, 4, 40, "loaded", layer)))
    for layer in ("fickian", "zero_order"):
        out.append(_row("YOUR DESIGN: 40 mL read as delivered", evaluate(5, 4, 40, "delivered", layer)))
    for n in (5, 7):
        f = fit_to_window(n, 4)
        for layer in ("fickian", "zero_order"):
            out.append(_row(f"fitted to the window: {n} pads x 4 days x {f['per_pad_loaded_ml']:.1f} mL",
                            evaluate(n, 4, f["per_pad_loaded_ml"], "loaded", layer)))
    per = fit_to_window(5, 4)["per_pad_loaded_ml"]
    out.append(_row("fitted, ONE 20-day pad (same average, for comparison)", evaluate(1, 20, 5 * per, "loaded", "fickian")))

    a = evaluate(5, 4, 40, "loaded")
    out += [
        "",
        "## What this says",
        "",
        f"- **Your numbers do not fit the current window.** 5 x 40 mL loaded delivers {a['average_delivered_ml_per_day']:.1f} mL/day "
        f"on average, {a['average_over_ceiling_factor']:.2f}x the {hi:.0f} mL/day ceiling. Implied plant demand "
        f"(the demand for which it would fit the window): {a['implied_demand_ml_per_day'][0]:.2f} to {a['implied_demand_ml_per_day'][1]:.1f} mL/day, against the "
        f"{rm.CONSTANTS['plant_demand_ml_per_day']['value']:.0f} mL/day placeholder. That demand has no source: measure it.",
        "- **Centring, not stacking, raises the Fickian in-window fraction.** Compare the fitted 5-pad row with the fitted "
        "single 20-day pad: the same fraction.",
        "- **Stacking does bound each excursion** to one layer, and gives a sawtooth that may resemble repeated small "
        "waterings. That is a hypothesis, not a measured benefit.",
        "",
        "## Risks",
        "",
    ]
    out += [f"- {r}" for r in RISKS]
    out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    ap = argparse.ArgumentParser(description="Write the stacked-pad scoring report.")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown())
    print(render_markdown())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
