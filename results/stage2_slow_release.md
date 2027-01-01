# Stage 2: slowing nutrient release (idealised simulation, conf: low)

Starting point: K+ in Ca-alginate beads, D = 5.02e-06 cm2/s (Gels 2022, `conf: high` for beads in stirred water). In the 1.59 cm disc about 90% leaves from one face in 5.0 days, against a 28-day target.

This is an idealised slab: constant D, perfect sink or skin, no soil, no swelling, a diffusible nutrient. It sizes levers; it does not predict a pad. It says nothing about water delivery.

| lever | required to last 28 days | shape exponent | evidence |
|---|---|---|---|
| thicker disc | 3.8 cm thick (2.4x the Stage 2 disc) | 0.50 | none needed: release time scaling with thickness squared is textbook diffusion |
| bind the nutrient in the gel | retardation factor 5.7 (nutrient held ~5.7x more than it is free) | 0.50 | not found: no source on binding of K+ or NO3- to Ca-alginate was read |
| denser gel (lower D) | D about 8.88e-07 cm2/s (5.7x lower than the sourced bead value) | 0.50 | not found: no primary source read on how alginate or calcium concentration changes ION diffusivity (the Gels 2022 table does not say which concentration its D belongs to) |
| skin only | skin permeability about 1.8e-06 cm/s | 0.80 | idea only (conf: low): a coating or denser outer layer; no alginate-skin permeability was found |
| sparingly soluble depot | loaded about 11.6x its saturation concentration in the gel water | 0.50 | a struvite depot in a hydrogel gave about 6-7 days of phosphate release (abstract; not alginate, acidic medium), so the idea works at week scale, not shown at 28 days |
| depot behind a skin (one slab) | depot 5x saturation (chosen, not derived) behind a skin of about 5.7e-06 cm/s over the whole disc | 0.81 | the coated-granule idea applied to the whole disc; no source applies it at this scale |
| small coated depots dispersed in the gel | granule size and coating chosen so each depot empties at constant rate over about 29 days; the gel adds a lag and tail of a few days | 1.22 | the coated-granule mechanism (lag, constant release, decay) from a review (conf: med); a biodegradable coating for a Ca-alginate pad was not found |

Shape exponent: 0.5 is front-loaded diffusion, 1.0 is constant (zero-order) release. The dispersed depots read above 1 because of the start-up lag while the gel fills; read it as zero-order after the lag.

## Result

Only **small coated depots dispersed in the gel** fix both the speed and the shape. The others reach 28 days but leave the release front-loaded. A depot behind a skin over the whole disc does not get there either: its Biot number is 1.8, so the gel resists as much as the skin (see `slab_depot_limit()`).

## Stacked pads do not relieve this

Five sealed pads cut from the same volume are 0.32 cm thick each and would empty in about 0.20 days, against the 4 days each must last: about 20x too fast. the same total volume cut into thin pads makes each pad release faster, so a stack does not relieve the speed problem; it needs the same levers, harder (conf: low)

## What this does not show

- The nutrient demand is not in the spec (the nutrient EC target is null), so the dose and the actual release rate are unsized; the simulation is dimensionless.
- No source was found for the skin permeability or the binding that these levers would need.
- Coated depots are proven as fertiliser granules, not for a biodegradable Ca-alginate pad.

