# Stacked sequential pads: scored against the Stage 0 window

Window: 2.0 to 3.0 mL/day delivered. Every input is a Stage 0 placeholder (conf: low). Layers are consumed one after another, bottom first.

| design | layer release | loaded mL | avg delivered mL/day | vs ceiling | in window | longest above ceiling (d) | longest below demand (d) |
|---|---|---:|---:|---:|---:|---:|---:|
| YOUR DESIGN: 5 pads x 4 days x 40 mL, read as loaded | fickian | 200.0 | 7.00 | 2.33x | 0.0% | 4.00 | 0.00 |
| YOUR DESIGN: 5 pads x 4 days x 40 mL, read as loaded | zero_order | 200.0 | 7.00 | 2.33x | 0.0% | 4.00 | 0.00 |
| YOUR DESIGN: 40 mL read as delivered | fickian | 285.7 | 10.00 | 3.33x | 0.0% | 4.00 | 0.00 |
| YOUR DESIGN: 40 mL read as delivered | zero_order | 285.7 | 10.00 | 3.33x | 0.0% | 4.00 | 0.00 |
| fitted to the window: 5 pads x 4 days x 14.3 mL | fickian | 71.4 | 2.50 | 0.83x | 21.7% | 0.69 | 2.44 |
| fitted to the window: 5 pads x 4 days x 14.3 mL | zero_order | 71.4 | 2.50 | 0.83x | 100.0% | 0.00 | 0.00 |
| fitted to the window: 7 pads x 4 days x 14.3 mL | fickian | 100.0 | 2.50 | 0.83x | 21.7% | 0.69 | 2.44 |
| fitted to the window: 7 pads x 4 days x 14.3 mL | zero_order | 100.0 | 2.50 | 0.83x | 100.0% | 0.00 | 0.00 |
| fitted, ONE 20-day pad (same average, for comparison) | fickian | 71.4 | 2.50 | 0.83x | 21.7% | 3.47 | 12.19 |

## What this says

- **Your numbers do not fit the current window.** 5 x 40 mL loaded delivers 7.0 mL/day on average, 2.33x the 3 mL/day ceiling. Implied plant demand (the demand for which it would fit the window): 4.67 to 7.0 mL/day, against the 2 mL/day placeholder. That demand has no source: measure it.
- **Centring, not stacking, raises the Fickian in-window fraction.** Compare the fitted 5-pad row with the fitted single 20-day pad: the same fraction.
- **Stacking does bound each excursion** to one layer, and gives a sawtooth that may resemble repeated small waterings. That is a hypothesis, not a measured benefit.

## Risks

- layers must release ONE AT A TIME: without a separator between pads, water will migrate from the wet upper layers into the drier lower one and the sequencing is lost
- each separator is itself a material that must pass non_toxic_indoor and end_of_life
- the sawtooth resembling repeated small waterings (closer to soak-and-dry) is a hypothesis (conf: low), not a measured benefit
