"""Stoichiometric model: glucose -> alginate precursor (GDP-mannuronate) -> alginate.

A ~20-reaction core model solved as a linear program (scipy.optimize.linprog, method="highs").
It asks ONE question: is there a stoichiometric ceiling below the carbon limit? It does not
pre-assert the answer; solve it and read the result.

WHAT THE MODEL IS, AND IS NOT
    There is no biomass here: no growth, no growth-associated ATP, no maintenance by default.
    The yield is therefore an UPPER BOUND for a cell that does nothing but make alginate. It
    says nothing about real cells. Every reaction is written from prior knowledge of
    central metabolism (conf: low); the genes behind them are recorded in PATHWAY_EVIDENCE
    with how each was checked.

SIMPLIFICATIONS, STATED
    - Glucose enters by glucokinase. Azotobacter also has a quinoprotein (membrane-bound)
      glucose dehydrogenase that oxidises glucose to gluconate in the periplasm; that
      route is left out.
    - The lower half of glycolysis (GAP -> pyruvate) and the TCA cycle are LUMPED.
    - FADH2 is folded into NADH in the TCA lump.
    - ATP, NADH and NADPH are balanced as pools; ADP, NAD+ and NADP+ are implicit.
    - The P/O ratio (ATP per NADH respired) is an assumed parameter, so yield_curve() sweeps it.
    - Nucleotide-sugar carbon is counted as the sugar only. GDP recycling is folded into the
      one ATP charged at the guanylyltransferase step.
    - The central route is the Entner-Doudoroff pathway (zwf/edd/eda). The gene annotations
      are UNREVIEWED (automated) UniProt entries, and no 6-phosphofructokinase was found; a
      search with no hit is not proof of absence.

THE PHASE-1 LESSON, KEPT ON PURPOSE (do not delete)
    When a linear program is infeasible, a phase-1 diagnosis with slack variables names a
    metabolite. That metabolite is the CHEAPEST PLACE TO PATCH the infeasibility, NOT the
    reaction that caused it. Here, forcing flux through the oxidative Entner-Doudoroff branch
    makes NADPH with no way to dispose of it if the transhydrogenase is modelled as
    irreversible (NADH -> NADPH only). Phase-1 names the metabolite NADPH. The real cause is
    the wrong reversibility, and making the transhydrogenase reversible removes the
    infeasibility with no patch at all. In an earlier project a diagnosis blamed succinyl-CoA
    for what was really an irreversible transhydrogenase. Check cofactor-balancing reactions
    for wrong reversibility BEFORE trusting the metabolite phase-1 names.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import linprog

BIG = 1000.0

CONSTANTS: dict[str, dict] = {
    "po_ratio": {"value": 2.0, "unit": "ATP per NADH respired", "conf": "low",
                 "note": "assumed P/O ratio; no source fetched; swept in yield_curve()"},
    "glc_uptake": {"value": 1.0, "unit": "mmol/gDW/h (normalised)", "conf": "low",
                   "note": "uptake normalised to 1 so fluxes read as yields; not a measured rate"},
    "forced_ed_flux": {"value": 0.1, "unit": "fraction of glucose uptake", "conf": "low",
                       "note": "illustrative fraction forced through the oxidative ED branch to reproduce the "
                               "phase-1 lesson, e.g. a cell that must make NADPH; not a measured partition"},
    "maintenance_atp": {"value": 0.0, "unit": "ATP per glucose", "conf": "low",
                        "note": "no maintenance is modelled by default; swept by the tests"},
}

# Carbon atoms per metabolite (sugar carbon only for nucleotide sugars).
CARBON = {"GLC": 6, "G6P": 6, "F6P": 6, "M6P": 6, "M1P": 6, "GDPM": 6, "GDPMA": 6, "ALG": 6,
          "P6G": 6, "KDPG": 6, "PYR": 3, "GAP": 3, "ACCOA": 2, "CO2": 1,
          "O2": 0, "ATP": 0, "NADH": 0, "NADPH": 0}
METABOLITES = list(CARBON)

# --------------------------------------------------------------------------
# What was checked about the genes (UniProt REST, 2026-12-29)
# --------------------------------------------------------------------------
_EV = dict(verified_via="api")
PATHWAY_EVIDENCE: dict[str, dict] = {
    "glk": dict(accession="C1DJ86", enzyme="glucokinase", conf="med", reviewed=False, **_EV,
                note="A. vinelandii DJ entry glk-2; UNREVIEWED automated annotation; a second copy C1DRP6 exists"),
    "pgi": dict(accession="C1DSC1", enzyme="glucose-6-phosphate isomerase", conf="med", reviewed=False, **_EV,
                note="A. vinelandii DJ; UNREVIEWED automated annotation"),
    "zwf": dict(accession="C1DDK5", enzyme="glucose-6-phosphate 1-dehydrogenase", conf="med", reviewed=False, **_EV,
                note="A. vinelandii DJ; UNREVIEWED automated annotation; other copies exist"),
    "edd": dict(accession="C1DRP5", enzyme="phosphogluconate dehydratase", conf="med", reviewed=False, **_EV,
                note="A. vinelandii DJ; UNREVIEWED automated annotation; a second copy C1DKQ0 exists"),
    "eda": dict(accession="C1DKP7", enzyme="2-dehydro-3-deoxy-phosphogluconate aldolase", conf="med", reviewed=False, **_EV,
                note="A. vinelandii DJ; UNREVIEWED automated annotation"),
    "algA": dict(accession="C1DP85", enzyme="bifunctional: mannose-6-phosphate isomerase (EC 5.3.1.8) and "
                 "mannose-1-phosphate guanylyltransferase (EC 2.7.7.13)", conf="med", reviewed=False, **_EV,
                 note="A. vinelandii DJ, 481 aa; UNREVIEWED. The older P70800 is only 186 aa and looks like a fragment"),
    "algC": dict(accession="C1DI54", enzyme="phosphomannomutase/phosphoglucomutase", conf="med", reviewed=False, **_EV,
                 note="A. vinelandii DJ; UNREVIEWED automated annotation"),
    "algD": dict(accession="P51585", enzyme="GDP-mannose 6-dehydrogenase (EC 1.1.1.132)", conf="high", reviewed=True, **_EV,
                 note="reviewed entry, 436 aa"),
    "alg8": dict(accession="P94199", enzyme="alginate polymerisation glycosyltransferase", conf="high", reviewed=True, **_EV,
                 note="reviewed entry, 492 aa (from the Stage 3 accession table)"),
    "gcd": dict(accession="C1DE34", enzyme="quinoprotein glucose dehydrogenase", conf="med", reviewed=False, **_EV,
                note="the periplasmic glucose route this model leaves out; UNREVIEWED"),
    "pfkA": dict(accession=None, enzyme="6-phosphofructokinase", conf="low", reviewed=False, **_EV,
                 note="the UniProt search returned no entry for this name. An absent search hit is not proof the "
                      "gene is absent; it is consistent with an ED-only glycolysis and nothing more"),
}


# --------------------------------------------------------------------------
# The model
# --------------------------------------------------------------------------
def _reactions(po: float, atpm: float, thd: str, nadph_use_ub: float,
               zwf_lb: float, glc_fixed: float | None):
    glc = CONSTANTS["glc_uptake"]["value"]
    R: dict[str, tuple[dict, float, float]] = {
        "EX_GLC": ({"GLC": 1}, glc_fixed if glc_fixed is not None else 0.0,
                   glc_fixed if glc_fixed is not None else glc),
        "GLK":   ({"GLC": -1, "ATP": -1, "G6P": 1}, 0, BIG),
        "PGI":   ({"G6P": -1, "F6P": 1}, -BIG, BIG),
        "PMI":   ({"F6P": -1, "M6P": 1}, -BIG, BIG),          # AlgA, isomerase activity
        "PMM":   ({"M6P": -1, "M1P": 1}, -BIG, BIG),          # AlgC
        "GMP":   ({"M1P": -1, "ATP": -1, "GDPM": 1}, 0, BIG),  # AlgA, guanylyltransferase; 1 ATP incl. GDP recycling
        "GMD":   ({"GDPM": -1, "GDPMA": 1, "NADH": 2}, 0, BIG),  # AlgD
        "POLY":  ({"GDPMA": -1, "ALG": 1}, 0, BIG),           # Alg8 / Alg44 etc.
        "EX_ALG": ({"ALG": -1}, 0, BIG),
        "ZWF":   ({"G6P": -1, "P6G": 1, "NADPH": 1}, zwf_lb, BIG),
        "EDD":   ({"P6G": -1, "KDPG": 1}, 0, BIG),
        "EDA":   ({"KDPG": -1, "PYR": 1, "GAP": 1}, 0, BIG),
        "LOWER": ({"GAP": -1, "PYR": 1, "ATP": 1, "NADH": 1}, 0, BIG),   # lumped lower glycolysis
        "PDH":   ({"PYR": -1, "ACCOA": 1, "CO2": 1, "NADH": 1}, 0, BIG),
        "TCA":   ({"ACCOA": -1, "CO2": 2, "NADH": 4, "ATP": 1}, 0, BIG),  # lumped; FADH2 folded into NADH
        "RESP":  ({"NADH": -1, "O2": -0.5, "ATP": po}, 0, BIG),
        "ATPM":  ({"ATP": -1}, atpm, BIG),
        "THD":   ({"NADH": -1, "NADPH": 1}, -BIG if thd == "reversible" else 0.0, BIG),
        "NADPH_USE": ({"NADPH": -1}, 0, nadph_use_ub),
        "EX_O2": ({"O2": 1}, 0, BIG),
        "EX_CO2": ({"CO2": -1}, 0, BIG),
    }
    return R


def _build(po_ratio=None, atpm=None, thd="reversible", nadph_use_ub=0.0, zwf_lb=0.0, glc_fixed=None):
    if thd not in {"reversible", "irreversible"}:
        raise ValueError("thd must be 'reversible' or 'irreversible'")
    po = CONSTANTS["po_ratio"]["value"] if po_ratio is None else po_ratio
    atpm = CONSTANTS["maintenance_atp"]["value"] if atpm is None else atpm
    R = _reactions(po, atpm, thd, nadph_use_ub, zwf_lb, glc_fixed)
    names = list(R)
    idx = {m: i for i, m in enumerate(METABOLITES)}
    S = np.zeros((len(METABOLITES), len(names)))
    for j, n in enumerate(names):
        for m, c in R[n][0].items():
            S[idx[m], j] = c
    bounds = [(R[n][1], R[n][2]) for n in names]
    return names, S, bounds, R


def carbon_balance() -> dict[str, float]:
    """Net carbon imbalance of every INTERNAL reaction (exchanges excluded). Must all be 0."""
    names, S, _, R = _build()
    out = {}
    for j, n in enumerate(names):
        if n.startswith("EX_"):
            continue
        out[n] = float(sum(CARBON[m] * c for m, c in R[n][0].items()))
    return out


def solve(po_ratio=None, atpm=None, thd="reversible", nadph_use_ub=0.0, zwf_lb=0.0, glc_fixed=None) -> dict:
    """Maximise alginate output. yield = EX_ALG / EX_GLC (both C6, so mol/mol = C-mol/C-mol)."""
    names, S, bounds, _ = _build(po_ratio, atpm, thd, nadph_use_ub, zwf_lb, glc_fixed)
    c = np.zeros(len(names))
    c[names.index("EX_ALG")] = -1.0
    res = linprog(c, A_eq=S, b_eq=np.zeros(S.shape[0]), bounds=bounds, method="highs")
    if res.status != 0:
        return {"status": "infeasible" if res.status == 2 else f"failed({res.status})",
                "yield": None, "fluxes": None}
    fl = dict(zip(names, res.x))
    glc = fl["EX_GLC"]
    return {"status": "optimal", "yield": (fl["EX_ALG"] / glc) if glc > 1e-12 else 0.0, "fluxes": fl}


def ceiling() -> dict:
    """Is there a stoichiometric ceiling below the carbon limit? Reports what the LP shows."""
    sol = solve()
    y = sol["yield"]
    return {
        "yield": y, "carbon_limit": 1.0,
        "below_carbon_limit": y < 1.0 - 1e-6,
        "scope": "no biomass, no growth ATP, no maintenance: an UPPER BOUND for a cell that only makes alginate",
        "conf": "low",
        "note": "reactions from prior knowledge of central metabolism; P/O ratio assumed; see PATHWAY_EVIDENCE",
    }


def yield_curve(po_values) -> list[tuple[float, float]]:
    """Yield against the assumed P/O ratio (ATP per NADH respired)."""
    return [(po, solve(po_ratio=po)["yield"]) for po in po_values]


# --------------------------------------------------------------------------
# The phase-1 lesson, reproduced
# --------------------------------------------------------------------------
def forced_ed_scenario(thd: str = "reversible") -> dict:
    """Force flux through the oxidative ED branch (a cell that must make NADPH) with no NADPH sink."""
    return solve(thd=thd, glc_fixed=CONSTANTS["glc_uptake"]["value"],
                 zwf_lb=CONSTANTS["forced_ed_flux"]["value"] * CONSTANTS["glc_uptake"]["value"])


def phase1_diagnosis(thd: str = "irreversible") -> dict:
    """Phase-1: add slack to every metabolite balance and minimise it. Returns the metabolites
    carrying slack, which is the CHEAPEST PLACE TO PATCH, not the cause."""
    glc = CONSTANTS["glc_uptake"]["value"]
    names, S, bounds, _ = _build(thd=thd, glc_fixed=glc,
                                 zwf_lb=CONSTANTS["forced_ed_flux"]["value"] * glc)
    m, n = S.shape
    A = np.hstack([S, np.eye(m), -np.eye(m)])
    c = np.concatenate([np.zeros(n), np.ones(2 * m)])
    res = linprog(c, A_eq=A, b_eq=np.zeros(m), bounds=bounds + [(0, None)] * (2 * m), method="highs")
    slack = res.x[n:n + m] + res.x[n + m:]
    return {"slack": {METABOLITES[i]: float(s) for i, s in enumerate(slack) if s > 1e-9},
            "total": float(slack.sum())}
