# Stage 1 screen: succulent_gel_pad

**Use:** slow-release water-and-nutrient gel pad placed on the soil of an indoor succulent pot (10 cm pot), replacing routine watering and feeding with one pad every 2-4 weeks

> Every property value on file is empty on purpose (CLAUDE.md: a missing number you can see is safe). Expect `unknown`, never a pass. All derived inputs are `conf: low`.

## Screen

| material | process | cost to run /10 | passed | failed | unknown | cannot evaluate | verdict | evidence |
|---|---|---:|---:|---:|---:|---:|---|---|
| calcium alginate | calcium alginate ionic gelation | 3.5 | 0/5 | 0 | 4 | 1 | candidate | unknown_feasible |
| agar | agar thermal gelation | 5.5 | 0/5 | 0 | 4 | 1 | candidate | unknown_feasible |
| starch gel | starch gelatinisation | 5.5 | 0/5 | 0 | 4 | 1 | candidate | unknown_feasible |
| crosslinked cellulose derivative | cellulose derivative crosslinking | 6.5 | 0/5 | 0 | 4 | 1 | candidate | unknown_feasible |
| polyvinyl alcohol (freeze-thaw) | PVA freeze-thaw | 4.5 | 0/5 | 0 | 4 | 1 | candidate | unknown_feasible |
| polyacrylate water crystals *(comparator)* | polyacrylate chemical crosslinking | 6.5 | 0/5 | 0 | 4 | 1 | candidate | unknown_feasible |

## Requirements that cannot be evaluated

- `nutrient_solution_ec` (hard): CANNOT_EVALUATE. NOT SET. No source or value was supplied, so none is invented. User to supply.
- `mold_free_shelf_life` (soft): CANNOT_EVALUATE. NOT SET. No value supplied, so none is invented.
- `cost_per_pad` (soft): CANNOT_EVALUATE. NOT SET. No value or currency supplied, so none is invented.

## Release shape

Delivered water = 56 mL over 28 days; window 2.0-3.0 mL/day.

- Fickian: day-1 release 10.58 mL; falls under the ceiling at day 3.11 and under the demand at day 7.00; in window 3.89 days = 13.9% of its life.
- Zero-order: in window 28.0 days = 100.0% of its life.

*conf: low. The square-root law is an early-time idealisation, not a prediction.*

## Incumbent check

Manual watering (42 mL every 21 days) averages 2.00 mL/day, inside the 2.0-3.0 mL/day window. But it arrives as one pulse followed by a dry spell (soak-and-dry), and succulents are normally watered that way (conf: low). A window defined only on AVERAGE rate cannot tell a damp-all-the-time pad from a soak-and-dry routine.

Candidate back-edge to Stage 0: how long the soil is allowed to stay wet (soil dry-down) (value: not set).
