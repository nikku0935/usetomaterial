# Use-to-Material — the student guide

**From "I want a gel pad that waters and feeds my indoor succulents for
2–4 weeks" to a gene you could order, in six stages, on a laptop — with
the exact prompts to paste into Claude Code at each step.**

---

## Who this is for, and what you get

You are a biotechnology undergraduate with a laptop, a terminal and
about two weeks. You need no GPU, no cluster and no paid licence. At
the end you will have:

- a tool that turns **any** stated use into numbered requirements and
  then into candidate materials, a process, a polymer grade, a
  pathway and a strain;
- a defensible answer for a slow-release succulent gel pad;
- **a decisive experiment with its stop rule written both ways**;
- and a record of the places where the tool proved its own earlier
  answer wrong — which is the part that will get you a supervisor.

> **In the earlier fruit-foam project, version 1 of this tool reached a
> confident conclusion about the leading material and it was wrong by a
> factor of ten. It had 178 passing tests at the time.** This guide is
> built around why. (See *Where this guide came from*.)

**Companion documents.** The pitch is `docs/brief_use_to_material.md`.
The task-by-task build order is
`docs/superpowers/plans/2026-12-19-use-to-material.md`. This guide
explains *why* each stage exists, *how to tell whether yours works*,
and *what to type*.

---

## The one idea

The earlier fruit-foam version was a chain of fourteen links. Some
links **computed** a number; others **recorded** one.

**Every link that computed worked. Nearly every error came from a link
that recorded.**

| what broke in the fruit-foam project | what kind of link it was |
|---|---|
| PHA's best foam filed as 625 kg/m³ | recorded a value with no slot for *how* it was achieved |
| the headline gap quoted as 10.4× | recorded a requirement the spec itself flagged as a guess |
| five of eight literature mutations were other organisms' | recorded a fact without checking it against the sequence |
| a structure-model index read as a sequence index | recorded an assumed mapping between two tools |

And every win in that project came from being forced to produce a
number that could contradict itself: a melt-strength hypothesis refuted
by its own arithmetic; a comonomer window found by inverting a density
requirement; a model-based filter exposed as useless the moment it was
calibrated. The succulent pad is built to get the same kind of win: its
first one, a release-shape check, is in Stage 1.

> **A stored fact is a liability. A derived one is an asset.**

Everything below exists to move the chain from the first category into
the second.

---

## The chain in one picture

```
      ┌──────────────── PROVENANCE SPINE ──────────────────┐
      │  every fact carries: value · band · source ·       │
      │  how it was obtained · what it was checked against │
      └────────────────────────────────────────────────────┘

 0 FRAME → 1 SELECT → 2 INVERT → 3 LOCATE → 4 DESIGN → 5 COMMIT
                 ▲         │
                 └─────────┘  back-edge: the first contradiction
                              re-enters here, and usually does
```

| stage | what it does | why it sits there |
|---|---|---|
| **0 FRAME** | turn the use into numbered requirements **with bands**, and say what you are minimising | in the fruit-foam project the cost objective arrived at stage 3 and immediately changed the host and the comonomer |
| **1 SELECT** | choose a gel **and its process and medium together** | a capacity with no medium, or a gel with no process, is not a candidate |
| **2 INVERT** | requirement → release shape → gel network → polymer → enzyme → flux | where the arithmetic finds what actually binds. Make it longer, not shorter |
| **3 LOCATE** | pathway, genes, host — weighted by stage 0's objective | |
| **4 DESIGN** | choose the **release architecture**, **calibrating before ranking**; protein work is a side arm | note the order. Ranking first and finding afterwards that the filter passes almost everything is the failure this stage prevents |
| **5 COMMIT** | a decisive experiment, stop rule written **first** | |

---

## Accounts, keys and installs

Do this before day 1. Most of it is free and takes under an hour.

### Required

**1. Python 3.12+ and `uv`**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh     # macOS / Linux
# Windows PowerShell:
# powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Open a **new terminal** afterwards — the installer edits your shell
profile and the current session has not reloaded it.

