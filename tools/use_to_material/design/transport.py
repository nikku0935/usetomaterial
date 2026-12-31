"""Sourced diffusion inputs for nutrient ions in Ca-alginate, and what they imply for the disc.

WHAT WAS READ (2026-12-31, via NCBI E-utilities / Europe PMC APIs)
    Gels 2022, 8(9):548, doi 10.3390/gels8090548 (PMC9498892, open access). FULL TEXT read. It
    releases K+ and NO3- from Ca-alginate beads into stirred deionised water and fits a
    diffusion coefficient with the sphere equation  ln((Ct-Cf)/(C0-Cf)) = -pi^2 D t / r^2 + c.
    Amsden & Turner 1999 (abstract) and a 2026 review (abstract) are used for DIRECTION only.

WHAT THE NUMBERS ARE, AND ARE NOT
    These are diffusion coefficients of ions out of 2.83-4 mm beads into stirred water at 25 C.
    They are NOT a pad, NOT in soil, and NOT water delivery. disc_implication() applies them to
    the Stage 2 disc geometry as an order-of-magnitude check and labels itself conf: low.

HOW THE MEASURED D'S BEAR ON STAGE 2
    Stage 2 asked about the SHAPE of release (Fickian vs zero-order). These numbers bear on its
    SPEED: at the sourced D, a 1.6 cm disc loses most of a diffusible nutrient in days, not the
    28 days the pad is meant to last. The shape problem (front-loading) is real, but the speed
    problem is larger and the inverse-design function says by how much.
"""
from __future__ import annotations

import math

from . import release

DAY = 86400.0

_GELS22 = {"doi": "10.3390/gels8090548", "pmid": None, "pmcid": "PMC9498892", "read": "full_text",
           "type": "primary",
           "citation": "Gels 2022, 8(9):548, 'Macroalgal-Derived Alginate Soil Amendments for Water Retention, "
                       "Nutrient Release Rate Reduction, and Soil pH Control' (open access)"}

_BASIS = ("Ca-alginate beads (laboratory-grade sodium alginate dripped through a 1 mm nozzle into 2 wt% CaCl2, "
          "hardened 24 h, sieved to 2.83-4 mm), impregnated with KCl and NH4NO3; 30 g wet beads in 300 mL "
          "deionised water, 25 C, stirred at 500 rpm; D from the slope of ln((Ct-Cf)/(C0-Cf)) against time = "
          "-pi^2 D / r^2 (Gels 2022, Table 3, full text read)")
_CAVEAT = ("beads, not a pad; stirred deionised water, not soil and not fertiliser solution; the paper's Table 3 "
           "does not say which of its 1, 2 and 5 wt% alginate gels the value is for; a nutrient, not water; "
           "triplicate runs, single laboratory")


def _gel(nutrient, source, value, gm):
    return {
        "property": "diffusion_coefficient_in_gel", "value": value, "unit": "cm2/s",
        "nutrient": nutrient, "alginate_source": source,
        "process": "calcium alginate ionic gelation",
        "medium": "deionised water (stirred, 500 rpm)", "medium_ec": None, "temperature_c": 25,
        "geometry": "spherical beads", "thickness_mm": None, "time_days": None,
        "basis": _BASIS + (f"; alginate G/M ratio {gm} (paper abstract)"),
        "caveat": _CAVEAT, "source": "https://doi.org/10.3390/gels8090548",
        "conf": "high", "verified_via": "page_read",
        "note": "value read from the paper's Table 3 in the fetched full text, this session",
    }


def _free(nutrient, value):
    return {
        "property": "diffusion_coefficient_free_water", "value": value, "unit": "cm2/s",
        "nutrient": nutrient, "alginate_source": None,
        "process": "calcium alginate ionic gelation",
        "medium": "water at infinite dilution", "medium_ec": None, "temperature_c": 25,
        "geometry": None, "thickness_mm": None, "time_days": None,
        "basis": "quoted in Gels 2022 Table 3 from Lide (CRC Handbook), its ref 63; Lide itself was not read",
        "caveat": "second-hand citation of a handbook value; not a gel measurement; the temperature is the "
                  "table's stated 25 C for the study, not confirmed for the handbook value",
        "source": "https://doi.org/10.3390/gels8090548",
        "conf": "med", "verified_via": "page_read",
        "note": "a value a primary paper cites, not one checked against its own handbook source",
    }


