"""Sourcing pass, 21 December 2026: what was found, how it was checked, and
what was NOT found.

CLAUDE.md grades
    high  checked this session against a primary source or an API
    med   a review or search result, not primary
    low   prior knowledge, UNVERIFIED
A search-result summary is never `high`. `verified_via` says how:
    api               fetched from an API (PubMed, Crossref, UniProt, Europe PMC)
    page_read         the primary page or PDF text was fetched and read
    search_summary    only a search-result summary was seen
    prior_knowledge   nothing was fetched

NOTHING HERE CHANGES A SPEC TARGET. The nutrient EC limit, the ceiling factors
and the plant demand stay as they were (null or conf: low) because nothing
found is a sourced value for a SUCCULENT PAD. These are benchmarks that tell
you where to look and what the placeholders should be compared against.
"""
from __future__ import annotations

# --------------------------------------------------------------------------
# Measured values, in the design/process.py record schema
# --------------------------------------------------------------------------
_KALALEH_URL = "https://arxiv.org/abs/1311.6445"
_KALALEH_BASIS = ("bentonite-g-poly(acrylate-co-acrylamide) composite, free-swelling method "
                  "(Kalaleh, Tally, Atassi; arXiv:1311.6445)")
_KALALEH_CAVEAT = ("one microwave-made polyacrylate-bentonite composite, NOT alginate; arXiv "
                   "preprint; temperature and time were not read; the paper says 'water', not "
                   "'distilled water'")

# g of water per g of composite, by salt and concentration (w/w). Read from the PDF text.
KALALEH_WATER_G_PER_G = 1002
KALALEH_SALT_G_PER_G: dict[str, dict[str, int]] = {
    "NaCl":  {"0.9%": 77, "0.09%": 200, "0.009%": 516},
    "CaCl2": {"0.9%": 30, "0.09%": 84,  "0.009%": 326},
    "AlCl3": {"0.9%": 6,  "0.09%": 14,  "0.009%": 114},
}


def salt_retention_ratio(salt: str, conc: str) -> float:
    """Water uptake in a salt solution as a fraction of uptake in water."""
    return KALALEH_SALT_G_PER_G[salt][conc] / KALALEH_WATER_G_PER_G


# Wilske et al. 2014, PubMed 24037296 (abstract fetched via the NCBI API).
POLYACRYLATE_BACKBONE_PCT_PER_6_MONTHS = (0.12, 0.24)
EXTRAPOLATION_NOTE = ("the two-year figure is our own extrapolation (x4 half-years), not a "
                      "number the authors report")


def extrapolated_two_year_pct() -> float:
    """Top of the backbone range x 4 half-years. OUR extrapolation."""
    return POLYACRYLATE_BACKBONE_PCT_PER_6_MONTHS[1] * 4


def _kalaleh_records() -> list[dict]:
    base = dict(
        property="water_absorptivity", unit="g/g",
        process="polyacrylate chemical crosslinking",
        medium_ec=None, temperature_c=None, geometry=None, thickness_mm=None, time_days=None,
        basis=_KALALEH_BASIS, caveat=_KALALEH_CAVEAT, source=_KALALEH_URL,
        conf="high", verified_via="page_read",
        note="values read from the paper's own table in the PDF text, this session",
    )
    recs = [dict(base, value=KALALEH_WATER_G_PER_G, medium="water")]
    for salt, row in KALALEH_SALT_G_PER_G.items():
        for conc, v in row.items():
            recs.append(dict(base, value=v, medium=f"{conc} w/w {salt} solution"))
    return recs


_WILSKE_BASE = dict(
    process="polyacrylate chemical crosslinking", medium="agricultural soil (four soils)",
    medium_ec=None, temperature_c=None, geometry=None, thickness_mm=None,
    basis="one acrylate-based superabsorbent, 13C-labelled, CO2 efflux (Wilske et al. 2014, Environ Sci Pollut Res 21:9453)",
    source="https://pubmed.ncbi.nlm.nih.gov/24037296/ (doi:10.1007/s11356-013-2103-1; fetched via NCBI efetch)",
    conf="high", verified_via="api",
    note="verbatim from the PubMed abstract, this session",
)

