"""CLI: screen the candidate materials against a spec and write a report.

    uv run python -m tools.use_to_material.choose --spec succulent_gel_pad \\
        --out results/u2m_succulent_gel_pad.md --include-incumbent
"""
from __future__ import annotations

import argparse
from pathlib import Path

from . import match, materials
from .design import process, release, sourced_records
from .design import requirements_model as rm
from .spec import SpecError, load_spec


def _screen_table(spec: dict, include_incumbent: bool) -> tuple[str, list[dict]]:
    lib = materials.load_library(include_comparator=include_incumbent)
    rows = ["| material | process | cost to run /10 | passed | failed | unknown | cannot evaluate | verdict | evidence |",
            "|---|---|---:|---:|---:|---:|---:|---|---|"]
    screens = []
    for m in lib:
        s = match.screen(m, spec)
        screens.append(s)
        c = s["counts"]
        tag = " *(comparator)*" if m.get("comparator") else ""
        rows.append(
            f"| {m['name']}{tag} | {m['process']} | {process.opex_score(m['process']):.1f} | "
            f"{c['PASS']}/{s['n_hard']} | {c['FAIL']} | {c['UNKNOWN']} | {c['CANNOT_EVALUATE']} | "
            f"{s['verdict']} | {s['evidence']} |"
        )
    return "\n".join(rows), screens


def build_report(spec_name: str, include_incumbent: bool) -> str:
    spec = load_spec(spec_name)
    table, screens = _screen_table(spec, include_incumbent)

    gaps = [r for r in spec["requirements"] if r["target"] is None]
    fk = release.fickian()
    fk_win = release.time_in_window(fk)
    zo_win = release.time_in_window(release.zero_order())
    inc = release.sanity_check_incumbent()

    out = [
        f"# Stage 1 screen: {spec_name}",
        "",
        f"**Use:** {spec['use']}",
        "",
        "> Every property value on file is empty on purpose (CLAUDE.md: a missing number you can "
        "see is safe). Expect `unknown`, never a pass. All derived inputs are `conf: low`.",
        "",
        "## Screen",
        "",
        table,
        "",
        "## Requirements that cannot be evaluated",
        "",
    ]
    for r in gaps:
        out.append(f"- `{r['id']}` ({'hard' if r['hard'] else 'soft'}): CANNOT_EVALUATE. {r['note']}")
    out += [
        "",
        "## Release shape",
        "",
        f"Delivered water = {release.delivered_total_ml():.0f} mL over "
        f"{rm.CONSTANTS['duration_days']['value']} days; window "
        f"{fk_win['lower']:.1f}-{fk_win['upper']:.1f} mL/day.",
        "",
        f"- Fickian: day-1 release {release.first_day_release(fk):.2f} mL; "
        f"falls under the ceiling at day {release.time_at_rate(fk, fk_win['upper']):.2f} and under the "
        f"demand at day {release.time_at_rate(fk, fk_win['lower']):.2f}; "
        f"in window {fk_win['days']:.2f} days = {fk_win['fraction'] * 100:.1f}% of its life.",
        f"- Zero-order: in window {zo_win['days']:.1f} days = {zo_win['fraction'] * 100:.1f}% of its life.",
        "",
        "*conf: low. The square-root law is an early-time idealisation, not a prediction.*",
        "",
        "## Incumbent check",
        "",
        inc["statement"],
        "",
        f"Candidate back-edge to Stage {inc['candidate_back_edge']['stage']}: "
        f"{inc['candidate_back_edge']['requirement']} (value: not set).",
        "",
        "## Sourced evidence",
        "",
        "From the 21 December 2026 sourcing pass (full report: results/sourcing_pass_2026-12-21.md). "
        "No spec target was changed by it.",
        "",
        "| finding | conf | checked by |",
        "|---|---|---|",
    ]
    for e in sourced_records.EVIDENCE:
        out.append(f"| `{e['id']}` ({e['requirement']}) | {e['conf']} | {e['verified_via']} |")
    out += [
        "",
        "Not found: " + ", ".join(f"`{nf['item']}`" for nf in sourced_records.NOT_FOUND) + ".",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Screen candidate materials against a spec.")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--include-incumbent", action="store_true",
                    help="include the polyacrylate comparator")
    args = ap.parse_args(argv)
    try:
        report = build_report(args.spec, args.include_incumbent)
    except SpecError as e:
        raise SystemExit(f"refusing to screen: {e}")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report)
    print(report)
    print(f"\nwritten to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
