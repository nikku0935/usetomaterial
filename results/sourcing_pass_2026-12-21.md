# Sourcing pass, 21 December 2026

No spec target was changed by this pass. Every finding below is a benchmark or a gap, graded by how it was checked (CLAUDE.md: high = primary source or API checked this session; med = review or search result; low = unverified).

## Findings

| id | requirement | conf | checked by | finding | limitation |
|---|---|---|---|---|---|
| `iowa_wet_dry` | release_rate (and the candidate Stage 0 soil dry-down requirement) | high | page_read | Iowa State Extension: "Setting up a wet-dry cycle where the soil is completely wetted and then allowed to completely dry out" is "the best way to avoid root rot in succulents"; "Root rot typically develops from too much water in the soil." The page gives no number of days and no amount of water. (source: https://yardandgarden.extension.iastate.edu/how-to/common-problems-and-issues-succulents) | qualitative only. It supports the soak-and-dry concern. It does NOT supply the 1.5x rot-safe factor or any rate. |
| `ufifas_ec_thresholds` | nutrient_solution_ec | high | page_read | UF/IFAS CIR 1092 (SS117): irrigation water is elevated at "usually greater than 1.5 to 2.0 deciSiemens per meter"; if EC is greater than 2.0 dS/m, water "must usually be mixed with another water source having lower EC, or not used for irrigation"; "Using water with an EC less than 2.0 deciSiemens per meter is recommended." Table 5 (container media), Bedding and Pot Plants: Low <0.8, Acceptable 0.8 to 2.0, Optimum 2.0 to 3.5, High 3.5 to 5.0, Very High >5.0 dS/m. (source: https://edis.ifas.ufl.edu/publication/SS117) | general irrigation and bedding/pot-plant benchmarks, NOT succulent-specific, and not a sourced limit for a gel pad's released solution. The spec target stays null. |
| `hooks_niu_sedum_salinity` | nutrient_solution_ec | med | page_read | Hooks & Niu 2019, Horticulturae 5(2):36: Sedum 'Angelina', 'Autumn Joy', 'Blue Spruce' in Metro Mix 360, irrigation solution EC 1.5 (control), 5.0 and 10.0 mS/cm with NaCl added; leachate EC averaged 2.7, 7.3 and 12.8 mS/cm. Relative total dry weight at EC 5 / EC 10: 38.4 / 19.8 % (Angelina), 53.4 / 15.4 % (Autumn Joy), 44.1 / 19.9 % (Blue Spruce). (source: https://www.mdpi.com/2311-7524/5/2/36) | figures came through a page summariser, not from my own reading of the tables: verify against the paper. Three Sedum cultivars, NaCl-driven salinity not fertiliser. Growth was already cut at EC 5, so this is a damage benchmark, not a safe limit. |
| `kalaleh_salt_swelling` | water_payload (capacity) and Stage 1 Trap 1 | high | page_read | Kalaleh, Tally, Atassi (arXiv:1311.6445): a polyacrylate-bentonite composite absorbed 1002 g/g in water but 77 g/g in 0.9% NaCl (about 13x less), 30 g/g in 0.9% CaCl2 and 6 g/g in 0.9% AlCl3. Uptake rose as concentration fell (NaCl: 77, 200, 516 g/g at 0.9, 0.09, 0.009%). (source: https://arxiv.org/abs/1311.6445) | one polyacrylate composite, arXiv preprint. Alginate in a fertiliser solution was NOT measured by anything found. The direction is confirmed; the size for alginate is not. |
| `wilske_polyacrylate_biodegradation` | end_of_life | high | api | Wilske et al. 2014: one acrylate-based SAP in four agricultural soils; mean degradation after 24 weeks 0.45 % (loamy sand) to 0.82 % (loam); the polyacrylate main chain degraded, if at all, at 0.12-0.24 % per 6 months. (source: https://pubmed.ncbi.nlm.nih.gov/24037296/) | one product. Supports polyacrylate as a poor end-of-life comparator; it does not define what 'pass' means for this pad. |
| `efsa_alginate_food_additive` | non_toxic_indoor | high | api | EFSA J 2017;15(11):e05049: no need for a numerical ADI and no safety concern at the refined exposure assessment for the reported uses as food additives. (source: https://pubmed.ncbi.nlm.nih.gov/32625343/ (doi:10.2903/j.efsa.2017.5049)) | this is about the polymer eaten as a FOOD additive at food-use levels. It says nothing about a finished garden pad (which carries fertiliser), about chewing, or about pets. non_toxic_indoor stays unevaluated. |
| `efsa_agar_food_additive` | non_toxic_indoor | high | api | EFSA 2016 (doi:10.2903/j.efsa.2016.4645): no need for a numerical ADI and no safety concern for the general population at the refined exposure assessment for the reported uses; 4,500 mg/person (64 mg/kg bw per day) tolerated in humans for 12 weeks. (source: https://doi.org/10.2903/j.efsa.2016.4645 (abstract fetched via Crossref)) | food additive at food-use levels, not a finished pad, not pets, not chewing. |
| `ritger_peppas_exponents` | release model shape (design/release.py) | med | api | A Europe PMC full-text table note (PMC7660939, a polyelectrolyte-film paper) states: n = 0.5 Fickian (diffusion-controlled); 0.5 < n < 1.0 anomalous; n = 1.0 non-Fickian, relaxation-controlled. The original is Ritger & Peppas 1987, J Control Release 5:23-36 (doi:10.1016/0168-3659(87)90034-4, non-swellable devices) and 5:37-42 (doi:10.1016/0168-3659(87)90035-6, swellable devices); both confirmed via Crossref. (source: https://www.ebi.ac.uk/europepmc/webservices/rest/PMC7660939/fullTextXML) | secondary source for the exponents. Geometry-specific values (0.45 cylinder, 0.43 sphere) conflict across sources and were NOT confirmed. Read Part II for swellable gels. |
| `alge_block_patterns` | Stage 3 pathway and Stage 4 arms | med | search_summary | Search results agree that AlgE4 almost exclusively makes alternating MG blocks, whereas AlgE1, AlgE2, AlgE5 and AlgE6 make G-blocks (AlgE6 can also convert MG blocks to G-blocks); AlgE7 is a bifunctional epimerase/lyase. Sources disagree on G-block length ordering. (source: https://pmc.ncbi.nlm.nih.gov/articles/PMC103533 and others returned by the search, none read individually) | search summary only. AlgE4 is therefore probably the WRONG lever if the pad wants G-blocks. Read the original papers before choosing an epimerase. |
| `en17033_iso17556` | end_of_life | med | search_summary | A 2018 University of Tennessee factsheet summarises EN 17033 as >= 90% conversion of carbon to CO2 within 2 years at ambient soil conditions, tested by ISO 17556 (reconfirmed 2024). (source: https://biodegradablemulch.tennessee.edu/wp-content/uploads/sites/214/2020/12/EU-regs-factsheet.pdf) | EN 17033 is for MULCH FILMS, not gel pads, and the current edition was not checked. It is a model for what 'pass' could mean, not a defined requirement for this pad. |

## The distilled-water trap, measured

A polyacrylate-bentonite composite absorbed 1002 g/g in water. Uptake in salt solution, as a fraction of that:

| salt | 0.9% | 0.09% | 0.009% |
|---|---:|---:|---:|
| NaCl | 7.7% (77 g/g) | 20.0% (200 g/g) | 51.5% (516 g/g) |
| CaCl2 | 3.0% (30 g/g) | 8.4% (84 g/g) | 32.5% (326 g/g) |
| AlCl3 | 0.6% (6 g/g) | 1.4% (14 g/g) | 11.4% (114 g/g) |

0.9% NaCl cuts uptake about 13x. One composite, an arXiv preprint, not alginate: the direction is confirmed, the size for alginate is not.

## Polyacrylate end-of-life

Backbone degradation 0.12-0.24 % per 6 months (Wilske et al. 2014). Extrapolated to 2 years that is about 0.96 % against EN 17033's 90 % criterion for mulch films; the two-year figure is our own extrapolation (x4 half-years), not a number the authors report.

## NOT FOUND

| item | what was tried | next step |
|---|---|---|
| `plant_demand_ml_per_day` | searched for measured pot water use of Echeveria, Sedum, Kalanchoe; found only CAM background and a gravimetric-lysimeter METHOD paper using non-succulent ornamentals | measure it: weigh an unwatered succulent pot daily (Stage 5 bench test) |
| `ceiling_factors` | searched extension sources on succulent watering; they are qualitative (wet-dry cycle) and give no rate or multiple of demand | no source expected; treat 3.0x and 1.5x as design assumptions and test them with plants |
| `succulent_ec_limit` | found general irrigation/pot-plant EC benchmarks (UF/IFAS) and Sedum salinity damage data (Hooks & Niu); no succulent-specific safe limit for a released nutrient solution | search Crassulaceae salinity tolerance for a safe threshold before setting the target |
| `alginate_in_fertiliser_solution` | found polyacrylate-composite salt data; nothing for calcium alginate in a fertiliser solution | measure it in the bench test, or search alginate swelling in mixed-ion solutions |
| `finished_pad_toxicity` | found food-additive safety opinions for alginate and agar only | supplier safety data sheets for the actual pad, including the fertiliser; a standard for consumer products |
| `shelf_life_and_cost` | not searched in this pass | supplier datasheets and prices for the chosen alginate or agar |
| `ritger_peppas_geometry_values` | sources disagree on 0.45 (cylinder), 0.43 (sphere) and the Case II values | read Ritger & Peppas 1987 Part I and II (doi:10.1016/0168-3659(87)90034-4, ...90035-6) |

## UniProt accessions (A. vinelandii)

| gene | accession | length |
|---|---|---:|
| alg8 | P94199 | 492 |
| alg44 | P94200 | 389 |
| algG | P70805 | 525 |
| algE1 | Q44494 | 1403 |
| algE2 | Q44495 | 997 |
| algE3 | Q44496 | 1839 |
| algE4 | Q44493 | 553 |
| algE5 | Q44492 | 997 |
| algE6 | Q9ZFH0 | 874 |
| algE7 | Q9ZFG9 | 856 |

all Azotobacter vinelandii, all reviewed, fetched from the UniProt REST API on 2026-12-21; organism, length and name must be re-checked by the Stage 3 verification script