MEASUREMENTS: list[dict] = _kalaleh_records() + [
    dict(_WILSKE_BASE, property="mineralisation_single_labelled", value=[0.45, 0.82], unit="% after 24 weeks",
         time_days=168,
         caveat="range is loamy sand (0.45) to loam (0.82); differences between soils were NOT significant; "
                "one product; single-label counts side groups, not the backbone"),
    dict(_WILSKE_BASE, property="polyacrylate_backbone_degradation", value=[0.12, 0.24],
         unit="% per 6 months", time_days=None,
         caveat="'if at all'; the authors' estimate from triple-labelled SAP; one product, one study"),
]

# --------------------------------------------------------------------------
# Evidence: findings, with the limitation that goes with each
# --------------------------------------------------------------------------
EVIDENCE: list[dict] = [
    {
        "id": "iowa_wet_dry",
        "topic": "succulents need a wet-dry cycle; root rot comes from too much water",
        "requirement": "release_rate (and the candidate Stage 0 soil dry-down requirement)",
        "finding": ('Iowa State Extension: "Setting up a wet-dry cycle where the soil is completely '
                    'wetted and then allowed to completely dry out" is "the best way to avoid root rot in '
                    'succulents"; "Root rot typically develops from too much water in the soil." The page '
                    "gives no number of days and no amount of water."),
        "source": "https://yardandgarden.extension.iastate.edu/how-to/common-problems-and-issues-succulents",
        "verified_via": "page_read", "conf": "high",
        "limitation": "qualitative only. It supports the soak-and-dry concern. It does NOT supply the "
                      "1.5x rot-safe factor or any rate.",
    },
    {
        "id": "ufifas_ec_thresholds",
        "topic": "salinity (EC) benchmarks for irrigation water and potting media",
        "requirement": "nutrient_solution_ec",
        "finding": ('UF/IFAS CIR 1092 (SS117): irrigation water is elevated at "usually greater than 1.5 to 2.0 '
                    'deciSiemens per meter"; if EC is greater than 2.0 dS/m, water "must usually be mixed with '
                    'another water source having lower EC, or not used for irrigation"; "Using water with an EC '
                    'less than 2.0 deciSiemens per meter is recommended." Table 5 (container media), Bedding and '
                    "Pot Plants: Low <0.8, Acceptable 0.8 to 2.0, Optimum 2.0 to 3.5, High 3.5 to 5.0, Very High "
                    ">5.0 dS/m."),
        "source": "https://edis.ifas.ufl.edu/publication/SS117",
        "verified_via": "page_read", "conf": "high",
        "limitation": "general irrigation and bedding/pot-plant benchmarks, NOT succulent-specific, and not a "
                      "sourced limit for a gel pad's released solution. The spec target stays null.",
    },
    {
        "id": "hooks_niu_sedum_salinity",
        "topic": "Sedum growth under saline irrigation",
        "requirement": "nutrient_solution_ec",
        "finding": ("Hooks & Niu 2019, Horticulturae 5(2):36: Sedum 'Angelina', 'Autumn Joy', 'Blue Spruce' in "
                    "Metro Mix 360, irrigation solution EC 1.5 (control), 5.0 and 10.0 mS/cm with NaCl added; "
                    "leachate EC averaged 2.7, 7.3 and 12.8 mS/cm. Relative total dry weight at EC 5 / EC 10: "
                    "38.4 / 19.8 % (Angelina), 53.4 / 15.4 % (Autumn Joy), 44.1 / 19.9 % (Blue Spruce)."),
        "source": "https://www.mdpi.com/2311-7524/5/2/36",
        "verified_via": "page_read", "conf": "med",
        "limitation": "figures came through a page summariser, not from my own reading of the tables: verify "
                      "against the paper. Three Sedum cultivars, NaCl-driven salinity not fertiliser. Growth was "
                      "already cut at EC 5, so this is a damage benchmark, not a safe limit.",
    },
    {
        "id": "kalaleh_salt_swelling",
        "topic": "salt collapses superabsorbent water uptake (the distilled-water trap, measured)",
        "requirement": "water_payload (capacity) and Stage 1 Trap 1",
        "finding": ("Kalaleh, Tally, Atassi (arXiv:1311.6445): a polyacrylate-bentonite composite absorbed 1002 g/g "
                    "in water but 77 g/g in 0.9% NaCl (about 13x less), 30 g/g in 0.9% CaCl2 and 6 g/g in 0.9% "
                    "AlCl3. Uptake rose as concentration fell (NaCl: 77, 200, 516 g/g at 0.9, 0.09, 0.009%)."),
        "source": "https://arxiv.org/abs/1311.6445",
        "verified_via": "page_read", "conf": "high",
        "limitation": "one polyacrylate composite, arXiv preprint. Alginate in a fertiliser solution was NOT "
                      "measured by anything found. The direction is confirmed; the size for alginate is not.",
    },
    {
        "id": "wilske_polyacrylate_biodegradation",
        "topic": "polyacrylate superabsorbent barely degrades in soil",
        "requirement": "end_of_life",
        "finding": ("Wilske et al. 2014: one acrylate-based SAP in four agricultural soils; mean degradation after "
                    "24 weeks 0.45 % (loamy sand) to 0.82 % (loam); the polyacrylate main chain degraded, if at "
                    "all, at 0.12-0.24 % per 6 months."),
        "source": "https://pubmed.ncbi.nlm.nih.gov/24037296/",
        "verified_via": "api", "conf": "high",
        "limitation": "one product. Supports polyacrylate as a poor end-of-life comparator; it does not define "
                      "what 'pass' means for this pad.",
    },
    {
        "id": "efsa_alginate_food_additive",
        "topic": "alginic acid and its salts (E 400-E 404) as food additives",
        "requirement": "non_toxic_indoor",
        "finding": ("EFSA J 2017;15(11):e05049: no need for a numerical ADI and no safety concern at the refined "
                    "exposure assessment for the reported uses as food additives."),
        "source": "https://pubmed.ncbi.nlm.nih.gov/32625343/ (doi:10.2903/j.efsa.2017.5049)",
        "verified_via": "api", "conf": "high",
        "limitation": "this is about the polymer eaten as a FOOD additive at food-use levels. It says nothing about "
                      "a finished garden pad (which carries fertiliser), about chewing, or about pets. "
                      "non_toxic_indoor stays unevaluated.",
    },
    {
        "id": "efsa_agar_food_additive",
        "topic": "agar (E 406) as a food additive",
        "requirement": "non_toxic_indoor",
        "finding": ("EFSA 2016 (doi:10.2903/j.efsa.2016.4645): no need for a numerical ADI and no safety concern for "
                    "the general population at the refined exposure assessment for the reported uses; 4,500 "
                    "mg/person (64 mg/kg bw per day) tolerated in humans for 12 weeks."),
        "source": "https://doi.org/10.2903/j.efsa.2016.4645 (abstract fetched via Crossref)",
        "verified_via": "api", "conf": "high",
        "limitation": "food additive at food-use levels, not a finished pad, not pets, not chewing.",
    },
    {
        "id": "ritger_peppas_exponents",
        "topic": "release exponent n: Fickian vs relaxation-controlled",
        "requirement": "release model shape (design/release.py)",
        "finding": ("A Europe PMC full-text table note (PMC7660939, a polyelectrolyte-film paper) states: n = 0.5 "
                    "Fickian (diffusion-controlled); 0.5 < n < 1.0 anomalous; n = 1.0 non-Fickian, "
                    "relaxation-controlled. The original is Ritger & Peppas 1987, J Control Release 5:23-36 "
                    "(doi:10.1016/0168-3659(87)90034-4, non-swellable devices) and 5:37-42 "
                    "(doi:10.1016/0168-3659(87)90035-6, swellable devices); both confirmed via Crossref."),
        "source": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7660939/fullTextXML",
        "verified_via": "api", "conf": "med",
        "limitation": "secondary source for the exponents. Geometry-specific values (0.45 cylinder, 0.43 sphere) "
                      "conflict across sources and were NOT confirmed. Read Part II for swellable gels.",
    },
    {
        "id": "alge_block_patterns",
        "topic": "which AlgE epimerase makes which block pattern",
        "requirement": "Stage 3 pathway and Stage 4 arms",
        "finding": ("Search results agree that AlgE4 almost exclusively makes alternating MG blocks, whereas AlgE1, "
                    "AlgE2, AlgE5 and AlgE6 make G-blocks (AlgE6 can also convert MG blocks to G-blocks); AlgE7 is "
                    "a bifunctional epimerase/lyase. Sources disagree on G-block length ordering."),
        "source": "https://pmc.ncbi.nlm.nih.gov/articles/PMC103533 and others returned by the search, "
                  "none read individually",
        "verified_via": "search_summary", "conf": "med",
        "limitation": "search summary only. AlgE4 is therefore probably the WRONG lever if the pad wants "
                      "G-blocks. Read the original papers before choosing an epimerase.",
    },
    {
        "id": "en17033_iso17556",
        "topic": "soil biodegradation criterion for mulch films",
        "requirement": "end_of_life",
        "finding": ("A 2018 University of Tennessee factsheet summarises EN 17033 as >= 90% conversion of carbon to "
                    "CO2 within 2 years at ambient soil conditions, tested by ISO 17556 (reconfirmed 2024)."),
        "source": "https://biodegradablemulch.tennessee.edu/wp-content/uploads/sites/214/2020/12/EU-regs-factsheet.pdf",
        "verified_via": "search_summary", "conf": "med",
        "limitation": "EN 17033 is for MULCH FILMS, not gel pads, and the current edition was not checked. It is a "
                      "model for what 'pass' could mean, not a defined requirement for this pad.",
    },
]