**2. Claude Code** — see the
[quickstart](https://docs.claude.com/en/docs/claude-code/quickstart)
and [overview](https://docs.claude.com/en/docs/claude-code/overview).
Install, sign in, then `cd` into your project folder and run `claude`.

**3. Git** — [first-time setup](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup).
You will be making corrections and you will want the before and after.

### Free accounts you will need

**4. Hugging Face** — for the protein language model in Stage 4.

1. Sign up at [huggingface.co/join](https://huggingface.co/join).
2. Create a read token: profile → Settings → Access Tokens → New
   token → type **Read**.
   ([token docs](https://huggingface.co/docs/hub/security-tokens))
3. Put it in a file the repo ignores:

```bash
echo ".hf_token"   >> .gitignore
echo ".nvidia_key" >> .gitignore
printf '%s' 'hf_YOUR_TOKEN_HERE' > .hf_token
chmod 600 .hf_token
```

> **Never paste a key into a chat, a notebook or a commit.** Write it
> to a gitignored file and have your code read the file. Every script
> in this project does that, and none of them print the key.

The model you will use is
[`facebook/esm2_t33_650M_UR50D`](https://huggingface.co/facebook/esm2_t33_650M_UR50D)
— about 2.6 GB, downloads once, runs on CPU.

**5. NVIDIA Build (NIM)** — *optional*, and only if you want to run a
genomic language model (Evo 2) as an extension. The 7B model will not
fit on a laptop; the hosted API is the realistic route.

1. Sign up at [build.nvidia.com](https://build.nvidia.com/) with any
   email.
2. Find the model you want, open its page, click **Get API Key**.
3. `printf '%s' 'nvapi-YOUR_KEY' > .nvidia_key && chmod 600 .nvidia_key`

Free credits are limited. **You do not need this for the main chain.**

**6. Google Colab** — *optional*, free GPU if you want to run anything
heavier. [colab.research.google.com](https://colab.research.google.com/)

### No account needed

[UniProt](https://www.uniprot.org/), [RCSB PDB](https://www.rcsb.org/),
[AlphaFold DB](https://alphafold.ebi.ac.uk/),
[CAZy](https://www.cazy.org/Glycoside-Hydrolases.html),
[BRENDA](https://www.brenda-enzymes.org/) — all open APIs. Send a
plain descriptive `User-Agent` and **never put your email or any
personal detail in an API call**.

### Project setup

```bash
mkdir use-to-material && cd use-to-material
uv venv --python 3.12
source .venv/bin/activate            # Windows: .venv\Scripts\activate
uv pip install numpy scipy pandas pyyaml pytest requests
git init
```

**Verify:** `python -c "import numpy, scipy, pandas, yaml; print('ok')"`
prints `ok`, and `pytest --version` prints a version.

---

## How to use Claude Code with this guide

Each stage below has a **▶ Paste into Claude Code** block. Run
`claude` from the project root and paste the block as one message.

Four habits that make the difference between a tool and a mess:

1. **One stage per session.** Paste the block, let it finish, read the
   code, run the tests, commit. Then start the next.
2. **Read what it wrote before you run it.** You are the scientist;
   the model is the typist. If a number appears that you cannot trace
   to a source, that is exactly the failure this project is about.
3. **Ask it to justify any number it invented.** A good prompt to keep
   in your pocket: *"List every numeric constant you just wrote, and
   for each one say whether it came from a source I gave you, a source
   you looked up, or your own estimate. Mark the estimates `conf:
   low`."*
4. **Commit after every stage**, with a message that says what changed
   and why.

**The confidence rule, which you should put in your `CLAUDE.md`:**

```bash
cat > CLAUDE.md <<'MD'
# Project rules

Every numeric fact in this repository carries a `conf` label and a
`note` saying where it came from:

  high — checked this session against a primary source or an API
  med  — a review or search result, not primary
  low  — prior knowledge, UNVERIFIED. A hypothesis, not a finding.

Never write a bare number. A missing number I can see is safe; a
guessed number I cannot see is not.

Never store a performance value without the process that achieved it.
Never store a sequence position without checking it against the
sequence. A partial match is worse than no match and must abort.

Write the test before the code. When a later stage overturns an
earlier one, rewrite the old test and leave a comment saying what it
used to assert and why that changed.
MD
```

Claude Code reads `CLAUDE.md` automatically in every session. This one
file prevents most of the errors in this guide.

---

## Stage 0 — FRAME

**Files you will create:** `tools/use_to_material/spec.py`,
`tools/use_to_material/design/requirements_model.py`,
`tools/use_to_material/specs/succulent_gel_pad.yaml`

### What we are doing

Turning a sentence — "a gel pad that waters and feeds an indoor
succulent for 2–4 weeks" — into numbered requirements with units,
directions, bands and sources. And stating, first, **what you are
minimising.**

### How it is done today

The use stays a sentence. Materials get compared against adjectives
("slow-release", "gentle"), and the first hard number appears when
someone needs a figure for a slide.

The pad replaces manual watering every 2–3 weeks plus diluted liquid
fertiliser about monthly. The risk is the opposite of most plants:
**succulent roots rot if the soil stays wet**, so a pad that releases
too fast is worse than no pad. The release rate is a *window* with an
upper limit, not just a minimum.

Two numbers have to be derived, not typed in. In the first version of
this tool both were guesses labelled *"REPLACE with your own figure"*:

| requirement | v1 | v2 | where v2 comes from |
|---|---|---|---|
| water loaded per pad | 60 mL *(guess)* | **80 mL** | 2.0 mL/day × 28 days ÷ 0.70 usable efficiency |
| max release rate | 3 mL/day *(guess)* | **6 mL/day** ordinary, **3 mL/day** rot-safe | 3.0× plant demand for a normal houseplant, 1.5× for a succulent |

The guessed 3 mL/day turned out to be the rot-safe number all along,
and the guessed 60 mL covers only 21 days, not 28.
**Nobody could tell, because nobody had derived it.**

> **Every input above is `conf: low`.** The 2.0 mL/day demand, the 0.70
> efficiency and the 3.0× / 1.5× factors are assumptions with no source
> supplied. Replace them with measured values before trusting any
> verdict.

### How we do it

A spec is a YAML file that **refuses to load** unless every
requirement has `id, description, unit, direction, target, hard,
source, conf, note`. Then a separate module *derives* the hard numbers
from physical reasoning, so they can be argued with. A target can be
`null`: a visible gap is safe, an invented number is not.

Also decide the objective now. Here it is **how long the pad can leave
the plant alone safely** — the longest duration that still stays inside
the release window — not the cheapest pad. Say so.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md first and follow it.

Build Stage 0 of a "use to material" tool. Work test-first: write the
failing test, run it, then the code.

1. tools/use_to_material/spec.py
   - load_spec(name) reads tools/use_to_material/specs/<name>.yaml
   - VALIDATE and raise a clear error if the spec is missing any of:
     top level: use, form_factor, incumbent, requirements
     each requirement: id, description, unit, direction, target, hard,
                       source, conf, note
   - direction must be one of min/max/in; conf one of high/med/low
   - hard_requirements(spec) and candidate_requirements(spec) helpers
   - a target may be a literal, null (a visible gap, never guessed), or
     {derived: <name>} resolved from design/requirements_model.py
   The validation is the point: the tool must refuse to rank materials
   against an application that has not been turned into numbers.

2. tools/use_to_material/specs/succulent_gel_pad.yaml
   use: slow-release water-and-nutrient gel pad placed on the soil of
        an indoor succulent pot (10 cm pot), replacing routine watering
        and feeding with one pad every 2-4 weeks
   form_factor: flat disc pad that sits on the soil surface
   incumbent: manual watering every 2-3 weeks plus diluted liquid
              fertiliser about monthly
   7 requirements, 5 of them hard: water_payload, release_rate,
   nutrient_solution_ec, non_toxic_indoor, end_of_life, plus two soft
   ones: mold_free_shelf_life and cost_per_pad.
   - water_payload (mL per pad) and release_rate (mL/day, direction
     "in", a window) take their targets from the derived numbers in
     item 3, not from typed-in values.
   - nutrient_solution_ec: a maximum for the released nutrient solution
     so it cannot salt-burn roots.
   - non_toxic_indoor: safe around children and pets if touched or
     chewed.
   - end_of_life: breaks down in the soil with no persistent
     microplastic or polymer residue.
   Every target gets a source and a conf. Where I have not given you a
   source, write conf: low and say so in the note. Do not invent
   sources, and do not invent numbers for the nutrient or EC targets:
   leave them null.

3. tools/use_to_material/design/requirements_model.py
   DERIVE the two hard numbers instead of storing them:
   - water_payload(): a succulent in a 10 cm pot uses 2 mL/day
     (assumption); the pad must last 28 days; only 70% of the loaded
     water is usable by the plant (the rest is lost to evaporation or
     held in the gel) -> mL of water loaded per pad.
   - release_rate_ceiling(rot_safe=False): the pad must never deliver
     more than the plant can tolerate. Ordinary houseplant ceiling =
     3.0 x plant demand (mL/day). rot_safe=True uses 1.5 x for
     succulents, because constant moisture rots their roots.
   - release_window(): lower bound = plant demand, upper bound =
     release_rate_ceiling(rot_safe=True), and check that
     water_payload x efficiency / duration falls inside it.
   - sensitivity(): show how each answer moves if the plant demand,
     pad duration (14, 21 or 28 days) or usable-water efficiency
     changes by +/-25%.
   - summarise()
   Put the full arithmetic in the docstring so a reader can check it
   by hand (expected: 2 x 28 / 0.7 = 80 mL; ordinary ceiling 6 mL/day;
   rot-safe ceiling 3 mL/day). State in the docstring that v1 used
   60 mL per pad and 3 mL/day as GUESSES labelled "REPLACE with your own
   figure", and that the guessed 3 mL/day turns out to be the rot-safe
   number. Flag plant demand (2 mL/day) and efficiency (70%) as
   assumptions with conf: low, to be replaced with measured values.

Then write tests in tests/use_to_material/ that assert: a spec missing
a `source` field raises; water_payload is within 1% of 80.0; the
rot-safe release ceiling is exactly 0.5x the ordinary one. Run pytest
and show me the output.
```

### What the code does

```python
from tools.use_to_material.design import requirements_model as R
R.water_payload()                         # 80.0 mL
R.release_rate_ceiling(rot_safe=False)    # 6.0 mL/day
R.release_rate_ceiling(rot_safe=True)     # 3.0 mL/day
R.release_window()                        # {'lower': 2.0, 'upper': 3.0, ...}
R.sensitivity()
```

### How to verify your output

1. **Do the arithmetic by hand once.** 2.0 mL/day × 28 days = 56 mL
   used; ÷ 0.70 usable = 80 mL loaded. If your code disagrees, a unit
   or a factor is wrong.
2. **Change a premise and watch the answer move.** Drop the pad life
   from 28 to 14 days and the payload must fall to 40 mL. Keep the
   80 mL pad and it would deliver 4 mL/day, above the 3 mL/day
   ceiling. If nothing moves, the number is still stored, not derived.
3. **Try to load a spec with a missing `source`.** It must raise.
4. **Check the design point.** The pad is sized exactly to the plant's
   demand, so it sits on the *lower* edge of the release window with no
   margin for under-delivery. That is a finding. Do not hide it.

### What good looks like

```
use: slow-release water-and-nutrient gel pad placed on the soil of an
     indoor succulent pot (10 cm pot)
incumbent: manual watering every 2-3 weeks plus diluted liquid fertiliser
7 requirements, 5 hard: water_payload, release_rate,
nutrient_solution_ec, non_toxic_indoor, end_of_life
```

and a `summarise()` output like this (all inputs `conf: low`):

```
water_payload              = 80.0 mL
release ceiling, ordinary  = 6.0 mL/day
release ceiling, rot-safe  = 3.0 mL/day
release window             = 2.0 .. 3.0 mL/day (design rate 2.00, inside=True)
14 days: payload 40.0 mL; 80 mL pad would deliver 4.00 mL/day (EXCEEDS ceiling)
```

`nutrient_solution_ec`, `mold_free_shelf_life` and `cost_per_pad` are
`target: null` on purpose. No value was supplied, so none is invented.

### What failure looks like

| symptom | what went wrong |
|---|---|
| a requirement with no `source` loaded fine | validation is advisory; make it raise |
| the hard numbers are round guesses (60 mL, 3 mL/day) | they are guesses — the exact failure of v1 |
| changing the pad life changes nothing | still stored, not derived |
| the release rate has only a minimum | the pad can drown the plant; a succulent needs an upper limit too |
| a nutrient or EC number appears with no source | it was invented; it should be `null` |
| no objective stated | it will arrive at Stage 3 and silently change your host |
| `conf: high` everywhere | you have not been honest |

### Tutorials — Stage 0

| topic | link |
|---|---|
| Python, from scratch | [Software Carpentry](https://swcarpentry.github.io/python-novice-inflammation/) · [official tutorial](https://docs.python.org/3/tutorial/) |
| YAML and config validation | [PyYAML via the Python tutorial on dicts](https://docs.python.org/3/tutorial/datastructures.html) |
| Test-first development | [pytest: Get Started](https://docs.pytest.org/en/stable/getting-started.html) |

> The fruit-foam tutorials (cellular solids, ASTM D1621/D1622) were
> removed because they do not apply here. Hydrogel and
> controlled-release references for this use case have **not** been
> sourced yet; add them rather than guessing.

---

## Stage 1 — SELECT

**Files:** `tools/use_to_material/materials.py`,
`tools/use_to_material/match.py`,
`tools/use_to_material/choose.py`,
`tools/use_to_material/design/process.py`,
`tools/use_to_material/design/release.py`

> **Read the whole stage before writing any of it.** The three traps
> below were learned the hard way in the earlier fruit-foam project (see
> *Where this guide came from*). Here they are designed out in advance.
> **Nothing in this stage has been run yet**: every property value you
> file must come from a source you fetched, or stay `null`.

### What we are doing

Choosing a gel material **and the process that makes and loads it** at
the same time, because one without the other is not a candidate.

### How it is done today

A materials table lists the best reported water uptake (grams of water
per gram of polymer). No column for *what the water was*, *how the gel
was made*, or *what shape it was*.

### Trap 1: a capacity with no medium

A swelling or water-holding figure is only meaningful for the liquid it
was measured in. Superabsorbent gels hold far less in salty solutions than in
distilled water. **Measured example (sourcing pass, 21 December
2026):** a polyacrylate–bentonite composite absorbed **1002 g/g in
water but 77 g/g in 0.9% NaCl**, about 13× less, and 30 g/g in 0.9%
CaCl₂ (Kalaleh, Tally and Atassi, arXiv:1311.6445; one composite, a
preprint; `conf: high` for the numbers as read). **Alginate in a
fertiliser solution was not measured by anything found**: the
direction is confirmed, the size for alginate is not. This pad
carries fertiliser salts and sits on damp soil, so the figure that
matters is capacity **in a nutrient solution**, not in pure water.

A distilled-water record, filed with no medium, looks like a strong
candidate and is quietly the wrong number. **Nothing about it is
false. The table just has no column to check it against.**

Fix: every capacity or release record **must** name its medium, its
electrical conductivity (EC), its temperature, the process that made
the gel, and the time it was measured at. A record cannot be filed
without them.

### Trap 2: two numbers from two different gels

A release rate from a thin film in air (paper A) and a water capacity
from a bead in water (paper B), read as if they described one pad.
Release behaviour depends on geometry and thickness; capacity depends
on the medium. The fix is a `PAIRED_RECORDS` structure and a
`pair_or_refuse()` function: a release figure may only be used with the
geometry it was measured at, and otherwise the function **refuses**.

### Trap 3: the release model must pass the shape test

The simplest model of a gel releasing water by diffusion is **Fickian**:
the fraction released grows as the square root of time. Run the
arithmetic on this pad's own numbers (delivered water over 28 days is
2.0 mL/day × 28 = 56 mL):

```
released(t) = 56 × (t / 28)^0.5            mL
day-1 total = 56 / √28                     = 10.6 mL      (ceiling is 3 mL/day)
rate(t)     = 28 / √(28 t)                 mL/day
rate = 3 mL/day (the ceiling) at t = 28/9  = 3.1 days
rate = 2 mL/day (the demand)  at t = 28/4  = 7.0 days
```

A pad that releases purely by diffusion is **above the rot-safe
ceiling for the first 3.1 days and below the plant's demand after day
7.0**. It sits inside the 2–3 mL/day window for **3.9 of 28 days —
13.9% of its life.** What the plant needs is closer to **zero-order**
release (a constant rate), and a gel's own diffusion will not give you
that. This is an idealisation (the square-root law is an early-time
approximation, *conf: low*), but it is the right first check: **if your
release model cannot tell these two shapes apart, it cannot screen
anything.**

### The incumbent check

The EPS lesson, translated: **run your model on the thing that already
works.** Manual watering today is, say, 42 mL every 21 days. That is
2.0 mL/day on average, inside the window. But it arrives as one pulse,
followed by a dry spell, and succulents are normally watered that way
because their roots rot in soil that stays wet *(conf: low)*.

A steady 2–3 mL/day pad may keep the soil damp *all the time*, which is
not what manual watering does. **A window defined only on average rate
cannot tell a damp-all-the-time pad from a soak-and-dry routine.** If
your model accepts both, it cannot see the thing that matters most for
this plant. That is a candidate **back-edge to Stage 0**: a requirement
on how long the soil is allowed to stay wet. Do not invent its value.

### How we do it

A `PROCESSES` / `RECORDS` table where every capacity or release record
names its process, medium, EC, geometry, temperature and caveat, and a
record **cannot be filed without them**. Candidate materials to seed
(properties stay `null` until you fetch a source):

| material | how it gels (the process) | what you must record | worry to check *(conf: low)* |
|---|---|---|---|
| **calcium alginate** | ionic gelation with a calcium salt | alginate source and M/G ratio, Ca²⁺ dose, bead or disc, medium | gel strength depends on composition; may weaken in salty media |
| **agar** | heat to dissolve, then cool to set | concentration, heating temperature, medium | needs heat to make; thermal limits in use |
| **starch gel** | heat-gelatinise, then cool | starch source, concentration, ageing time | gels change over days as they age |
| **crosslinked cellulose derivative** | chemical or physical crosslinking | derivative, crosslinker, degree of substitution | the crosslinker may fail the end-of-life or non-toxic requirement |
| **polyvinyl alcohol (PVA)** | freeze–thaw cycles | concentration, number of cycles | how it breaks down in soil is unclear |
| *polyacrylate "water crystals" — the comparator* | chemical crosslinking | supplier grade, medium | one soil study found backbone degradation of 0.12–0.24% per 6 months (Wilske 2014, `conf: high`); one product |

`opex_score(route)` scores the cost to **run** each route out of 10
from heat, solvents, crosslinker, and batch versus continuous. Not
capital cost.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 1: materials and processes chosen TOGETHER, for the
succulent gel pad (spec: succulent_gel_pad).

1. tools/use_to_material/design/process.py
   A PROCESSES table and a RECORDS table. Every capacity or release
   record MUST carry: process name, medium (e.g. distilled water or
   nutrient solution), medium EC, temperature, geometry (bead, disc,
   film) with thickness, time of measurement, the basis (what paper or
   product it comes from), a caveat field, and a source. Make it
   impossible to file a record without a process or a medium -- raise
   if either key is missing.
   opex_score(route) scores cost to RUN out of 10 from heat, solvents,
   crosslinker and batch-vs-continuous. Not capital cost.

   Seed the MATERIALS and PROCESSES: calcium alginate (ionic gelation),
   agar (thermal gelation), starch gel, crosslinked cellulose
   derivative, PVA freeze-thaw, and polyacrylate water crystals as the
   COMPARATOR. Leave every property value null with conf: low unless
   you FETCH a primary source this session. Do not invent a number.

   In the module docstring, record this trap in full: a water capacity
   measured in distilled water and filed with no medium looks like a
   strong candidate and is the wrong number for a pad that carries
   fertiliser salts. Nothing about the record is false -- the table had
   no column for the medium.

2. tools/use_to_material/design/release.py
   Release-kinetics models, each returning delivered mL over time.
   - fickian(total_ml, duration_days): fraction = (t/T)^0.5
   - zero_order(total_ml, duration_days): constant rate
   - power_law(total_ml, duration_days, n): fraction = (t/T)^n
     (Korsmeyer-Peppas form; label n = 0.5 as the Fickian case)
   - rate(model, t) in mL/day
   - time_in_window(model, lower=2.0, upper=3.0, total_ml=56,
     duration_days=28) -> days and fraction of life inside the window,
     taking lower and upper from requirements_model.release_window()
   - sanity_check_incumbent(): manual watering of 42 mL every 21 days.
     Report its AVERAGE rate and whether it falls in the window, and
     state plainly that an average-rate window cannot distinguish a
     soak-and-dry routine from a constantly damp pad. Mark this as a
     candidate back-edge to Stage 0 and do NOT invent a value for it.
   - PAIRED_RECORDS and pair_or_refuse(release_record, capacity_record):
     a release figure may only be used with the geometry and thickness
     it was measured at; refuse when they differ, and refuse when the
     mediums differ.

3. tools/use_to_material/materials.py, match.py, choose.py
   Load a material library, check each material against each spec
   requirement, and print a table of pass/fail with an evidence grade
   (measured / unknown_feasible / unknown). A requirement whose target
   is null (nutrient_solution_ec, mold_free_shelf_life, cost_per_pad)
   must report CANNOT_EVALUATE, never pass. Allow "unknown" to pass as
   unknown_feasible only if the material is documented as forming a
   gel at all, even for another application -- but never silently.
   choose.py is a CLI: --spec, --out, --include-incumbent.

Tests to write: filing a record with no medium must raise;
time_in_window(fickian) must be 3.89 days (13.9%) within 1%, and
time_in_window(zero_order) must be 28 days; the first-day Fickian
release must be 10.58 mL within 1%; pair_or_refuse must refuse
mismatched geometry; a null target must return CANNOT_EVALUATE. Run
pytest and show me.
```

### How to verify your output

```bash
uv run python -m tools.use_to_material.choose --spec succulent_gel_pad \
    --out results/u2m_succulent_gel_pad.md --include-incumbent
uv run pytest tests/use_to_material/test_process.py tests/use_to_material/test_release.py -v
```

1. **Do the Fickian arithmetic by hand once.** 56 ÷ √28 = 10.6 mL on
   day 1. If your code disagrees, a unit or an exponent is wrong.
2. **Try to file a capacity with no medium.** It must raise.
3. **Run the incumbent check.** Manual watering must land at 2.0
   mL/day on average, and the output must say what an average cannot
   see.
4. **Expect mostly `unknown`.** You seeded no numbers, so most cells
   should read `unknown` or `CANNOT_EVALUATE`. A table full of confident
   pass marks means numbers were invented.

### What good looks like

The *shape* of the output, not the contents (the contents depend on
what you can source):

```
material                 hard reqs        evidence
calcium alginate         ? / 5 evaluated  unknown_feasible
agar                     ? / 5 evaluated  unknown_feasible
...
polyacrylate (comparator) end_of_life: see source   —
nutrient_solution_ec     CANNOT_EVALUATE (target is null)
```

### What failure looks like

| symptom | what went wrong |
|---|---|
| one material looks far better than the rest | check the **medium** behind its record — the distilled-water trap |
| your release model only has a Fickian curve | it cannot see the zero-order shape the plant needs |
| a release rate and a capacity from different papers | the paired-record bug; refuse or derate |
| the table is full of passes | numbers were invented, or `unknown` is passing silently |
| the incumbent check was skipped | you have not tested whether your model can see soak-and-dry |
| a null target passed | `CANNOT_EVALUATE` was swallowed; a missing number must stay visible |

### Tutorials — Stage 1

| topic | link |
|---|---|
| Polymer structure and properties, free and excellent | [PSLC Macrogalleria](https://pslc.ws/macrog/index.htm) |
| Arrays and tables | [NumPy beginners](https://numpy.org/doc/stable/user/absolute_beginners.html) · [pandas 10 minutes](https://pandas.pydata.org/docs/user_guide/10min.html) |
| Compostability standards | **AS 4736** (industrial) vs **AS 5810** (home) in Australia, **EN 13432** in the EU — [Standards Australia](https://www.standards.org.au/) |
| Hydrogel swelling and release kinetics | Ritger & Peppas 1987, *J Control Release* 5:23–36 ([doi:10.1016/0168-3659(87)90034-4](https://doi.org/10.1016/0168-3659(87)90034-4), non-swellable devices) and 5:37–42 ([doi:10.1016/0168-3659(87)90035-6](https://doi.org/10.1016/0168-3659(87)90035-6), **swellable devices: read this one for gels**), both confirmed via Crossref |

---

## Stage 2 — INVERT

**Files:** `tools/use_to_material/design/release.py` (extended),
`tools/use_to_material/design/gel_network.py`,
`tools/use_to_material/design/flux.py`,
`tools/use_to_material/design/gap.py`,
`tools/use_to_material/design/stack.py`

> Make this stage longer, not shorter. It is where a requirement turns
> into something you can point an experiment at. **Everything here is
> derived from the Stage 0 placeholders, so every number is `conf: low`
> until Stage 5 measures it.**

### What we are doing

Running the requirement *downwards*, step by step, until it becomes a
number about a molecule:

```
80 mL, delivered at 2–3 mL/day for 28 days
   → release must be close to zero-order, not diffusion (Fickian is in window 13.9% of the time)
   → something other than the gel's own diffusion must set the rate: a skin, a wick, or soil-driven transfer
   → the gel network needs enough crosslinks to hold the water, and few enough to let it out at 2 mL/day
   → for alginate, composition (the mannuronate/guluronate ratio) and calcium dose set the network
   → the enzyme that creates guluronate: mannuronan C5-epimerase
   → flux: sugar → GDP-mannuronate → polymer
```

### How it is done today

Backwards: make a gel, measure how it behaves, then ask whether the
plant tolerates it. That works, but it cannot tell you what to
*change*.

### Three things this stage will find, by arithmetic you can check

**1. The release shape is the problem, not the capacity.** Capacity is
easy: 80 mL of water at an assumed 95% water content is a pad of about
84 g (*conf: low*), and an 8 cm disc would be 80 ÷ (π × 4²) ≈ **1.6 cm
thick**. A gel that is 90–99% water is routine *(conf: low)*. The shape
is what fails: a diffusion-only pad is in the window for 3.9 of its 28
days (Stage 1).

**2. The Stage 0 design point has no margin.** Stage 0 sized the pad so
it delivers exactly the plant's demand, the **lower edge** of the
window. From the Stage 0 inputs: if usable-water efficiency is 25% lower than
assumed (0.525), an 80 mL pad delivers 80 × 0.525 ÷ 28 = 1.5 mL/day and
**starves** the plant. A pad centred in the window would be:

```
centred rate    = (2.0 + 3.0) / 2 = 2.5 mL/day
centred payload = 2.5 × 28 / 0.70 = 100 mL
```

At 100 mL the pad would deliver 2.5 mL/day with ±0.5 mL/day of room
either way. **User decision (29 December 2026): 80 mL stays the design
target.** The 100 mL figure is informational: it shows how little
margin 80 mL has, and it does not replace the target.

**3. One model-refused check, kept on purpose.** The nutrient limit
(`nutrient_solution_ec`) has `target: null`, so the tool **cannot
evaluate** it. `binding_constraint()` must return `CANNOT_EVALUATE` for
that branch, never a pass. A missing number you can see is safe.

> **Keep the failed derivation in the code.** The tempting argument is
> *"make the pad bigger and it lasts longer."* The arithmetic refuses
> it: capacity was never in doubt, and a bigger diffusion-driven pad is
> still front-loaded. If that argument is deleted, someone will make the
> pad bigger and be surprised.

### A proposed fix: stacked sequential pads

User proposal (29 December 2026): instead of one large disc, **stack
thin pads and consume them one after another**, for example 5 pads each
lasting 4 days at 10 mL/day (40 mL per pad), 20 days in total. Scoring it
with `design/stack.py` gives three results, all `conf: low`:

1. **The numbers do not fit the current window.** 5 × 40 mL loaded
   delivers 7.0 mL/day on average, 2.3× the 3 mL/day ceiling. It fits only
   if plant demand is **4.67 to 7.0 mL/day**, against the 2 mL/day
   placeholder, which has no source. Measure the demand before choosing.
2. **Centring, not stacking, raises the Fickian in-window fraction.** For
   a layer averaging *a* mL/day the fraction is (*a*/2)² × (1/2² − 1/3²),
   which does not depend on how long one layer lasts. Five fitted 4-day
   pads and one fitted 20-day pad both spend 21.7% in the window.
3. **Stacking does bound each excursion to one layer.** The longest stretch
   above the ceiling falls from 3.5 to 0.7 days and the longest stretch
   below the demand from 12.2 to 2.4 days. The sawtooth may resemble
   repeated small waterings, closer to soak-and-dry than a steady drip.
   That is a hypothesis, not a measured benefit.

**The key risk is sequencing.** Layers release one at a time only if a
separator stops water migrating from the wet upper pads into the drier
lower one, and each separator must itself pass `non_toxic_indoor` and
`end_of_life`.

### The window is the overlap of two one-sided conditions

Too few crosslinks and the gel cannot hold its water: it weeps and the
pad dumps water, breaching the rot ceiling. Too many and the water is
held too tightly to reach 2 mL/day: the plant starves. So the working
network sits in a **window between two failures**, and the edges are
judgement-dependent: where "weeps" begins is a threshold you choose.

So sweep that threshold across every value the data permits and report
the **range** of crosslink densities that work, not a single number. A
single position means you fixed the judgement and hid it.

> *A full Flory–Rehner swelling model was deliberately **not** built.
> It needs an interaction parameter and a crosslink density for your
> exact polymer in your exact medium, and fitting them would produce a
> curve with the look of a first-principles result and the content of a
> guess.* **Knowing which model not to build is a skill. Write down the
> refusal.**

### The flux model, and what it can and cannot say

A small stoichiometric model of glucose → the alginate precursor
(GDP-mannuronate) → polymer, solved as a linear program, asks one
question: **is there a stoichiometric ceiling below the carbon limit?**
Do not decide the answer in advance and do not store one. Build it,
solve it, and report what it shows. If it shows no ceiling, then any
strain programme aimed at "improve the yield" is aimed at nothing, and
what remains is where the carbon is *spent*, which the model cannot
see.

Check which central carbon pathway your host actually uses before you
write reactions. **Do not assume it.**

### The debugging lesson worth more than the model

If the LP is infeasible, a phase-1 diagnosis with slack variables will
name a metabolite. That metabolite is the **cheapest place to patch**
the infeasibility, **not the reaction that caused it**. In the earlier
project the real cause was a cofactor-balancing reaction modelled as
irreversible, which forced the model to make a cofactor with no way to
dispose of it.

> **Record this in the source.** A diagnostic that names the cheapest
> fix will be mistaken for one that names the cause, by you, in about
> three weeks.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 2: invert the requirement down to the molecule, for the
succulent gel pad.

1. Extend tools/use_to_material/design/release.py
   - centred_payload(): report the margins the 80 mL design target
     actually has, and for INFORMATION the pad that would sit at the
     MIDPOINT of the window: midpoint_rate x duration / efficiency =
     2.5 x 28 / 0.7 = 100 mL. The design target stays 80 mL (a user
     decision, recorded in the code); 100 mL replaces nothing.
   - binding_constraint(): decide which of RELEASE_SHAPE,
     WINDOW_MARGIN, CAPACITY or NUTRIENT_EC actually separates a
     workable pad from the Fickian one. Capacity is reported as the
     disc thickness for an 8 cm disc (no pass/fail: no thickness budget
     was given). NUTRIENT_EC must return CANNOT_EVALUATE because its
     target is null. Return the time-in-window fraction for the
     diffusion model.
   In the docstring, keep the REJECTED argument that "a bigger pad
   lasts longer" and why the arithmetic refuses it.

2. tools/use_to_material/design/gel_network.py
   - network_window(): the two one-sided conditions (holds its water
     without weeping; releases fast enough to meet demand) and their
     overlap
   - weep_sensitivity(): sweep the single judgement parameter (the
     threshold at which a gel counts as weeping) across every value the
     data permits and report the RANGE of workable crosslink densities,
     not a single number
   In the docstring, state that a Flory-Rehner swelling model was
   deliberately NOT built because it needs an interaction parameter and
   a crosslink density for the exact system and fitting them would look
   like a first-principles result and be a guess.

3. tools/use_to_material/design/flux.py
   A ~20-reaction core stoichiometric model of glucose -> GDP-mannuronate
   -> polymannuronate, solved with scipy.optimize.linprog
   (method="highs"). FIRST check which central carbon pathway the host
   uses and do not assume it. Include a REVERSIBLE transhydrogenase-type
   cofactor balance.
   - solve(), ceiling(), yield_curve()
   - report whether any stoichiometric ceiling exists below the carbon
     limit; do NOT pre-assert the answer
   IMPORTANT, put this in the docstring: if the LP is infeasible, a
   phase-1 diagnosis with slack variables names the CHEAPEST PLACE TO
   PATCH, NOT the reaction that caused the infeasibility. Check
   cofactor-balancing reactions for wrong reversibility before trusting
   the metabolite phase-1 names.

4. tools/use_to_material/design/gap.py
   GAPS: for the pad, the remaining gap, its factor, its ROOT CAUSE,
   and the routes that might close it -- each marked biological or not,
   and whether it closes the gap proven/unproven. Seed:
   - add a rate-limiting skin or barrier (NOT biological, unproven)
   - tune crosslinker dose (process, NOT biological, unproven)
   - blend commercial alginates to hit a target composition (NOT
     biological, unproven)
   - tune epimerase expression to set composition (biological, unproven)
   Do not invent a gap factor: compute it from release.time_in_window
   and mark every input conf: low.

5. tools/use_to_material/design/stack.py
   Score a STACK of identical sequential pads against the Stage 0
   window: evaluate(n_pads, pad_days, per_pad_ml, quantity_is, layer)
   and fit_to_window(n_pads, pad_days). Report the average delivered
   rate, the factor over the ceiling, the in-window fraction, the
   longest single stretch above the ceiling and below the demand, and
   the PLANT DEMAND the design would imply. Score both readings of
   'per_pad_ml' (water loaded, or water delivered) and both layer
   shapes (Fickian, zero-order). State the sequencing risk: layers
   release one at a time only if a separator stops water migrating
   from wet upper pads into the drier lower one.

Tests: time-in-window for the diffusion model must be 13.9% within 1%;
centred_payload must report 80 mL as the design target and 100 mL as
the informational figure; binding_constraint must return
RELEASE_SHAPE and must return CANNOT_EVALUATE for the nutrient branch;
weep_sensitivity must return a RANGE (min < max); the flux module must
close its carbon balance; the flux docstring must contain the phase-1
lesson. Run pytest and show me.
```

### How to verify your output

```bash
uv run pytest tests/use_to_material/test_release.py tests/use_to_material/test_gel_network.py \
       tests/use_to_material/test_flux.py -v
```

1. **Recompute the window numbers by hand.** 3.1 days to fall under
   the ceiling, 7.0 days to fall under the demand, 13.9% of 28.
2. **Check the margins.** 2.5 × 28 ÷ 0.70 = 100 mL would be centred; the
   80 mL target has 0% margin before starving and 50% before the ceiling.
3. **The crosslink result must be a range, not a number.**
4. **`binding_constraint` must return `RELEASE_SHAPE`.** If it returns
   `CAPACITY`, you are testing a variable that ordinary gels already
   satisfy.
5. **The flux output must balance carbon.** If it does not, you have a
   stoichiometry error.

### What good looks like

```python
binding_constraint()
# binding_constraint 'RELEASE_SHAPE' · time_in_window_fraction 0.139
# nutrient_ec 'CANNOT_EVALUATE' (target is null)
# capacity: 8 cm disc must be ~1.6 cm thick (no pass/fail)

centred_payload()
# design target 80 mL (user decision) · centred figure 100 mL (informational)
```

### What failure looks like

| symptom | what went wrong |
|---|---|
| the binding constraint is capacity | ordinary gels already hold this much water; you are measuring something settled |
| the margin at 80 mL was never reported | the design point sits on the lower edge of the window; say so, even though the target stays 80 mL |
| `NUTRIENT_EC` returned a pass | a null target was swallowed; it must be `CANNOT_EVALUATE` |
| the LP is infeasible everywhere | check cofactor-balance reversibility before trusting phase-1 |
| phase-1 named a metabolite and you fixed that | it named the cheapest patch, not the cause |
| you built a Flory–Rehner fit | you fitted unpublished parameters and made a guess look rigorous |
| the failed "bigger pad" argument was deleted | someone will make the pad bigger and be surprised |

### Doing this stage in the wet lab

Each part of Stage 2 has a bench version that measures the number the
model had to guess. Cheapest and most decisive first:

1. **Release curves.** Cast Ca-alginate discs from commercial alginate
   (external or internal gelation), load with water and fertiliser,
   weigh daily on a succulent-style substrate. Plot cumulative release
   against √t (straight = Fickian) and against t (straight =
   zero-order); fit the Ritger–Peppas exponent. Compare day-1 release
   and time in window with the model. Replicates and an uncovered
   water-only disc as the evaporation control.
2. **Swelling in fertiliser.** Dry-weigh gel, soak in distilled water
   and in the real fertiliser at the real EC, weigh to constant mass,
   across a few calcium doses. Record weeping under a fixed light
   load. This replaces the dimensionless gel-network scaffold with
   measured limits.
3. **Stack test.** Five pads with candidate separators and a tracer in
   the upper pads; after one pad-period, check whether the tracer
   reached the lower pads. Pass means each pad delivers its own share
   on schedule.
4. **Plant pilot.** A few succulents on pads against hand-watered
   controls for four weeks: weight, firmness, roots, substrate EC.
   This replaces the unsourced plant demand, and everything depends on
   it, so start it first.
5. **Flux experiments, only if the engineered route survives.**
   Cultivate *A. vinelandii* on defined glucose, measure alginate per
   gram of glucose against the model's upper bound, and run a
   ¹³C-labelled glucose experiment for the real split between routes.

Every measurement enters the spec with `conf: high` and a `note`
naming the protocol, because CLAUDE.md forbids a performance value
without its process. When a result overturns a Stage 2 assumption,
rewrite the old test and say what it used to assert.

**The release simulation waits for this bench data.** The Stage 2
model is a closed-form calculation, which is enough to find the gap.
A simulation (diffusion plus swelling) needs measured diffusion
coefficients and swelling for this gel, so it belongs after step 1 and
2, not before.

### Two desk checks done before the bench

**Sourced diffusion inputs** (`design/transport.py`,
`results/stage2_transport.md`). Gels 2022 (full text read) measured
K⁺ and NO₃⁻ leaving Ca-alginate beads into stirred deionised water:
about 5.0 and 7.1 × 10⁻⁶ cm²/s, roughly a quarter to a third of free
water (`conf: high` for the paper's values, for beads, not a pad). Put
into the 1.6 cm disc, **most of a diffusible nutrient leaves in days,
not weeks**: about 5 days to release 90% from one face, and about 5.7×
to 8× slower diffusion would be needed to last 28 days (`conf: low`,
an order-of-magnitude check; it says nothing about water delivery).
The two sources on guluronic acid and diffusion **do not agree** and
one is confounded, so no direction is claimed.

**Uncertainty sweep** (`design/uncertainty.py`,
`results/stage2_uncertainty.md`). Every Stage 0 placeholder was moved
across a range (all ranges `conf: low`, exploration only). One result
is arithmetic, not a guess: a diffusion-controlled layer sized to
demand spends at most 25% of its life in the window,
(1/4)(1 − 1/c²), whatever the demand, duration or efficiency. Across
the sweep the plant demand moves the answer most, which is why the
plant pilot comes first in the list above.

### The speed problem and what slows it (`design/slow_release.py`)

The sourced diffusivity says a 1.6 cm disc empties a diffusible nutrient in about 5 days. A small
finite-volume simulation of an idealised slab (validated against the Crank series, a tight skin's
first-order release, the scaling laws and the Higuchi law before use; `conf: low`) sizes seven levers
to reach 28 days. **Thickness, binding and a denser gel** need roughly a 2.4× thicker disc or a
5.7× slower gel and leave the release front-loaded. **A skin** or **a sparingly soluble depot**
alone fix the speed but not the shape. **A depot behind a skin over the whole disc fails**: its Biot
number is about 1.8, and a derivation shows lasting 28 days and being zero-order cannot both hold at
disc scale. **Small coated depots dispersed through the gel** fix both: the architecture of a coated
fertiliser granule, with the gel adding a lag and tail of a few days. It is proven for granules (a
review, `conf: med`), not for a biodegradable Ca-alginate pad, and no source was found for the
coating permeability. Stacked sealed pads make it worse (about 20× too fast per pad). The nutrient
dose is still unsized because the spec has no nutrient demand.

### The one bench test that matters next: coated depots in a disc

The simulation says small coated depots dispersed in the gel are the only lever that fixes both the
speed and the shape. The cheapest way to test the **mechanism** (not yet a biodegradable product):

1. **Two discs, same alginate, same calcium dose, same total fertiliser dose.**
   - *Plain:* the fertiliser dissolved in the gel before it sets.
   - *Depot:* the same dose held in commercial polymer-coated slow-release granules mixed into the
     alginate before it sets.
   - *Granule control:* the granules alone, on the same substrate, so you can tell what the gel adds.
2. **Measure** nutrient (or conductivity) reaching the substrate water daily for about five weeks, at
   fixed temperature and substrate, with replicates. Record the medium, the temperature, the disc
   geometry and the process for every value (CLAUDE.md: no performance value without its process).
3. **Read off two numbers per disc:** the time to release 90% of the dose, and the shape exponent
   (slope of log released fraction against log time between 10% and 60%). The simulation predicts the
   plain disc empties in days with an exponent near 0.5 and the depot disc lasts far longer with an
   exponent near or above 1 (`conf: low`: idealised slab, beads' diffusivity).
4. **What a result means.** Depot disc much slower and near zero-order: the mechanism works, and the
   question becomes a biodegradable coating. Not much different from plain: the gel or the granule
   coating is not behaving as modelled; check granule size against disc thickness first.

Commercial granules are not biodegradable and are not the product. This test asks only whether the
architecture does what the simulation says.

### Tutorials — Stage 2

| topic | link |
|---|---|
| Linear programming in Python | [`scipy.optimize.linprog`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html) · [SciPy optimize tutorial](https://docs.scipy.org/doc/scipy/tutorial/optimize.html) |
| Flux balance analysis properly | [COBRApy](https://cobrapy.readthedocs.io/en/latest/) · [getting started](https://cobrapy.readthedocs.io/en/latest/getting_started.html) |
| Metabolic pathway maps | [KEGG pathways](https://www.genome.jp/kegg/pathway.html) · [MetaNetX](https://www.metanetx.org/) · [Rhea API](https://www.rhea-db.org/help/rest-api) |
| Hydrogel network theory | **not sourced yet.** Search for *Flory–Rehner* and *rubber elasticity of hydrogels*, find a primary reference, and add it here |

---

## Stage 3 — LOCATE

**Files:** `tools/use_to_material/design/pathway.py`,
`tools/use_to_material/design/hosts.py`, extended
`tools/use_to_material/design/gap.py`

(An earlier draft also listed a `route.py`. No prompt below asks for
it, so it is not part of this stage.)

### What we are doing

Naming the genes, the host, and the gap between what is published and
what the pad needs — **weighted by the objective set in Stage 0**.

Stage 0's objective was *how long the pad can leave the plant alone
safely*. Stage 2 showed that the window is narrow, so what the biology
has to deliver is **composition you can control and repeat**, because
batch-to-batch drift in the polymer moves the pad out of a 1.5×-wide
window. The host is scored on that, plus one more constraint: this is a
consumer product that sits in a home, so **biosafety counts**.

### How it is done today

Pick the best-studied host, cite the highest published titre, move on.
The objective arrives later and silently contradicts the choice.

### How we do it

Six **verified** accessions for making and tuning alginate, all from
*Azotobacter vinelandii*. Each was fetched from the UniProt REST API on
21 December 2026 and every entry is *reviewed*:

| gene | accession | length | role |
|---|---|---|---|
| `alg8` | P94199 | 492 | glycosyltransferase, part of alginate polymerisation |
| `alg44` | P94200 | 389 | alginate biosynthesis protein |
| `algG` | P70805 | 525 | mannuronan C5-epimerase (periplasmic) |
| `algE4` | Q44493 | 553 | mannuronan C5-epimerase AlgE4 (EC 5.1.3.37) |
| `algE1` | Q44494 | 1403 | mannuronan C5-epimerase AlgE1 |
| `algE6` | Q9ZFH0 | 874 | mannuronan C5-epimerase AlgE6 |

Re-fetch them yourself in the prompt below. An accession is a claim,
not a fact.

**The epimerases are the lever.** Mannuronan C5-epimerases convert
mannuronate units in the chain to guluronate, which changes how the
alginate gels with calcium. The block patterns were first recorded from
search summaries (`conf: med`). On 2026-12-31 the original papers were
read through the Europe PMC and NCBI APIs and the claims were upgraded
to `conf: high`, **only as far as each paper's own text supports, and
only for in vitro work on poly-M, never as a property of the pad**:

| enzyme | what the papers report | read |
|---|---|---|
| AlgE4 | alternating MG blocks; a strict MG-block former, unable to epimerise an M next to a G | full text (Stanisci 2020) + abstract (Campa 2004) |
| AlgE1 | long G-blocks, the longest of the family: >50 initially on poly-MG (Holtan 2006), and the only one of AlgE1–7 that seems to make very long (>100) G-blocks on poly-M (Aarstad 2019). Two catalytic modules | abstracts |
| AlgE6 | G-blocks, but shorter, with a broader size distribution than AlgE1 | abstract (Holtan 2006) |

The earlier "sources disagree on G-block length" was two different
measures (>50 and >100), not a conflict: both say AlgE1 is longest. So
**AlgE4 is the wrong lever for a G-block target, and AlgE1 is the
preferred one.**

**A residue the papers name, checked against our sequence.** Stanisci
2020 identifies position 307 (AlgE6 numbering) as a gatekeeper: Tyr in
G-block formers, Phe in MG-block formers. Our saved sequences agree:
AlgE6 Y307, AlgE1 Y307, AlgE4 F307, and the five catalytic residues the
paper names (Y149, D152, H154, E155, D178) all hold in AlgE6. The paper
reports that AlgE4 F307Y gains G-block formation only to a minor
extent, so converting AlgE4 is not an efficient route. These are
**candidates, none is in use.**

**Two findings that change the plan.** (1) Tøndervik 2020 applied AlgE1
and AlgE4 to commercial seaweed alginate and to *P. fluorescens*
mannuronan in vitro and raised guluronate from 32% up to 81%, so the
epimerase lever does **not require a living production strain**. That
product was low-molecular-weight oligomers for a drug candidate, not a
gel pad, so it is not evidence the route works for this pad. (2) AlgE7
is both an epimerase and an alginate lyase, so changing the AlgE family
can change molecular weight as well as composition.

Candidate hosts, to be scored (properties are `conf: low` until you
fetch sources):

| host | why it is on the list | worry to check |
|---|---|---|
| *Azotobacter vinelandii* | native alginate producer, so **none of the four genes is heterologous** | thinner genetic toolkit than the model hosts |
| *Pseudomonas aeruginosa* | alginate production is well studied in it | an opportunistic pathogen: unsuitable for a consumer product |
| *E. coli* | deepest genetic toolkit | no native alginate pathway: every gene is imported |
| **seaweed-derived alginate** | already commercial | **not biological**: the proven control (below) |

**Seaweed alginate is the control, not a rival.** Commercial alginate
from seaweed is a proven, non-biological route to a Ca-alginate pad. It
is the cheapest way to find out what the pad can do **before any
fermenter**. Keep it in the file as the de-risking control and say so.

**Weighting biosafety changes the answer, but not as first expected.**
Biosafety is scored twice, for the finished pad and for the fermenter,
because the pad may contain no live cells. With the `conf: low` scores
the build used, *P. aeruginosa* falls to last place at the default
weight and its gap behind *A. vinelandii* widens as the weight rises.
But *A. vinelandii* already led at weight 0, so biosafety **widens the
lead and does not flip it**, and at a high weight the seaweed control
overtakes both. Report what your scores give, not what this paragraph
expected. A thin toolkit costs points and schedules work; it does not
remove a host, because **novel engineering is an accepted goal here**
(user decision, 2026-12-29).

**Why biology is on the list at all.** Stage 2 left "is biology
needed?" at UNDECIDED, and nothing in Stage 3 changes that. Biology is
pursued because novel engineering is the project goal, **not because
evidence shows it is necessary**. The seaweed control stays, for
measurement: an engineered result means something only next to
commercial alginate under the same test. `gap.route_basis()` records
this.

### Verify every accession against its own record

In the earlier sibling project, **five of eight** literature mutations
did not exist in the protein they had been assigned to, because the
accessions came from papers about a different organism.

> **An accession is a claim, not a fact.** Fetch it, and check that any
> residue a paper names is actually that residue in that sequence.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 3: pathway, genes and hosts, for the succulent gel pad.

1. tools/use_to_material/design/pathway.py
   The alginate route in Azotobacter vinelandii: alg8 (P94199), alg44
   (P94200), algG (P70805), algE4 (Q44493), algE1 (Q44494) and algE6
   (Q9ZFH0).
   Write a verification script that FETCHES each accession from the
   UniProt REST API (https://rest.uniprot.org/uniprotkb/<acc>.json)
   and checks organism, length and protein name against what we
   assert. Send a plain User-Agent. Never send my email or any
   personal detail.
   For every literature mutation we might use, check the named
   position actually holds the named residue in that sequence, and
   ABORT if it does not -- a partial match is worse than none. If no
   mutation is used yet, say so. Save the fetched records to data/ so
   the check is reproducible.
   Do NOT state which AlgE member makes which block pattern as fact:
   record it as conf: med (search summaries) and require the original
   papers to be read before it is upgraded. Then READ them (Europe PMC
   and NCBI APIs), upgrade each claim only as far as the paper's own
   text supports, scope it to "in vitro, not the pad", and check any
   residue a paper names against the saved sequence.

2. tools/use_to_material/design/hosts.py
   Rank A. vinelandii, P. aeruginosa, E. coli and seaweed-derived
   alginate AGAINST THE STAGE 0 OBJECTIVE. Score composition control,
   biosafety for a home consumer product (scored separately for the
   pad and for the process), toolkit depth, and whether alginate
   production is published in it. Show how the order moves with the
   biosafety weight and report the result honestly, including if it
   does not flip. State the trade-off (thinner toolkit), and treat a
   thin toolkit as a cost, not a veto. Every score is conf: low unless
   you fetched a source.

3. Extend design/gap.py with the mitigation routes for the composition
   gap, each marked biological or not and proven or unproven:
   - tune epimerase expression (biological, unproven)
   - delete or vary the extracellular epimerases (biological,
     unproven)
   - blend commercial seaweed alginates to hit a composition (NOT
     biological, unproven for this use)
   - adjust the calcium dose (process, NOT biological, unproven)
   - add a rate-limiting skin (architecture, NOT biological, unproven)
   - buy seaweed alginate as the control (NOT biological, proven as a
     material) -- kept in the file, not deleted

Tests: the accession check must pass with an empty disagreement list;
asserting that position 1 of any fetched protein is NOT M must raise;
the seaweed-alginate control must still be present in the file;
changing the biosafety weight must change the host order. Run pytest
and show me.
```

### How to verify your output

1. **The accession check returns an empty list.** Anything else means
   a gene is not what you think it is.
2. **A deliberately wrong residue must abort**, not warn.
3. **The control is still in the file**, with its reason. A route
   deleted for cost looks, six months later, like a route that does not
   work.
4. **Change the biosafety weight** and watch the host order change.

### What good looks like

Six accessions verified (zero disagreements), a gap with named
mitigations (each labelled biological or not, proven or not), a host
ranking that visibly changes when you change the biosafety weight, and
a plain statement of what it did **not** show. The build gave 196 tests
passing; a deliberately wrong asserted length made the accession test
fail, which is the check that the check works.

**Still open after Stage 3:** the block patterns rest on abstracts for
AlgE1 and AlgE6 (full text was read only for Stanisci 2020), and none of
it is measured on a pad. The bench test (Stage 2 wet-lab section) is
what turns it into a result.

### What failure looks like

| symptom | what went wrong |
|---|---|
| accessions taken from a review and not fetched | this is the five-of-eight error |
| a mutation's position does not hold that residue | wrong organism; abort, do not adjust |
| the host was chosen before the objective | Stage 0 exists to prevent exactly this |
| the seaweed-alginate control was deleted | you have hidden the control experiment |
| an AlgE block pattern was stated from a review | conf: low claim presented as fact |

### Tutorials — Stage 3

| topic | link |
|---|---|
| UniProt from zero | [EBI: UniProt quick tour](https://www.ebi.ac.uk/training/online/courses/uniprot-quick-tour/) |
| Reading an entry properly | [EBI: exploring sequence and functional info](https://www.ebi.ac.uk/training/online/courses/uniprot-exploring-protein-sequence-and-functional-info/) |
| Querying from code | [API queries](https://www.uniprot.org/help/api_queries) · [return fields](https://www.uniprot.org/help/return_fields) · [sequence annotation](https://www.uniprot.org/help/sequence_annotation) |
| Enzyme families and classification | [InterPro](https://www.ebi.ac.uk/interpro/) · [EBI protein classification](https://www.ebi.ac.uk/training/online/courses/protein-classification-intro-ebi-resources/) |
| Enzyme kinetics reference | [BRENDA](https://www.brenda-enzymes.org/) |
| Sequences in Python | [Biopython tutorial](https://biopython.org/DIST/docs/tutorial/Tutorial.html) · [ExPASy ProtParam](https://web.expasy.org/protparam/) |

---

## Stage 4 — DESIGN

**Files:** `targets/release_architecture.yaml`, `targets/algE1_pattern.yaml`,
`tools/use_to_material/design/calibration.py`, `targets.py`,
`architecture.py`, `protein_arm.py`

> **Note the order: calibrate, *then* rank.** Ranking first and
> discovering afterwards that the filter passes almost everything is the
> failure this stage exists to prevent.

### What we are doing

Choosing **how the pad holds and releases its nutrient**, checking
first whether anything we own can actually score what matters, and only
then producing a shortlist. If nothing can, the honest output is a
**design space and a bench test**, not a ranking.

### How it is done today

Pick the architecture that sounds right, or run a predictor and take
the top few. The objective is never written down, and the filter is
never calibrated because there is nothing obvious to calibrate against.

### Why this stage changed shape

The first version of this guide made Stage 4 a protein-design stage for
the epimerase AlgE4. Stages 2 and 3 overturned that:

- The papers say AlgE4 is probably the wrong lever for a G-block target,
  and AlgE1 is the preferred one.
- The biggest open problem is not the enzyme, it is **speed**. At the
  sourced diffusivity a 1.6 cm disc empties a diffusible nutrient in
  about 5 days, not 28 (Stage 2, `design/transport.py`), and the
  simulation in `design/slow_release.py` shows only **small coated
  depots dispersed in the gel** fix both the speed and the shape.

So the main arm is **release architecture**. The protein work is a
**side arm**, kept because it is the only place a calibration rule can
be applied to a biological variable.

### Two arms, with different real objectives

| arm | real objective | what our code can score | expected verdict |
|---|---|---|---|
| **`release_architecture`** (main) | a succulent left alone 28 days inside the water window, safe EC, non-toxic, degradable, affordable | how fast (t90) and in what shape a **diffusible nutrient** leaves an idealised slab | **UNSCOREABLE**: no independent measured release curve |
| **`algE1_pattern`** (side) | long G-blocks in alginate made in vitro | nothing: no code scores block pattern | **UNSCOREABLE**: two homolog points, need three |

Both carry `objective_is_placeholder: true`, a `real_objective`, and a
comment calling it *"the only dishonest line in this file"*. Without
the flag each would ship an order package scoring a property nobody
asked about.

### The calibration gate, applied

A hard gate, not a warning. Before any ranking:

- at least about **3 calibration points** (published results the filter
  should reproduce), and
- a filter that does **not pass more than 90%** of everything.

Fail either and the arm is `UNSCOREABLE`: it emits a **design space**,
and `order_package()` raises. The release-architecture arm has **zero**
independent measured release curves: the diffusivity is an *input*
(beads in stirred water, Gels 2022), not a *validation* of the disc, and
checking the numerical scheme against analytic results checks the code,
not the physics. So it is `UNSCOREABLE`, **and that is the right
answer today**. The screen itself still discriminates (it passes about
a third of the design-space cells), which is what the second test of
the gate checks.

### What the design space says (simulation, `conf: low`)

Every lever was sized to reach 28 days, so their release times match by
construction; **shape and side effects** are what separate them.
The design space for small coated depots, across the uncertain
diffusivity (0.25× to 4× the bead value):

- a plain disc's release time moves **16×** across that range, never
  reaching the target band;
- a depot disc's moves about **1.4×** (about 27 to 38 days), because the
  coating sets the rate and the gel adds only a lag;
- at the bead diffusivity, depletion times of about 25 to 35 days pass.

That robustness, not the absolute number, is the useful result: the
depot design is insensitive to the one input we know least well.

### The bench test that supplies the missing calibration point

Three arms (plain disc, depot disc, granule control), daily nutrient or
conductivity for about five weeks. It is written up in Stage 2, "The one
bench test that matters next". **Mechanism supported if** the depot
disc's t90 is longer than the plain disc's *and* its shape exponent is
higher, with replicates. That is the first independent calibration
point, and the only thing that moves this arm out of `UNSCOREABLE`.

### The side arm: the AlgE1 block pattern

- **Protect** the catalytic residues Y149, D152, H154, E155 and D178
  (AlgE6 numbering, **checked against the AlgE1 sequence**: AlgE1's
  first A-module shares it at these positions).
- **Position 307** is the only calibrated position: tyrosine in G-block
  formers, phenylalanine in MG-block formers. AlgE1 is **already**
  tyrosine there, so the AlgE4 F307Y gain does not apply to it.
- Two homolog calibration points (AlgE6 Y307F, AlgE4 F307Y), none on
  AlgE1 itself: **fewer than three, `UNSCOREABLE`**. The output is a
  design space, and it recommends **no single substitution**.
- **Deferred, not skipped** (each is recorded in `deferred()`): an RCSB
  structure search, the mutant-in-the-coordinate-file check (a
  trap-mutant entry would make a pipeline believe the wild type has the
  wrong active-site residue), the fraction of the protein in no
  structure (AlgE1 has six modules), a metal zone computed from
  coordinates (the family is calcium dependent, and an excluded residue
  must also be excluded from being recruited as a designed bonding
  *partner*), and a language model.

### The optional extension: a genomic language model

If you want to add Evo 2 (see the NVIDIA step in *Accounts*), it
belongs **on the side arm only**, behind the same gate. Do not add it
to get a second opinion from a bigger model; add it only if you can
state what it would take for it to be *wrong*.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 4: calibrate BEFORE you rank. Main arm: release
architecture. Side arm: AlgE1 block pattern.

1. targets/release_architecture.yaml and targets/algE1_pattern.yaml
   plus design/targets.py (load_target, validate). Each carries name,
   kind, description, objective, objective_is_placeholder,
   real_objective, calibration, and the kind-specific keys.
   RULES, and they matter more than the schema:
   - If our scoring code cannot optimise the real objective, set
     objective_is_placeholder: true, write real_objective, and say in
     a comment that this is "the only dishonest line in this file".
   - A placeholder with no real_objective must be refused.
   - The architecture arm lists what it scores and what it does not
     (water window, nutrient dose, toxicity, end of life, cost).
   - Do not invent calibration points. List the published ones and say
     which are on the target protein and which are homologs.

2. design/calibration.py: a HARD gate. calibration_gate(n_points,
   pass_rate) returns UNSCOREABLE (emit "design_space") with fewer than
   3 points, a pass rate above 90%, or a pass rate never computed.
   order_package() must RAISE for a placeholder objective and for any
   UNSCOREABLE arm. Also derive_offset(record, anchors): derive a
   numbering offset from at least two anchors, and ABORT on a partial
   match, no match, or an ambiguous match. Add percentile_of().

3. design/architecture.py: list the candidate architectures from the
   Stage 2 simulation plus the baseline and the stack; state what each
   scores and does not; compute the screen pass rate over a grid of
   (diffusivity multiplier x depletion time); emit the design space and
   the robustness to the diffusivity; emit the bench spec. It must say
   UNSCOREABLE and NOT rank.

4. design/protein_arm.py: protected residues VERIFIED against the AlgE1
   sequence (abort on mismatch), the position of interest, the homolog
   calibration points, the gate, a design space with no ranking, and a
   deferred() list naming every structural check not done.

Tests: a placeholder target must not produce an order package; a filter
passing more than 90% must return UNSCOREABLE; fewer than 3 points must
return UNSCOREABLE; a deliberately wrong numbering offset must abort
rather than return a partial match; the architecture arm must be
UNSCOREABLE with zero measured curves; a plain disc's release time must
move far more than a depot disc's across the diffusivity range. Run
pytest and show me.
```

### How to verify your output

1. **Calibrate before you look at any ranking.** If you read a ranking
   first you will believe it. Here there is none, by design.
2. **Check the pass rate.** Above 90% means the filter is not
   filtering. Ours passes about a third.
3. **Try to order.** `order_package()` must raise for both arms.
4. **Break a number on purpose.** Shift the numbering offset; it must
   abort, not return a partial match.
5. **Read what was not scored.** The report must list water window,
   dose, toxicity, end of life and cost as unscored.

### What good looks like

Both arms `UNSCOREABLE` with the reasons stated, a design space instead
of a ranking, a robustness number for the input you know least, a bench
test that would supply the missing calibration point, and a list of
structural checks marked deferred, not done.

### What failure looks like

| symptom | what went wrong |
|---|---|
| a ranked list of architectures | the gate was skipped; nothing was calibrated |
| `objective_is_placeholder: false` on either arm | the code does not score the real objective; this is the dishonest line hidden |
| the release times of the levers were read as a ranking | they were sized to 28 days, so they match by construction |
| the simulation validated against its own input diffusivity | that checks nothing; the input is not an independent curve |
| an accession or offset taken from a paper without deriving it | the five-of-eight error |
| the structural checks silently dropped | they must be listed as deferred, with the reason |
| an order package for the side arm | two homolog points and no scoring code cannot order anything |

### Tutorials — Stage 4

| topic | link |
|---|---|
| Reading PDB files properly | [PDB-101 guide](https://pdb101.rcsb.org/learn/guide-to-understanding-pdb-data/introduction) · [structure organisation](https://www.rcsb.org/docs/general-help/organization-of-3d-structures-in-the-protein-data-bank) |
| Fetching structures from code | [RCSB programmatic access](https://www.rcsb.org/docs/programmatic-access) · [data API](https://data.rcsb.org/) · [search API](https://search.rcsb.org/) |
| Predicted structures and confidence | [AlphaFold DB](https://alphafold.ebi.ac.uk/) · [EBI AlphaFold course](https://www.ebi.ac.uk/training/online/courses/alphafold/) · [AlphaFold Server](https://alphafoldserver.com/) |
| Looking at a structure | [ChimeraX](https://www.cgl.ucsf.edu/chimerax/docs/user/index.html) · [Practical PyMOL](https://pymolwiki.org/index.php/Practical_Pymol_for_Beginners) |
| Protein language models | [ESM-2 on Hugging Face](https://huggingface.co/facebook/esm2_t33_650M_UR50D) |
| Stability prediction | [ThermoMPNN](https://github.com/Kuhlman-Lab/ThermoMPNN) · [ProteinMPNN](https://github.com/dauparas/ProteinMPNN) |
| Molecular dynamics | [OpenMM user guide](http://docs.openmm.org/latest/userguide/) · [OpenMM cookbook](https://openmm.github.io/openmm-cookbook/latest/cookbook.html) · [mdtraj](https://pypi.org/project/mdtraj/) |
| Hosted large models, if you add one | [NVIDIA Build](https://build.nvidia.com/) · [Google Colab](https://colab.research.google.com/) |

---

## Stage 5 — COMMIT

**Files:** `tools/use_to_material/design/strain.py`,
`tools/use_to_material/design/gap.py`,
`docs/protocol_zeroth_experiment.md`, `results/order_package_v2/`

### What we are doing

Writing the decisive experiment, **stop rule first, both ways**, and
then the order package.

### How it is done today

"Further work is required." A supervisor cannot resource that and a
student cannot finish it.

### The tempting stop rule, and why it is rejected

The tempting first rule is: *"if the pad holds 80 mL of water, there is
no gap."* It tests **capacity**, which Stage 2 showed was never in
doubt: gels that are 90–99% water are routine *(conf: low)*. A rule
like that would cancel the project, or approve it, for the wrong
reason.

**What Stage 2 found is binding is the release shape**: whether the
delivered rate stays inside 2–3 mL/day for most of the pad's life. So
the experiment must measure **time in window**, and the rule must be
written on that variable. Keep the rejected rule in the code, with the
reason.

### The zeroth experiment: buy before you build

Before any fermenter, **buy** the candidates and measure them. For the
price of postage you calibrate the whole release model against real
pads, and you find out fast whether the model can see the thing that
matters:

- **two alginates with different supplier-stated M/G ratios**, each
  gelled with calcium the same way (verify what each supplier states;
  do not assume)
- **agar**, as a second gel chemistry
- **polyacrylate water crystals**, as the comparator

Each pad sits on the surface of a 10 cm pot of dry potting mix, **with
no plant at first**. Weigh the pot-and-pad daily for 28 days. Measure
what you can: delivered rate per day, and how much of the lost water
reached the soil rather than the air. **That ratio replaces the 0.70
placeholder with a measurement**, and the measured delivered rate
replaces the Stage 0 and Stage 2 `conf: low` inputs. Use `n ≥ 3`
replicates so you know your repeatability *(the balance resolution and
replicate count are choices; record them)*.

### The decisive stop rule, both ways

Write it **before** the first weighing. The variable is the **fraction
of days the delivered rate is inside the window** (2.0–3.0 mL/day, from
Stage 0).

| outcome | what it means | decision |
|---|---|---|
| a bought pad is in the window on **≥ HIGH** of days | no composition gap: ordinary materials already work | **No biological gap. Cancel the strain work.** |
| no pad reaches **LOW**, but the two alginates **differ by more than your replicate repeatability** | composition changes the result, and composition is what biology controls | **Composition control is the project. Proceed to the order package.** |
| every pad fails **in the same shape** (front-loaded, and not changed by composition) | the problem is architecture, not composition | **Not a biology problem. Redirect to a skin or barrier.** |
| anything between | not decisive | repeat with a finer calcium dose before deciding |

`HIGH` and `LOW` are **your choices, written before the data, and
`conf: low`**. A starting point to argue with: HIGH = 80% of days,
LOW = 40%. Choose them yourself and say why. Peak release is still
reported. **It decides nothing.**

> **Write the stop rule before the experiment, and write every branch.**
> A one-sided rule is not a decision; it is a hope. And make sure it
> tests the variable that is actually in doubt. The first branch here
> **cancels the work**, because an experiment whose likely outcome
> cancels work is the most valuable kind.

### The strain, as something you could order

Only if the stop rule routes there. The constructs use the genes
(`alg8` P94199, `alg44` P94200, `algG` P70805, and the epimerase chosen
from `algE4` Q44493, `algE1` Q44494 or `algE6` Q9ZFH0) in
*A. vinelandii*, with **ranked interventions**, each declaring whether
it is published for this purpose, published for a related one, derived
from our own model, or merely **proposed**.

Two warnings travel with it:

- **composition and total yield must always be measured together**: a
  change that shifts composition while cutting how much polymer the
  cells make can look like a win and be a worse strain.
- **block pattern is an objective-fidelity problem** (Stage 4), so it
  is a wet-lab screen, not a design task.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Finish the use-to-material tool. Test-first.

Build Stage 5: the decisive experiment and the order package, for the
succulent gel pad.

1. Extend tools/use_to_material/design/gap.py with a decision
   experiment and a TWO-SIDED stop rule.
   - stop_rule_tests must name the VARIABLE being tested, as a tuple
     of field names, so a test can assert the rule tests the binding
     variable (time in window) and not something already settled
     (capacity)
   - keep the rejected rule in a `rejected_stop_rule` field with a note
     saying why it was wrong: it tested capacity, which ordinary gels
     already satisfy
   - the rule must have four branches (cancel the strain work,
     proceed, redirect to architecture, repeat) and HIGH and LOW must be
     named constants flagged conf: low, written down BEFORE any data
   - the first branch must be "cancel the strain work"

2. tools/use_to_material/design/strain.py
   CONSTRUCT: the genes with accessions, including the chosen epimerase.
   INTERVENTIONS: ranked moves, each with a provenance class --
   published_for_this / published_related / model_derived / proposed.
   ORDER: the recommended sequence.
   Carry two warnings explicitly: composition and total polymer yield
   must be measured together; and block pattern is gated, so it is a
   wet-lab screen not a design task.
   plan() and summarise().

3. docs/protocol_zeroth_experiment.md
   A buy-and-measure protocol a student can run before touching a
   fermenter: two alginates with different supplier-stated M/G ratios,
   agar, and polyacrylate water crystals as the comparator; pad on a
   10 cm pot of dry potting mix with no plant first; weigh daily for
   28 days; n >= 3 replicates; record balance resolution. Calculate
   the delivered rate per day, the fraction of days inside the window,
   and the measured usable-water efficiency to replace the 0.70
   placeholder. Include a table of what each possible result MEANS for
   the model. Do not set the nutrient EC limit from your own
   measurement.

4. results/order_package_v2/ with constructs.csv, plate_map.csv and a
   README explaining what each construct tests and what a negative
   result would look like.

Tests: every stop rule must have the four branches; stop_rule_tests
must name time-in-window and not capacity; every intervention must
declare a provenance class; the rejected rule must still be present;
HIGH and LOW must be flagged conf: low. Run pytest and show me.
```

### How to verify your output

1. **Read the stop rule and ask: what would make me stop?** If every
   branch leads to more work, it is not a stop rule.
2. **Check it tests the binding variable** from Stage 2 (time in
   window), not a settled one.
3. **Check every intervention declares its provenance.** "Proposed"
   is an honest label; an unlabelled proposal is not.
4. **Check the rejected rule is still there.** A silently replaced rule
   cannot be audited.
5. **Check HIGH and LOW were fixed before any data.**

### What good looks like

A four-week bench experiment with a named pad list, a named variable, a
named threshold, and a branch that says **cancel the strain work**.

### What failure looks like

| symptom | what went wrong |
|---|---|
| one-sided stop rule | a hope, not a decision |
| the rule tests capacity | gels already hold this much water |
| thresholds chosen after seeing the data | the rule can no longer fail |
| every outcome leads to more work | you cannot stop, so you have not planned |
| interventions with no provenance | your proposals read as published results |
| no zeroth experiment | you will calibrate your model against nothing |
| the EC limit set from your own bench number | a limit that rots a plant needs a plant source |

### Tutorials — Stage 5

| topic | link |
|---|---|
| Compostability | **AS 4736** industrial vs **AS 5810** home vs **EN 13432** — [Standards Australia](https://www.standards.org.au/) |
| Keeping a reproducible record | [Pro Git](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup) · [pytest](https://docs.pytest.org/en/stable/getting-started.html) |
| Plant-safety and soil-biodegradation test methods | **not sourced yet.** Find the relevant standards for indoor consumer products and add them here |

---

## The three gates, together

These stop the chain rather than footnote it. Implement them as
**raises**, not warnings.

### 1. Namespace gate

A fact crossing into the chain from outside is checked against the
**primary object** — a sequence position against the sequence, a
structural claim against the coordinates, a tool's index against the
file it indexes.

> **A partial match is worse than none and must abort.**

In the earlier sibling project one tool join matched **7% of its rows
by coincidence** and produced a complete, plausible, entirely
fictitious shortlist. Nothing looked wrong.

### 2. Calibration gate

If there is no calibration set, or the honest threshold passes more
than 90% of everything, the arm is **unscoreable**. Emit a design
space, not a ranking.

### 3. Objective-fidelity gate

If the property being scored is not the property the chain asked
about, **no deliverable**. Here that is the `algE4_pattern` arm: only
stability is implemented, so a placeholder flag must stop it shipping.
In the earlier project an arm that declared `objective: stability` as a
placeholder came close to shipping an order package.

---

## Back-edges: when a later stage overturns an earlier one

These are the corrections this chain is **expected to make**, derived
by arithmetic and checked on 21 December 2026. None has been run
against measured data yet.

| correction | direction | effect | status |
|---|---|---|---|
| release-shape arithmetic corrects "an 80 mL pad lasts 28 days" | 1 → 0 | a diffusion-only pad is in the window 3.9 of 28 days (13.9%) | arithmetic checked |
| window centring would correct the Stage 0 design point | 2 → 0 | 80 mL → 100 mL | **overruled by user decision, 29 December 2026: 80 mL stays**; 100 mL is informational |
| the incumbent check (soak-and-dry vs constantly damp) | 1 → 0 | an average-rate window cannot tell them apart; candidate new Stage 0 requirement | to be decided; no value supplied |
| the bench experiment replaces the placeholders | 5 → 0 | 0.70 efficiency, 2.0 mL/day demand → measured | not yet run |
| calibration corrects the ranking | 4 → 4 | withdrawn if unscoreable | not yet run |

**Two rules make back-edges safe:**

1. **The superseded number stays visible.** A chain that quietly
   replaces its own numbers teaches nothing and cannot be audited.
2. **Every correction gets a regression test pinned to it.** A finding
   that lives only in prose will be overwritten by the next person who
   needs it to be untrue.

**When a later stage overturns an earlier one, tests you wrote
yesterday will fail. That is correct.** Rewrite them around the new
answer, and leave a comment saying what they used to assert and why it
changed. For example, the Stage 0 test that pins `water_payload` at 80
mL would need a comment if the design target ever moves to 100 mL. (A user
decision on 29 December 2026 kept it at 80 mL.)

---

## Where this guide came from

The method comes from an earlier project on **protective foam for fresh
fruit**, where a tool went from a packaging requirement to a gene. Its
real corrections are the origin of the three traps and three gates
above. They are history, not results for this pad:

| correction in the fruit-foam project | what it taught |
|---|---|
| PHA's best foam filed as 625 kg/m³; the real figure, by bead foaming, was 62.5 | a record needs a column for the **process** that achieved it |
| starch strength paired with a density from a different material | a strength may only be used at the density it was measured at |
| an open-cell mechanics model rejected EPS, the material fruit is packed in | run the model on the incumbent first |
| the stop rule tested expansion, which two published grades already bracketed | test the variable that is actually in doubt |
| a variant filter passed 92% of substitutions and ranked a working mutation 8th percentile | calibrate before you rank |

The succulent pad takes each lesson and translates it: process →
**medium**, density-strength pairing → **release-geometry pairing**,
the EPS check → the **soak-and-dry** check, expansion → **capacity**,
and the filter calibration is unchanged.

---

## A two-week plan

| day | what you do | what you should have |
|---|---|---|
| 1 | environment, accounts, `CLAUDE.md`, Stage 0 spec validation | a spec that refuses to load when a source is missing |
| 2 | Stage 0 derived requirements + sensitivity | two hard numbers you can defend, all labelled `conf: low` |
| 3 | Stage 1 records table | no capacity can be filed without a medium |
| 4 | Stage 1 release model, Fickian vs zero-order | 13.9% of life in window, checked by hand |
| 5 | Stage 1 paired records, incumbent check, material screen | mostly `unknown`, and an honest `CANNOT_EVALUATE` |
| 6 | Stage 2 margin analysis, `binding_constraint` | 80 mL kept as the target, 100 mL as the informational figure, and `RELEASE_SHAPE` binding |
| 7 | Stage 2 gel-network window | a crosslink **range**, not a number |
| 8 | Stage 2 flux LP | a carbon balance that closes, and the phase-1 lesson written down |
| 9 | Stage 3 accessions, verified by fetch | an empty disagreement list |
| 10 | Stage 3 hosts weighted by biosafety | the ranking changes when the weight changes |
| 11 | Stage 4 targets, offsets derived from the sequence | placeholder flags set honestly |
| 12 | Stage 4 **calibration** | `UNSCOREABLE` is an acceptable answer |
| 13 | Stage 5 stop rule, all branches, then the order package | an experiment that can end |
| 14 | the write-up and the supervisor conversation | below |

**Commit after every stage.** You will want the before and the after.

---

## Taking it to a supervisor

Do not open with the answer. Open with a correction.

> "I built a tool that goes from a houseplant-care routine to a gene.
> The first thing it did was refuse to let me pick a gel until the
> requirement had been turned into numbers, and every number I couldn't
> source it labelled low-confidence instead of hiding it.
>
> The first correction came from arithmetic, not a lab. A gel that
> releases water by diffusion delivers about 10 mL on day one against
> a 3 mL/day rot limit for a succulent, and it's inside the 2–3 mL/day
> window for 3.9 of 28 days. So capacity isn't the problem, and
> 'make the pad bigger' is the wrong fix. It also showed my own design
> point sat on the lower edge of the window, with no margin if usable
> efficiency drops, and I chose to keep it and say so.
>
> What I'd like to run is four weeks and a kitchen balance. I buy two
> alginates with different stated compositions, agar, and a polyacrylate
> comparator, weigh them daily on a pot of dry mix, and measure the
> fraction of days in the window. I've written the stop rule four ways
> and the first branch cancels the strain work: if an off-the-shelf pad
> already works, there's no biology to do. And I haven't set the
> nutrient limit, because I don't have a source for it."

**Why this works.** It shows you can find your own error before a lab
does, that you check your own sources, that you know what your tools
cannot do, and that you designed an experiment that can **end**.

**Have ready:** the window arithmetic, the centring calculation, the
stop rule, and a one-line answer to *"what would make you abandon
this?"*

> Every number in that pitch except the arithmetic is a placeholder
> until the bench experiment replaces it. Say so out loud.

---

## Troubleshooting

| symptom | likely cause | fix |
|---|---|---|
| `ModuleNotFoundError: tools` | wrong working directory | run from the repo root, with `uv run` |
| spec loads with a missing field | validation is advisory | make it `raise` |
| a capacity record filed with no medium | the record has no required field | make `medium` mandatory |
| the release model only shows one curve | no zero-order or power-law form | add them; compare time in window |
| a null target passed | `CANNOT_EVALUATE` was swallowed | a missing number must stay visible |
| LP infeasible at every fraction | a cofactor balance modelled irreversible | make it reversible; do not patch what phase-1 names |
| the ranking looks great | you have not calibrated | calibrate first, always |
| offset matches ~7% of positions | coincidental alignment | two independent anchors; abort below 0.90 |
| a residue is not what the paper says | wrong organism, or a trap mutant | check the accession and `mutated_in_structure` |
| tests fail after you fix something upstream | **working as designed** | rewrite them and say why |
| HF model download fails | no token, or no disk | check `.hf_token`; ESM-2 650M is ~2.6 GB |
| Claude Code invents a number | your `CLAUDE.md` is not being followed | ask it to list every constant and label the estimates `conf: low` |

---

## Glossary

| term | meaning |
|---|---|
| **alginate** | a polysaccharide that gels with calcium; the main candidate material here |
| **M/G ratio** | the proportion of mannuronate (M) to guluronate (G) units in alginate; it changes how the gel behaves |
| **mannuronan C5-epimerase** | an enzyme that converts mannuronate units to guluronate in the chain: AlgG, AlgE4 |
| **payload** | mL of water loaded per pad. 80 mL is the design target (a user decision); 100 mL is the window-centred figure, informational only |
| **release window** | the allowed delivered rate, 2–3 mL/day: the plant's demand at the bottom, the rot-safe ceiling at the top |
| **rot-safe** | the ceiling for succulents, 1.5× demand, half the ordinary houseplant ceiling |
| **Fickian release** | release that grows as the square root of time: fast first, slow later |
| **zero-order release** | constant-rate release, which is what the plant needs |
| **time in window** | the fraction of the pad's life the delivered rate is inside the window |
| **syneresis / weeping** | a gel expelling its water |
| **EC** | electrical conductivity; a proxy for how salty the released solution is |
| **soak-and-dry** | the usual way to water a succulent: one soak, then a dry spell |
| **objective-fidelity gate** | refuse to ship if you scored a property nobody asked about |
| **namespace gate** | check every imported fact against its primary object; a partial match aborts |
| **phase-1 LP diagnosis** | finds the cheapest place to patch an infeasibility, **not** the cause |
| **provenance class** | published-for-this / published-related / model-derived / proposed |
| **`conf`** | high (primary source checked), med (review), low (unverified hypothesis) |

---

## What this tool does not do

- **It does not predict a pad.** It predicts a *window* and tells you
  what to weigh on a kitchen balance.
- **It does not rank variants.** Where the calibration gate fails, it
  refuses, and the refusal is the result.
- **It does not know how a real succulent responds.** Root health,
  species differences and the soak-and-dry cycle are outside everything
  here until you measure them.
- **It cannot settle block pattern.** That is a wet-lab screen, gated.
- **It has no nutrient limit.** `nutrient_solution_ec` is `null` until
  a sourced value exists.
- **Every property value is indicative until you replace it with a
  cited measurement.** Do that before showing it to anyone.
