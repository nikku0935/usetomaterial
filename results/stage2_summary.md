# Stage 2 summary: invert the requirement

Every number here inherits conf: low from the Stage 0 placeholders unless it says otherwise.

## What binds

- **Binding constraint: RELEASE_SHAPE.** A diffusion-controlled pad spends 13.9% of its life inside the 2-3 mL/day window (gap factor 7.2x). Cause: diffusion-controlled release is front-loaded: it breaches the rot-safe ceiling early and falls below the plant's demand later.
- Capacity is not the problem: an 8 cm disc holding 80 mL is about 1.59 cm thick (not judged; no thickness budget).
- Nutrient EC: **CANNOT_EVALUATE** (the spec target is null; nothing is invented).

## Design target (user decision, 2026-12-29)

**80 mL stays the design target.** The window-centred figure, 100 mL, is informational only. At 80 mL the design point sits on the lower edge of the window: starve margin 0%, ceiling margin 50%, and a 25% drop in usable efficiency delivers 1.5 mL/day and starves the plant.

## Stacked sequential pads (user proposal)

5 pads x 4 days x 40 mL, read as loaded, delivers 7.0 mL/day on average, 2.33x the rot-safe ceiling. Implied plant demand for it to fit the window: 4.67 to 7.0 mL/day, against the 2 mL/day placeholder. Centring, not stacking, raises the Fickian in-window fraction; stacking bounds each excursion to one layer. Full scoring: results/stack_design.md.

## Gel-network window (ILLUSTRATIVE SCAFFOLD, not a finding)

On a dimensionless 0-1 crosslink scale, with an illustrative 'weeps' threshold swept from 0.20 to 0.50: workable under every judgement 0.50-0.80; under at least one 0.20-0.80. There is no crosslink data behind these numbers. A Flory-Rehner model was deliberately not built.

## Flux model: glucose to alginate

Yield at the assumed P/O ratio: 1.00 C-mol/C-mol; below the carbon limit: False. no biomass, no growth ATP, no maintenance: an UPPER BOUND for a cell that only makes alginate. So this model shows no stoichiometric ceiling; what it cannot see is where a real cell spends its carbon. Yield against the assumed P/O ratio: 0.25 -> 0.77, 0.5 -> 0.89, 1 -> 1.00, 2 -> 1.00.

Phase-1 lesson, reproduced: forcing flux through the oxidative ED branch with an irreversible transhydrogenase is infeasible, and phase-1 names NADPH. That is the cheapest patch, not the cause; making the transhydrogenase reversible needs no patch at all.

Gene annotations behind the reactions are unreviewed UniProt entries (conf: med), checked via the API.

## Routes that might close the release-shape gap

| route | biological | proven |
|---|---|---|
| rate-limiting skin or barrier | False | unproven |
| stacked sequential pads with separators | False | unproven |
| adjust the calcium dose | False | unproven |
| blend commercial alginates to a target composition | False | unproven |
| tune epimerase expression to set composition | True | unproven |
| delete or vary the extracellular epimerases | True | unproven |
| epimerise commercial alginate in vitro with a recombinant enzyme | True | unproven |
| buy seaweed alginate as the control | False | proven |

Is biology still justified? **UNDECIDED**: the Stage 5 bench test decides.