# --------------------------------------------------------------------------
# NOT FOUND: kept visible on purpose
# --------------------------------------------------------------------------
NOT_FOUND: list[dict] = [
    {"item": "plant_demand_ml_per_day",
     "tried": "searched for measured pot water use of Echeveria, Sedum, Kalanchoe; found only CAM background and "
              "a gravimetric-lysimeter METHOD paper using non-succulent ornamentals",
     "next_step": "measure it: weigh an unwatered succulent pot daily (Stage 5 bench test)"},
    {"item": "ceiling_factors",
     "tried": "searched extension sources on succulent watering; they are qualitative (wet-dry cycle) and give "
              "no rate or multiple of demand",
     "next_step": "no source expected; treat 3.0x and 1.5x as design assumptions and test them with plants"},
    {"item": "succulent_ec_limit",
     "tried": "found general irrigation/pot-plant EC benchmarks (UF/IFAS) and Sedum salinity damage data "
              "(Hooks & Niu); no succulent-specific safe limit for a released nutrient solution",
     "next_step": "search Crassulaceae salinity tolerance for a safe threshold before setting the target"},
    {"item": "alginate_in_fertiliser_solution",
     "tried": "found polyacrylate-composite salt data; nothing for calcium alginate in a fertiliser solution",
     "next_step": "measure it in the bench test, or search alginate swelling in mixed-ion solutions"},
    {"item": "finished_pad_toxicity",
     "tried": "found food-additive safety opinions for alginate and agar only",
     "next_step": "supplier safety data sheets for the actual pad, including the fertiliser; a standard for "
                  "consumer products"},
    {"item": "shelf_life_and_cost",
     "tried": "not searched in this pass",
     "next_step": "supplier datasheets and prices for the chosen alginate or agar"},
    {"item": "ritger_peppas_geometry_values",
     "tried": "sources disagree on 0.45 (cylinder), 0.43 (sphere) and the Case II values",
     "next_step": "read Ritger & Peppas 1987 Part I and II (doi:10.1016/0168-3659(87)90034-4, ...90035-6)"},
]