MEASUREMENTS: list[dict] = [
    _gel("K+", "LG", 5.02e-6, 0.53), _gel("K+", "IW", 4.14e-6, 0.36),
    _gel("NO3-", "LG", 7.07e-6, 0.53), _gel("NO3-", "IW", 5.61e-6, 0.36),
    _free("K+", 1.96e-5), _free("NO3-", 1.90e-5),
]

EVIDENCE: dict[str, dict] = {
    "amsden_turner_1999": {
        "finding": ("protein diffusion in Ca-alginate gels was greatest for alginate of LOW guluronic acid content "
                    "and lower for HIGH guluronic acid content; explained by backbone flexibility"),
        "solute": "bovine serum albumin", "values": None,
        "process": "diffusivity of BSA in isotropic Ca-alginate gels made from alginates of different G content; "
                   "methods not read (abstract only)",
        "scope": "a protein, not a nutrient ion; no number extracted; direction only",
        "source": {"doi": "10.1002/(sici)1097-0290(19991205)65:5<605::aid-bit14>3.0.co;2-c", "pmid": "10516587",
                   "read": "abstract", "type": "primary", "citation": "Amsden & Turner 1999, Biotechnol Bioeng"},
        "conf": "high",
        "note": "this is the only source here that isolates guluronic acid content; it points one way for a protein"},
    "lab_soil_mismatch_2026": {
        "finding": ("aqueous release tests predict faster release and shorter durations than soil conditions "
                    "(a consistent laboratory-soil mismatch); they also tend to overestimate swelling and ignore "
                    "external transport resistances"),
        "values": None,
        "process": "review of polysaccharide hydrogel fertiliser carriers; abstract read",
        "scope": "a review; direction only",
        "source": {"doi": "10.3390/gels12060497", "pmid": None, "pmcid": "PMC13298329", "read": "abstract",
                   "type": "review", "citation": "Gels 2026, 12(6):497"},
        "conf": "med",
        "note": "if it holds for alginate, release into soil would be SLOWER than the beads-in-water D implies"},
}

NOT_FOUND: list[str] = [
    "diffusion coefficient of a nutrient in the pad at the pad's own alginate concentration "
    "(the Gels 2022 Table 3 concentration among 1, 2 and 5 wt% was not identified)",
    "diffusion coefficients with the fertiliser mixture present (ionic strength changes the gel)",
    "release into soil or a potting mix, as opposed to stirred deionised water",
    "water delivery: nothing here says how fast the pad delivers WATER to the plant",
    "geometry: all D's are from 2.83-4 mm beads; no disc of 1.6 cm was measured",
    "a primary quantitative source on how guluronic acid content changes ION diffusivity",
]


# --------------------------------------------------------------------------
# Physics: Crank series. Sphere (the paper's equation) and slab (our disc)
# --------------------------------------------------------------------------
def sphere_fraction(D_cm2_s: float, radius_cm: float, t_s: float, terms: int = 400) -> float:
    """Fraction released from a sphere initially uniform, into a perfect sink (Crank)."""
    if t_s <= 0:
        return 0.0
    s = 0.0
    for n in range(1, terms + 1):
        s += math.exp(-(n ** 2) * math.pi ** 2 * D_cm2_s * t_s / radius_cm ** 2) / n ** 2
    return 1.0 - 6.0 / math.pi ** 2 * s


def slab_fraction(D_cm2_s: float, thickness_cm: float, t_s: float, sides: int = 1, terms: int = 400) -> float:
    """Fraction released from a slab, perfect sink. sides=1: release from one face only (the whole
    thickness is the diffusion path); sides=2: both faces (half the thickness)."""
    if sides not in (1, 2):
        raise ValueError("sides must be 1 or 2")
    if t_s <= 0:
        return 0.0
    l = thickness_cm / sides
    s = 0.0
    for n in range(terms):
        k = 2 * n + 1
        s += math.exp(-(k ** 2) * math.pi ** 2 * D_cm2_s * t_s / (4 * l ** 2)) / k ** 2
    return 1.0 - 8.0 / math.pi ** 2 * s


def release_time_days(D_cm2_s: float, thickness_cm: float, sides: int = 1, fraction: float = 0.9) -> float:
    """Days for a slab to release `fraction` of its load (bisection on slab_fraction)."""
    if not 0.0 < fraction < 1.0:
        raise ValueError("fraction must be between 0 and 1")
    lo, hi = 0.0, 1.0
    while slab_fraction(D_cm2_s, thickness_cm, hi * DAY, sides) < fraction:
        hi *= 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if slab_fraction(D_cm2_s, thickness_cm, mid * DAY, sides) < fraction:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def required_diffusivity(thickness_cm: float, sides: int = 1, fraction: float = 0.9, days: float = 28.0) -> float:
    """The D (cm2/s) at which a slab takes `days` to release `fraction`. Release time scales as 1/D."""
    ref = 1e-6
    return ref * release_time_days(ref, thickness_cm, sides, fraction) / days


