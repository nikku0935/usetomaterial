"""Slowing nutrient release: size each lever, and find the one that also fixes the shape.

THE PROBLEM (design/transport.py). At the diffusivity measured for K+ in Ca-alginate beads
(5.02e-6 cm2/s, Gels 2022), a 1.6 cm disc releasing from one face loses 90% of a diffusible
nutrient in about 5 days, against the 28 days the pad must last: about 5.7x too fast.

WHAT THIS MODULE IS. A one-dimensional finite-volume simulation of an IDEALISED slab: constant
diffusivity, a perfect sink (or a skin) at the release face, no soil, no swelling, no ions
competing, a diffusible nutrient and NOT water delivery. It is validated against the analytic
results (Crank series, first-order release through a tight skin, scaling laws) in the tests
before any lever is sized with it. It sizes levers; it does not predict a pad. conf: low.

THE LEVERS, each sized to reach t90 = 28 days:
    thicker disc                  release time scales with thickness squared
    bind the nutrient in the gel  retardation factor R: time scales with R
    denser gel (lower D)          same arithmetic as R; where the number would have to come from
    skin only                     first-order release: fixes speed, not shape
    sparingly soluble depot       Higuchi: time grows as A^2/(2A-1) with loading ratio A; shape stays sqrt(t)
    depot behind a skin (one slab) reservoir-membrane over the WHOLE disc: does NOT reach zero-order
    small coated depots dispersed in the gel   zero-order AND slow

WHY THE WHOLE-SLAB DEPOT FAILS (derived, then confirmed by the simulation). Lasting T = 28 days with
a depot of loading ratio rho behind a skin of permeability k needs k = 0.9 rho L / T. The Biot number
Bi = k L / D = 0.9 rho L^2 / (T D) therefore GROWS with rho (about 0.19 rho here). Zero-order needs the
skin to dominate, Bi <~ 0.3, which allows only rho <~ 1.6; a depot needs rho >> 1. The two cannot both
hold at disc scale. Coated fertiliser granules escape this because each granule is small (tiny Biot
number); so the working form is SMALL COATED DEPOTS DISPERSED THROUGH THE GEL, each releasing at a
constant rate for its own depletion time, with the gel adding a lag and tail of about its own diffusion
time (days). Whether a biodegradable coating and a safe depot salt can be made for a Ca-alginate pad
is unproven.

NOT SIZED: the nutrient DOSE. The spec has no nutrient demand (nutrient_solution_ec is null), so
the simulation works in dimensionless units (fraction of the load released, depot ratio =
loaded concentration / saturation concentration).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import release
from . import transport as T

DAY = 86400.0
TARGET_DAYS = 28.0
_K_LG = next(r["value"] for r in T.MEASUREMENTS if r["property"] == "diffusion_coefficient_in_gel"
             and r["nutrient"] == "K+" and r["alginate_source"] == "LG")

CONF = "low"

EVIDENCE: dict[str, dict] = {
    "struvite_hydrogel_2025": {
        "finding": ("a struvite depot in a PVA/chitosan/aminated-lignin hydrogel gave sustained phosphate release "
                    "over 6-7 days in acidic citric solution (pH 3.3), diffusion-controlled (Higuchi)"),
        "process": "release into pH 3.3 citric solution; kinetic modelling (Higuchi, Korsmeyer-Peppas)",
        "scope": ("NOT alginate; an acidic medium that favours struvite dissolving; phosphate only; days, not weeks; "
                  "abstract only, methods not read"),
        "source": {"doi": "10.1002/gch2.202500288", "pmcid": "PMC12519428", "read": "abstract",
                   "type": "primary", "citation": "Global Challenges 2025, aminated lignin / struvite hydrogels"},
        "conf": "high"},
    "coated_fertiliser_mechanism_2021": {
        "finding": ("coated controlled-release fertilisers release in three stages (lag, constant release, decay); the "
                    "review reports a larger radius or thicker coating prolongs the lag and slows release; "
                    "'tailing' and material cost are named problems"),
        "process": "review of coating materials and release models; full text read, formulas not used numerically "
                   "because the extracted equations were garbled",
        "scope": "a review of coated granules, not a gel pad; qualitative structure only",
        "source": {"doi": "10.3390/plants10020238", "pmcid": "PMC7912041", "read": "full_text",
                   "type": "review", "citation": "Plants 2021, 10(2):238"},
        "conf": "med"},
}


# --------------------------------------------------------------------------
# The simulation
# --------------------------------------------------------------------------
def simulate(D: float, thickness_cm: float, *, k_skin: float | None = None, retardation: float = 1.0,
             depot_ratio: float | None = None, n_cells: int = 40, t_end_days: float = 60.0,
             n_out: int = 800, stop_fraction: float = 0.985) -> dict:
    """Release from one face of a slab, no-flux at the back.

    D                diffusivity of the dissolved nutrient in the gel (cm2/s)
    k_skin           permeability of a skin on the release face (cm/s); None = perfect sink
    retardation      R >= 1: the gel binds the nutrient, c = m / R (not combined with a depot)
    depot_ratio      loaded concentration / saturation concentration (> 1): solid depot, dissolved
                     concentration capped at saturation
    Returns times_days, fraction (of the total load released), mass_error.
    """
    if D <= 0 or thickness_cm <= 0:
        raise ValueError("D and thickness must be positive")
    if retardation < 1.0:
        raise ValueError("retardation must be >= 1")
    if depot_ratio is not None and depot_ratio <= 1.0:
        raise ValueError("a depot must be loaded above its saturation concentration (ratio > 1)")
    if depot_ratio is not None and retardation != 1.0:
        raise ValueError("retardation and a depot are not combined in this model")
    N = n_cells
    dx = thickness_cm / N
    m0 = float(depot_ratio) if depot_ratio else 1.0
    m = np.full(N, m0)
    R = retardation
    dt = 0.4 * dx * dx * (R if not depot_ratio else 1.0) / D
    face_r = dx / (2.0 * D) + (1.0 / k_skin if k_skin else 0.0)
    steps = int(t_end_days * DAY / dt) + 1
    every = max(1, steps // n_out)
    G = np.zeros(N + 1)
    cum = 0.0
    ts, fs = [0.0], [0.0]
    total = m0 * thickness_cm
    for i in range(1, steps + 1):
        c = np.minimum(m, 1.0) if depot_ratio else m / R
        Jf = c[0] / face_r
        G[0] = -Jf
        G[1:N] = -D * (c[1:] - c[:-1]) / dx
        m += dt * (G[:-1] - G[1:]) / dx
        cum += Jf * dt
        if i % every == 0:
            f = 1.0 - m.sum() * dx / total
            ts.append(i * dt / DAY)
            fs.append(f)
            if f >= stop_fraction:
                break
    f_state = 1.0 - m.sum() * dx / total
    return {"times_days": np.array(ts), "fraction": np.array(fs),
            "mass_error": abs(cum / total - f_state), "params": dict(
                D=D, thickness_cm=thickness_cm, k_skin=k_skin, retardation=retardation, depot_ratio=depot_ratio)}


def simulate_dispersed(D: float, thickness_cm: float, depletion_days: float, *, n_cells: int = 40,
                       t_end_days: float = 80.0, n_out: int = 800, stop_fraction: float = 0.985) -> dict:
    """Small coated depots spread uniformly through the slab.

    Each cell's depot releases dissolved nutrient into the gel at a constant rate for `depletion_days`
    (its coating sets that rate, independent of the gel), then stops. The dissolved nutrient then
    diffuses to the perfect sink at the release face. Fraction is of the total load released.
    """
    if D <= 0 or thickness_cm <= 0 or depletion_days <= 0:
        raise ValueError("D, thickness and depletion time must be positive")
    N = n_cells
    dx = thickness_cm / N
    dt = 0.4 * dx * dx / D
    rate = 1.0 / (depletion_days * DAY)            # load per volume per second
    m = np.zeros(N)                                # dissolved
    g = np.ones(N)                                 # undissolved store, load per volume = 1
    face_r = dx / (2.0 * D)
    steps = int(t_end_days * DAY / dt) + 1
    every = max(1, steps // n_out)
    G = np.zeros(N + 1)
    cum = 0.0
    ts, fs = [0.0], [0.0]
    for i in range(1, steps + 1):
        src = np.minimum(g, rate * dt)
        g -= src
        m += src
        Jf = m[0] / face_r
        G[0] = -Jf
        G[1:N] = -D * (m[1:] - m[:-1]) / dx
        m += dt * (G[:-1] - G[1:]) / dx
        cum += Jf * dt
        if i % every == 0:
            f = cum / thickness_cm
            ts.append(i * dt / DAY)
            fs.append(f)
            if f >= stop_fraction:
                break
    remaining = (m.sum() + g.sum()) * dx / thickness_cm
    return {"times_days": np.array(ts), "fraction": np.array(fs),
            "mass_error": abs(cum / thickness_cm - (1.0 - remaining)),
            "params": dict(D=D, thickness_cm=thickness_cm, depletion_days=depletion_days)}


def fraction_at(r: dict, day: float) -> float:
    return float(np.interp(day, r["times_days"], r["fraction"]))


def t90_days(r: dict, fraction: float = 0.9) -> float | None:
    f, t = r["fraction"], r["times_days"]
    idx = np.nonzero(f >= fraction)[0]
    if len(idx) == 0:
        return None
    j = int(idx[0])
    if j == 0:
        return float(t[0])
    return float(t[j - 1] + (fraction - f[j - 1]) / (f[j] - f[j - 1]) * (t[j] - t[j - 1]))


def shape_exponent(r: dict, lo: float = 0.1, hi: float = 0.6) -> float:
    """Slope of log(fraction) against log(time) between lo and hi of the load: 0.5 Fickian, 1 zero-order."""
    f, t = r["fraction"], r["times_days"]
    sel = (f >= lo) & (f <= hi) & (t > 0)
    x, y = np.log(t[sel]), np.log(f[sel])
    return float(np.polyfit(x, y, 1)[0])


# --------------------------------------------------------------------------
# Sizing
# --------------------------------------------------------------------------
def required_thickness_cm(D: float, days: float = TARGET_DAYS, sides: int = 1, fraction: float = 0.9) -> float:
    t1 = T.release_time_days(D, 1.0, sides, fraction)        # days for a 1 cm slab; time scales with L^2
    return math.sqrt(days / t1)


def required_retardation(D: float, thickness_cm: float, days: float = TARGET_DAYS,
                         sides: int = 1, fraction: float = 0.9) -> float:
    return days / T.release_time_days(D, thickness_cm, sides, fraction)


def _bisect_log(f, lo: float, hi: float, target: float, rel: float = 0.01, iters: int = 16,
                decreasing: bool = True) -> float:
    """Find x with f(x) = target, f monotonic in x, bisecting in log space."""
    for _ in range(iters):
        mid = math.sqrt(lo * hi)
        v = f(mid)
        if abs(v - target) / target < rel:
            return mid
        too_fast = v < target
        if too_fast == decreasing:      # f decreasing in x and result too small -> reduce x
            hi = mid
        else:
            lo = mid
    return math.sqrt(lo * hi)


def _t90_or_big(**kw) -> float:
    t = t90_days(simulate(**kw))
    return t if t is not None else 1e6


def _t90_or_big_disp(**kw) -> float:
    t = t90_days(simulate_dispersed(t_end_days=90, **kw))
    return t if t is not None else 1e6


def slab_depot_limit(D: float = _K_LG, days: float = TARGET_DAYS) -> dict:
    """Why a depot behind a skin over the WHOLE disc cannot be zero-order at 28 days."""
    L = T._disc_thickness_cm()
    per_rho = 0.9 * L * L / (days * DAY * D)
    return {"biot_per_depot_ratio": per_rho, "max_depot_ratio_for_zero_order": 0.3 / per_rho,
            "note": ("lasting T days needs k = 0.9 rho L / T, so Bi = k L / D = 0.9 rho L^2 / (T D) grows with the "
                     "depot ratio rho; zero-order needs Bi <~ 0.3 (assumed threshold, conf: low) and a depot "
                     "needs rho >> 1. Small granules escape this because their own Biot number is tiny")}


def stack_speed_check(n_pads: int = 5, pad_days: float = 4.0) -> dict:
    """If the stack pads are sealed, each thin pad empties far faster than the days it must last."""
    th = T._disc_thickness_cm() / n_pads
    t90 = T.release_time_days(_K_LG, th, 1, 0.9)
    return {"pad_thickness_cm": th, "t90_days_per_pad": t90, "slowdown_needed": pad_days / t90,
            "note": ("the same total volume cut into thin pads makes each pad release faster, so a stack does "
                     "not relieve the speed problem; it needs the same levers, harder (conf: low)")}


@lru_cache(maxsize=1)
def levers() -> list[dict]:
    L0 = T._disc_thickness_cm()
    D = _K_LG
    nc = 24
    rows = []

    def row(name, required, params, sim_kw, evidence, side, expo_note=""):
        r = simulate(**sim_kw)
        t90 = t90_days(r)
        n = shape_exponent(r)
        rows.append({"lever": name, "required": required, "parameters": params, "t90_days_check": t90,
                     "shape_exponent": n, "fixes_speed": t90 is not None and abs(t90 - TARGET_DAYS) / TARGET_DAYS < 0.08,
                     "fixes_shape": n > 0.85, "evidence": evidence, "side_effect": side, "conf": CONF})

    th = required_thickness_cm(D)
    row("thicker disc", f"{th:.1f} cm thick ({th / L0:.1f}x the Stage 2 disc)", {"thickness_cm": th},
        dict(D=D, thickness_cm=th, n_cells=nc, t_end_days=60),
        "none needed: release time scaling with thickness squared is textbook diffusion",
        f"{th / L0:.1f}x the volume of gel for the same 80 mL of water, so it changes the capacity requirement")

    R = required_retardation(D, L0)
    row("bind the nutrient in the gel", f"retardation factor {R:.1f} (nutrient held ~{R:.1f}x more than it is free)",
        {"retardation": R}, dict(D=D, thickness_cm=L0, retardation=R, n_cells=nc, t_end_days=60),
        "not found: no source on binding of K+ or NO3- to Ca-alginate was read",
        "binding also holds the nutrient back from the plant; a fixed fraction may never release")

    Dreq = T.required_diffusivity(L0, 1, 0.9, TARGET_DAYS)
    row("denser gel (lower D)", f"D about {Dreq:.2e} cm2/s ({D / Dreq:.1f}x lower than the sourced bead value)",
        {"D_cm2_s": Dreq}, dict(D=Dreq, thickness_cm=L0, n_cells=nc, t_end_days=60),
        "not found: no primary source read on how alginate or calcium concentration changes ION diffusivity "
        "(the Gels 2022 table does not say which concentration its D belongs to)",
        "a denser, more crosslinked gel swells and holds water differently, which Stage 2's gel network never modelled")

    kf = lambda k: _t90_or_big(D=D, thickness_cm=L0, k_skin=k, n_cells=nc, t_end_days=70)
    k = _bisect_log(kf, 1e-7, 1e-4, TARGET_DAYS)
    row("skin only", f"skin permeability about {k:.1e} cm/s", {"k_skin_cm_per_s": k},
        dict(D=D, thickness_cm=L0, k_skin=k, n_cells=nc, t_end_days=70),
        "idea only (conf: low): a coating or denser outer layer; no alginate-skin permeability was found",
        "first-order release: slow enough on average, but still front-loaded in shape")

    rf = lambda rho: _t90_or_big(D=D, thickness_cm=L0, depot_ratio=rho, n_cells=nc, t_end_days=70)
    rho = _bisect_log(rf, 1.01, 200.0, TARGET_DAYS, decreasing=False)
    row("sparingly soluble depot", f"loaded about {rho:.1f}x its saturation concentration in the gel water",
        {"depot_ratio": rho}, dict(D=D, thickness_cm=L0, depot_ratio=rho, n_cells=nc, t_end_days=70),
        "a struvite depot in a hydrogel gave about 6-7 days of phosphate release (abstract; not alginate, acidic "
        "medium), so the idea works at week scale, not shown at 28 days",
        "shape stays square-root; the salt must be sparingly soluble, safe indoors and plant-available")

    rho2 = 5.0
    kf2 = lambda kk: _t90_or_big(D=D, thickness_cm=L0, depot_ratio=rho2, k_skin=kk, n_cells=nc, t_end_days=70)
    k2 = _bisect_log(kf2, 1e-7, 1e-4, TARGET_DAYS)
    bi = k2 * L0 / D
    row("depot behind a skin (one slab)",
        f"depot {rho2:.0f}x saturation (chosen, not derived) behind a skin of about {k2:.1e} cm/s over the whole disc",
        {"depot_ratio": rho2, "k_skin_cm_per_s": k2, "biot": bi},
        dict(D=D, thickness_cm=L0, depot_ratio=rho2, k_skin=k2, n_cells=nc, t_end_days=70),
        "the coated-granule idea applied to the whole disc; no source applies it at this scale",
        f"limited by its Biot number ({bi:.1f}): the gel resists as much as the skin, so release is not "
        "zero-order; see slab_depot_limit()")

    df = lambda dep: _t90_or_big_disp(D=D, thickness_cm=L0, depletion_days=dep, n_cells=nc)
    dep = _bisect_log(df, 3.0, 60.0, TARGET_DAYS, decreasing=False)
    rd = simulate_dispersed(D, L0, dep, n_cells=nc, t_end_days=70)
    t90d, nd = t90_days(rd), shape_exponent(rd)
    rows.append({"lever": "small coated depots dispersed in the gel",
                 "required": (f"granule size and coating chosen so each depot empties at constant rate over about "
                              f"{dep:.0f} days; the gel adds a lag and tail of a few days"),
                 "parameters": {"depletion_days": dep}, "t90_days_check": t90d, "shape_exponent": nd,
                 "fixes_speed": t90d is not None and abs(t90d - TARGET_DAYS) / TARGET_DAYS < 0.08,
                 "fixes_shape": nd > 0.85,
                 "evidence": ("the coated-granule mechanism (lag, constant release, decay) from a review (conf: med); "
                              "a biodegradable coating for a Ca-alginate pad was not found"),
                 "side_effect": ("needs a coating and a depot salt that are safe indoors and biodegradable; "
                                 "'tailing' and cost are known problems; the nutrient dose is unsized"),
                 "conf": CONF})
    return rows


def render_markdown() -> str:
    th = T._disc_thickness_cm()
    L = ["# Stage 2: slowing nutrient release (idealised simulation, conf: low)", "",
         f"Starting point: K+ in Ca-alginate beads, D = {_K_LG:.2e} cm2/s (Gels 2022, `conf: high` for beads in "
         f"stirred water). In the {th:.2f} cm disc about 90% leaves from one face in "
         f"{T.release_time_days(_K_LG, th, 1, 0.9):.1f} days, against a {TARGET_DAYS:.0f}-day target.", "",
         "This is an idealised slab: constant D, perfect sink or skin, no soil, no swelling, a diffusible nutrient. "
         "It sizes levers; it does not predict a pad. It says nothing about water delivery.", "",
         "| lever | required to last 28 days | shape exponent | evidence |", "|---|---|---|---|"]
    for l in levers():
        L.append(f"| {l['lever']} | {l['required']} | {l['shape_exponent']:.2f} | {l['evidence']} |")
    s = stack_speed_check()
    L += ["", "Shape exponent: 0.5 is front-loaded diffusion, 1.0 is constant (zero-order) release. The dispersed "
          "depots read above 1 because of the start-up lag while the gel fills; read it as zero-order after the lag.", "",
          "## Result", "",
          "Only **small coated depots dispersed in the gel** fix both the speed and the shape. The others reach 28 "
          "days but leave the release front-loaded. A depot behind a skin over the whole disc does not get there "
          f"either: its Biot number is {next(l for l in levers() if l['lever'] == 'depot behind a skin (one slab)')['parameters']['biot']:.1f}, "
          "so the gel resists as much as the skin (see `slab_depot_limit()`).", "",
          "## Stacked pads do not relieve this", "",
          f"Five sealed pads cut from the same volume are {s['pad_thickness_cm']:.2f} cm thick each and would empty in "
          f"about {s['t90_days_per_pad']:.2f} days, against the 4 days each must last: about "
          f"{s['slowdown_needed']:.0f}x too fast. {s['note']}", "",
          "## What this does not show", "",
          "- The nutrient demand is not in the spec (the nutrient EC target is null), so the dose and the actual "
          "release rate are unsized; the simulation is dimensionless.",
          "- No source was found for the skin permeability or the binding that these levers would need.",
          "- Coated depots are proven as fertiliser granules, not for a biodegradable Ca-alginate pad.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    print(render_markdown())
