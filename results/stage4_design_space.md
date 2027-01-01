# Stage 4: release architecture (calibrate before ranking; every number conf: low)

## Objective fidelity

The code scores release_t90_days, release_shape_exponent. It does not score water_delivery_window, nutrient_dose, toxicity_indoor, end_of_life, cost. So the objective is a placeholder and **no order package is produced**.

## Calibration gate

Status: **UNSCOREABLE**. Emits: **design_space**, not a ranking.

- fewer than 3 calibration points (have 0)
- no independent measured release curve for this system: the diffusivity is an input, not a validation of the disc

The screen itself discriminates: it passes 33% of the design-space cells (the gate rejects a filter above 90%).

## Candidate architectures (simulated; not ranked)

| architecture | t90 (days) | shape exponent |
|---|---|---|
| plain disc (baseline) | 5.0 | 0.50 |
| thicker disc | 28.0 | 0.50 |
| bind the nutrient in the gel | 28.0 | 0.50 |
| denser gel (lower D) | 28.0 | 0.50 |
| skin only | 28.2 | 0.80 |
| sparingly soluble depot | 28.2 | 0.50 |
| depot behind a skin (one slab) | 27.9 | 0.81 |
| small coated depots dispersed in the gel | 28.1 | 1.22 |
| stack of sealed pads | 0.2 | 0.50 |

Every lever was sized to reach 28 days, so the release times match by construction. What separates them is the shape exponent and the side effects, not the time.

## Design space: small coated depots dispersed in the gel

Passing = t90 between 22.4 and 33.6 days and exponent above 0.85.

| D multiplier | plain disc t90 (days) | depletion times that pass (days) |
|---|---|---|
| 0.25 | 19.8 | 10, 15, 20 |
| 0.5 | 9.9 | 20, 25, 30 |
| 1.0 | 5.0 | 25, 30, 35 |
| 2.0 | 2.5 | 25, 30, 35 |
| 4.0 | 1.2 | 25, 30, 35 |

Robustness to the unknown diffusivity: the plain disc's t90 moves 16x across the D range, the depot disc's 1.42x (26.6 to 37.7 days).

## Bench test that would calibrate it

Three arms: plain disc, depot disc, granule control. Nutrient or conductivity reaching the substrate water, daily, about five weeks, replicated. Supported if: the depot disc's t90 is longer than the plain disc's AND its shape exponent is higher, with replicates; this is the first independent calibration point.

## Side arm: AlgE1 block pattern

Status: **UNSCOREABLE** (fewer than 3 calibration points (have 2); pass rate not computed: calibrate before ranking). Emits a design space, not a ranking: no single substitution is recommended: the only calibrated position (307) is already tyrosine in AlgE1, and nothing else can be scored.

Protected residues (AlgE6 numbering, verified in AlgE1): Y149, D152, H154, E155, D178.

Deferred, not skipped:

- structure search: RCSB was not searched for AlgE1 entries
- mutant-in-coordinate-file check: needs a structure; a trap-mutant entry would mislead residue reads
- missing-structure fraction: AlgE1 has six modules; how much is in no structure is unknown
- metal zone from coordinates: the family is calcium dependent; compute the zone from coordinates, not a table
- language model: Evo 2 or similar only behind this gate, and only with a stated way to be wrong