def _disc_thickness_cm() -> float:
    d = release.DISC_DIAMETER_CM["value"]
    return release.centred_payload()["design_target_ml"] / (math.pi * (d / 2) ** 2)


def disc_implication() -> dict:
    """What the sourced D's imply for the Stage 2 disc. An order-of-magnitude check, conf: low."""
    th = _disc_thickness_cm()
    by = {}
    for nut in ("K+", "NO3-"):
        D = next(r["value"] for r in MEASUREMENTS
                 if r["property"] == "diffusion_coefficient_in_gel" and r["nutrient"] == nut
                 and r["alginate_source"] == "LG")
        t1 = release_time_days(D, th, 1, 0.9)
        t2 = release_time_days(D, th, 2, 0.9)
        by[nut] = {"D_cm2_s": D, "t90_days_one_sided": t1, "t90_days_two_sided": t2,
                   "required_D_for_28_days_one_sided": required_diffusivity(th, 1, 0.9, 28.0),
                   "slowdown_needed_for_28_days_one_sided": D / required_diffusivity(th, 1, 0.9, 28.0)}
    return {
        "thickness_cm": th, "disc_diameter_cm": release.DISC_DIAMETER_CM["value"], "by_nutrient": by,
        "conf": "low",
        "note": ("applies D measured in 2.83-4 mm beads in stirred deionised water to a 1.6 cm disc, assuming "
                 "a perfect sink and the same D at the disc's own alginate concentration; none of that is "
                 "known. A review (conf: med) says water tests overstate soil release rates, so this may be a "
                 "lower bound on release time. It concerns a diffusible nutrient, not water delivery"),
    }


def g_content_effect() -> dict:
    """Do the sources agree on how guluronic acid content changes diffusion? No, and one is confounded."""
    ion = {r["alginate_source"]: r["value"] for r in MEASUREMENTS
           if r["property"] == "diffusion_coefficient_in_gel" and r["nutrient"] == "K+"}
    return {
        "protein_study_says_higher_G_slows_diffusion": True,
        "ion_study_lower_G_slowed_diffusion": ion["IW"] < ion["LG"],   # IW has G/M 0.36, LG 0.53
        "signs_agree": False,
        "confounded": True,
        "why": ("the ion study compared a CRUDE kelp-waste alginate (G/M 0.36) with laboratory-grade (0.53), "
                "so G content is confounded with impurities and processing; the protein study isolates G "
                "content but for a protein, not an ion"),
        "direction_claimed": None,
        "conf": "low",
    }


def render_markdown() -> str:
    imp = disc_implication()
    g = g_content_effect()
    L = ["# Stage 2: sourced diffusion inputs, and what they imply for the disc", "",
         "Source read this session: Gels 2022, 8(9):548 (doi 10.3390/gels8090548, open access, full text). "
         "Values are for ions leaving 2.83-4 mm Ca-alginate beads into stirred deionised water at 25 C. "
         "They are not a pad, not soil, and not water delivery.", "",
         "| nutrient | alginate | D (cm2/s) | conf |", "|---|---|---|---|"]
    for r in MEASUREMENTS:
        who = r["alginate_source"] or "free water"
        L.append(f"| {r['nutrient']} | {who} | {r['value']:.2e} | {r['conf']} |")
    L += ["", f"## What it implies for the {imp['disc_diameter_cm']:.0f} cm disc, "
          f"{imp['thickness_cm']:.2f} cm thick (conf: low)", "",
          "| nutrient | D | days to release 90%, one face | both faces | slow-down needed for 28 days (one face) |",
          "|---|---|---|---|---|"]
    for nut, v in imp["by_nutrient"].items():
        L.append(f"| {nut} | {v['D_cm2_s']:.2e} | {v['t90_days_one_sided']:.1f} | "
                 f"{v['t90_days_two_sided']:.1f} | {v['slowdown_needed_for_28_days_one_sided']:.1f}x |")
    L += ["", imp["note"], "",
          "## Guluronic acid content and diffusion: the sources do not agree", "", g["why"], "",
          "No direction is claimed (conf: low).", "", "## NOT FOUND", ""]
    L += [f"- {n}" for n in NOT_FOUND]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    print(render_markdown())
