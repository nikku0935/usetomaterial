"""Stage 2 summary: invert the requirement down to the molecule, in one report.

    uv run python -m tools.use_to_material.stage2 --out results/stage2_summary.md
"""
from __future__ import annotations

from .design import flux, gap, gel_network, release, stack
from .design import requirements_model as rm


def render_markdown() -> str:
    bc = release.binding_constraint()
    cp = release.centred_payload()
    m = cp["margins_at_design"]
    gp = gap.release_shape_gap()
    gn = gel_network.weep_sensitivity()
    ce = flux.ceiling()
    curve = flux.yield_curve([0.25, 0.5, 1.0, 2.0])
    p1 = flux.phase1_diagnosis("irreversible")
    st = stack.evaluate(5, 4, 40, "loaded")

    out = [
        "# Stage 2 summary: invert the requirement",
        "",
        "Every number here inherits conf: low from the Stage 0 placeholders unless it says otherwise.",
        "",
        "## What binds",
        "",
        f"- **Binding constraint: {bc['binding']}.** A diffusion-controlled pad spends "
        f"{bc['time_in_window_fraction'] * 100:.1f}% of its life inside the 2-3 mL/day window "
        f"(gap factor {gp['factor']:.1f}x). Cause: {gp['root_cause']}.",
        f"- Capacity is not the problem: an {bc['capacity']['disc_diameter_cm']:.0f} cm disc holding 80 mL is "
        f"about {bc['capacity']['disc_thickness_cm']:.2f} cm thick (not judged; no thickness budget).",
        f"- Nutrient EC: **{bc['nutrient_ec']}** (the spec target is null; nothing is invented).",
        "",
        "## Design target (user decision, 2026-12-29)",
        "",
        f"**80 mL stays the design target.** The window-centred figure, {cp['centred_ml']:.0f} mL, is "
        "informational only. At 80 mL the design point sits on the lower edge of the window: "
        f"starve margin {m['starve_margin'] * 100:.0f}%, ceiling margin {m['ceiling_margin'] * 100:.0f}%, "
        f"and a 25% drop in usable efficiency delivers {m['rate_if_efficiency_drops_25pct']:.1f} mL/day "
        "and starves the plant.",
        "",
        "## Stacked sequential pads (user proposal)",
        "",
        f"5 pads x 4 days x 40 mL, read as loaded, delivers {st['average_delivered_ml_per_day']:.1f} mL/day on "
        f"average, {st['average_over_ceiling_factor']:.2f}x the rot-safe ceiling. Implied plant demand for it to fit "
        f"the window: {st['implied_demand_ml_per_day'][0]:.2f} to {st['implied_demand_ml_per_day'][1]:.1f} mL/day, "
        f"against the {rm.CONSTANTS['plant_demand_ml_per_day']['value']:.0f} mL/day placeholder. "
        "Centring, not stacking, raises the Fickian in-window fraction; stacking bounds each excursion to one "
        "layer. Full scoring: results/stack_design.md.",
        "",
        "## Gel-network window (ILLUSTRATIVE SCAFFOLD, not a finding)",
        "",
        f"On a dimensionless 0-1 crosslink scale, with an illustrative 'weeps' threshold swept from "
        f"{gn['thresholds'][0]:.2f} to {gn['thresholds'][-1]:.2f}: workable under every judgement "
        f"{gn['robust']['lower']:.2f}-{gn['robust']['upper']:.2f}; under at least one "
        f"{gn['permissive']['lower']:.2f}-{gn['permissive']['upper']:.2f}. There is no crosslink data behind "
        "these numbers. A Flory-Rehner model was deliberately not built.",
        "",
        "## Flux model: glucose to alginate",
        "",
        f"Yield at the assumed P/O ratio: {ce['yield']:.2f} C-mol/C-mol; below the carbon limit: "
        f"{ce['below_carbon_limit']}. {ce['scope']}. So this model shows no stoichiometric ceiling; what it cannot "
        "see is where a real cell spends its carbon. Yield against the assumed P/O ratio: "
        + ", ".join(f"{po:g} -> {y:.2f}" for po, y in curve) + ".",
        "",
        f"Phase-1 lesson, reproduced: forcing flux through the oxidative ED branch with an irreversible "
        f"transhydrogenase is infeasible, and phase-1 names {', '.join(p1['slack'])}. That is the cheapest "
        "patch, not the cause; making the transhydrogenase reversible needs no patch at all.",
        "",
        "Gene annotations behind the reactions are unreviewed UniProt entries (conf: med), checked via the API.",
        "",
        "## Routes that might close the release-shape gap",
        "",
        "| route | biological | proven |",
        "|---|---|---|",
    ]
    out += [f"| {r['name']} | {r['biological']} | {r['proven']} |" for r in gap.ROUTES]
    out += ["", f"Is biology still justified? **{gap.biology_still_justified()}**: the Stage 5 bench test decides.", ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    ap = argparse.ArgumentParser(description="Write the Stage 2 summary.")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown())
    print(render_markdown())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
