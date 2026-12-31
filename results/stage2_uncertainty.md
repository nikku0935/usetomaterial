# Stage 2 uncertainty sweep (every input range conf: low)

These ranges are exploration bounds chosen for the sweep, not findings; every one is conf: low. Samples: 20000, seed 0.

## Ranges explored

| input | design | low | high | unit |
|---|---|---|---|---|
| demand | 2.0 | 1.0 | 4.0 | mL/day |
| efficiency | 0.7 | 0.4 | 0.9 | fraction |
| ceiling_factor | 1.5 | 1.25 | 3.0 | x demand |
| n | 0.5 | 0.43 | 0.6 | exponent |
| duration_days | 28.0 | 14.0 | 56.0 | days |

## One result that is arithmetic, not a guess

A diffusion-controlled layer (n = 0.5) sized to demand spends at most 25% of its life inside the release window, whatever the ceiling factor c: the fraction is (1/4)(1 - 1/c^2), 13.9% at c = 1.5. It does not depend on demand, duration or efficiency when the pad is sized to demand.

conf: high; derivation: arithmetic on the Stage 2 power-law model, verified numerically against release.time_in_window; not a measurement of any pad.

## Fraction of the 28 target days inside the window

| pad | median | p10 | p90 | never in window | at least 25% | at least 50% |
|---|---|---|---|---|---|---|
| Fickian n=0.5 | 0.088 | 0.026 | 0.336 | 0.00 | 0.16 | 0.03 |
| power law, n varies | 0.086 | 0.024 | 0.346 | 0.00 | 0.17 | 0.04 |
| zero-order | 0.000 | 0.000 | 0.841 | 0.80 | 0.20 | 0.20 |

A zero-order pad is in the window only if its constant rate happens to fall between the true demand and the true ceiling, so it is all-or-nothing: 20% of draws.

## One input at a time (Fickian, others at design)

| input | at low | at high | swing |
|---|---|---|---|
| demand | 0.556 | 0.035 | 0.521 |
| duration_days | 0.278 | 0.069 | 0.208 |
| efficiency | 0.045 | 0.230 | 0.184 |
| ceiling_factor | 0.090 | 0.222 | 0.132 |
| n | 0.116 | 0.178 | 0.062 |

## What to measure first

In order of swing above. The top inputs move the answer most; they are the ones to replace with a measured value before anything else (guide Stage 2, wet-lab section). The ranges themselves stay conf: low until then.