# --------------------------------------------------------------------------
# UniProt accessions, fetched via the REST API on 2026-12-21 (all reviewed)
# --------------------------------------------------------------------------
ACCESSIONS: dict[str, tuple[str, int]] = {
    "alg8":  ("P94199", 492),
    "alg44": ("P94200", 389),
    "algG":  ("P70805", 525),
    "algE1": ("Q44494", 1403),
    "algE2": ("Q44495", 997),
    "algE3": ("Q44496", 1839),
    "algE4": ("Q44493", 553),
    "algE5": ("Q44492", 997),
    "algE6": ("Q9ZFH0", 874),
    "algE7": ("Q9ZFG9", 856),
}
ACCESSIONS_NOTE = ("all Azotobacter vinelandii, all reviewed, fetched from the UniProt REST API on 2026-12-21; "
                   "organism, length and name must be re-checked by the Stage 3 verification script")


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------
def render_markdown() -> str:
    out = [
        "# Sourcing pass, 21 December 2026",
        "",
        "No spec target was changed by this pass. Every finding below is a benchmark or a "
        "gap, graded by how it was checked (CLAUDE.md: high = primary source or API checked "
        "this session; med = review or search result; low = unverified).",
        "",
        "## Findings",
        "",
        "| id | requirement | conf | checked by | finding | limitation |",
        "|---|---|---|---|---|---|",
    ]
    for e in EVIDENCE:
        out.append(
            f"| `{e['id']}` | {e['requirement']} | {e['conf']} | {e['verified_via']} | "
            f"{e['finding']} (source: {e['source']}) | {e['limitation']} |"
        )
    out += [
        "",
        "## The distilled-water trap, measured",
        "",
        f"A polyacrylate-bentonite composite absorbed {KALALEH_WATER_G_PER_G} g/g in water. "
        "Uptake in salt solution, as a fraction of that:",
        "",
        "| salt | 0.9% | 0.09% | 0.009% |",
        "|---|---:|---:|---:|",
    ]
    for salt, row in KALALEH_SALT_G_PER_G.items():
        cells = " | ".join(f"{salt_retention_ratio(salt, c) * 100:.1f}% ({v} g/g)" for c, v in row.items())
        out.append(f"| {salt} | {cells} |")
    lo, hi = POLYACRYLATE_BACKBONE_PCT_PER_6_MONTHS
    out += [
        "",
        f"0.9% NaCl cuts uptake about {1 / salt_retention_ratio('NaCl', '0.9%'):.0f}x. "
        "One composite, an arXiv preprint, not alginate: the direction is confirmed, the size "
        "for alginate is not.",
        "",
        "## Polyacrylate end-of-life",
        "",
        f"Backbone degradation {lo}-{hi} % per 6 months (Wilske et al. 2014). "
        f"Extrapolated to 2 years that is about {extrapolated_two_year_pct():.2f} % against "
        f"EN 17033's 90 % criterion for mulch films; {EXTRAPOLATION_NOTE}.",
        "",
        "## NOT FOUND",
        "",
        "| item | what was tried | next step |",
        "|---|---|---|",
    ]
    for nf in NOT_FOUND:
        out.append(f"| `{nf['item']}` | {nf['tried']} | {nf['next_step']} |")
    out += [
        "",
        "## UniProt accessions (A. vinelandii)",
        "",
        "| gene | accession | length |",
        "|---|---|---:|",
    ]
    for name, (acc, length) in ACCESSIONS.items():
        out.append(f"| {name} | {acc} | {length} |")
    out += ["", ACCESSIONS_NOTE, ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    ap = argparse.ArgumentParser(description="Write the sourcing-pass report.")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown())
    print(f"written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
