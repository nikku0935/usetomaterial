# Use-to-Material — the student guide

**From "I want a protective foam for fruit" to a gene you could order,
in six stages, on a laptop — with the exact prompts to paste into
Claude Code at each step.**

---

## Who this is for, and what you get

You are a biotechnology undergraduate with a laptop, a terminal and
about two weeks. You need no GPU, no cluster and no paid licence. At
the end you will have:

- a tool that turns **any** stated use into numbered requirements and
  then into candidate materials, a process, a polymer grade, a
  pathway and a strain;
- a defensible answer for protective fruit foam;
- **a decisive experiment with its stop rule written both ways**;
- and a record of the places where the tool proved its own earlier
  answer wrong — which is the part that will get you a supervisor.

> **Version 1 of this tool reached a confident conclusion about the
> leading material and it was wrong by a factor of ten. It had 178
> passing tests at the time.** This guide is built around why.

**Companion documents.** The pitch is `docs/brief_use_to_material.md`.
The task-by-task build order is
`docs/superpowers/plans/2026-12-19-use-to-material.md`. This guide
explains *why* each stage exists, *how to tell whether yours works*,
and *what to type*.

---

## The one idea

Version 1 was a chain of fourteen links. Some links **computed** a
number; others **recorded** one.

**Every link that computed worked. Nearly every error came from a link
that recorded.**

| what broke | what kind of link it was |
|---|---|
| PHA's best foam filed as 625 kg/m³ | recorded a value with no slot for *how* it was achieved |
| the headline gap quoted as 10.4× | recorded a requirement the spec itself flagged as a guess |
| five of eight literature mutations were other organisms' | recorded a fact without checking it against the sequence |
| a structure-model index read as a sequence index | recorded an assumed mapping between two tools |

And every win came from being forced to produce a number that could
contradict itself: a melt-strength hypothesis refuted by its own
arithmetic; a comonomer window found by inverting a density
requirement; a model-based filter exposed as useless the moment it was
calibrated.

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
| **0 FRAME** | turn the use into numbered requirements **with bands**, and say what you are minimising | in v1 the cost objective arrived at stage 3 and immediately changed the host and the comonomer |
| **1 SELECT** | choose a material **and its process together** | a material with no process is not a candidate — the single biggest change from v1 |
| **2 INVERT** | requirement → foam → polymer → monomer → flux | the only part of v1 that caught its own mistake. Make it longer, not shorter |
| **3 LOCATE** | pathway, genes, host — weighted by stage 0's objective | |
| **4 DESIGN** | **calibrate, then** filter and rank | note the order. v1 ranked first, then found its filter passed 92% of everything |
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

> **Heads-up:** Stage 0 now uses the **succulent gel pad** use case.
> Stages 1 onward in this guide were written around the original
> *fruit foam* case (EPS, Gibson–Ashby, density caps), so their
> examples and numbers will not match until they are converted too.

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
`tools/use_to_material/design/targets.py`

> **This is where version 1 was wrong by a factor of ten.** Read the
> whole stage before writing any of it.

### What we are doing

Choosing a material **and the process that makes it** at the same
time, because one without the other is not a candidate.

### How it is done today

A materials table lists the best reported value for each property.
Density, strength, cost. No column for *how* that value was achieved.

### The 625 kg/m³ error, in full

v1 recorded PHA's best foam density as **625 kg/m³** and declared a
**10.4× gap** to the requirement. That killed PHA as a candidate.

That figure is real. It is the record for scCO₂-assisted **extrusion**
of PHBV, from a real paper about a real polymer. But bead-foaming a
different comonomer of the same family reaches an expansion ratio
above 20 — **62.5 kg/m³**. The real gap was **0.9×**.

**Nothing about the 625 was false. The table simply had no column for
the process, so there was nothing to check it against.**

Note also that the *cheapest* PHA process and the *best* PHA process
are not the same process. Reporting only one is how v1 went wrong.

### The second instance of the same bug

It happened again, with starch. A density of **22 kg/m³** from a
patent was paired with a strength of **80–95 kPa** from a USDA study
— whose own note said those foams were **2–3× denser than EPS**. Two
numbers from two different materials, read as one material.

The fix is a `PAIRED_RECORDS` structure and a `derate_strength()`
function: a strength figure may only be used with the density it was
measured at, or it must be derated. Starch at a real 22 kg/m³ gives
**39.9–47.3 kPa** — which clears the 24.5 kPa transit requirement and
**fails** the 73.6 kPa creep-safe one.

### The third: the mechanics model rejected the incumbent

Gibson–Ashby **open-cell** collapse:

```
σ*/σ_ys = C (ρ*/ρs)^1.5          C ≈ 0.3
```

EPS at 15 kg/m³ → **20.5 kPa**, below the 24.5 kPa requirement. The
model says the material fruit is *actually packed in today* does not
work. That is a model failure, not a finding.

Cause: EPS is **closed-cell**, and the open-cell form omits face
stretching, which is linear in relative density and dominates at low
density. The closed-cell form:

```
σ*/σ_ys = C1 φ^1.5 (ρ*/ρs)^1.5 + C2 (1−φ)(ρ*/ρs) + (p0 − p_atm)/σ_ys
```

gives **80.6 kPa**, agreeing with the published 70–90 kPa. The
open-cell form **understates by 3.9×**.

> **Rule learned:** use the open-cell form to set a conservative
> *target*; never to *screen* a closed-cell foam. And always run your
> mechanics model on the incumbent first. If it rejects the thing that
> already works, the model is wrong.

### How we do it

A `PROCESSES` / `ROUTES` table where every density record names its
process, its cell structure, its temperature and its caveat — and a
record **cannot be filed without a process**.

| material | lightest foam | by what process | cost to run | meets 66.7? |
|---|---:|---|---:|---|
| **thermoplastic starch** | 22 kg/m³ | water-blown twin-screw extrusion | **1.8/10** | yes |
| **PHA, as P(3HB-co-4HB)** | 62.5 kg/m³ | scCO₂ bead foam, batch | 6.5/10 | yes |
| **PLA** | 30 kg/m³ | steam-chest bead moulding | 6.8/10 | yes |
| *EPS — incumbent* | *15 kg/m³* | *steam-chest* | *6.8/10* | — |

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 1: materials and processes chosen TOGETHER.

1. tools/use_to_material/design/process.py
   A PROCESSES table and a ROUTES table. Every density record MUST
   carry: process name, density_kgm3, cell structure (open/closed),
   temperature, the basis (what paper or product it comes from), a
   caveat field, and a source. Make it impossible to add a density
   without a process -- raise if the process key is missing.
   opex_score(route) scores cost to RUN out of 10 from inputs, heat,
   pressure and batch-vs-continuous. Not capital cost.

   Seed it with:
   - thermoplastic starch, water-blown twin-screw extrusion, 22 kg/m3
   - PHA P(3HB-co-4HB), scCO2 bead foam batch, 62.5 kg/m3
   - PLA, steam-chest bead moulding, 30 kg/m3 (Synbra BioFoam E-PLA)
   - EPS, steam-chest, 15 kg/m3, the incumbent

   In the module docstring, record this failure in full: version 1 of
   this tool filed PHA's best foam as 625 kg/m3 and declared a 10.4x
   gap. 625 is the record for scCO2-assisted EXTRUSION of PHBV; bead
   foaming reaches an expansion ratio over 20, i.e. 62.5 kg/m3. The
   real gap was 0.9x. Nothing about 625 was false -- the table had no
   column for the process.

2. tools/use_to_material/design/targets.py
   Gibson-Ashby foam mechanics.
   - collapse_stress(solid_yield_mpa, foam_density, solid_density, c)
     open-cell: sigma*/sigma_ys = C (rho*/rho_s)^1.5, C = 0.3
   - collapse_stress_closed(...) with C1=0.3, C2=0.4, phi=0.7, adding
     the face-stretching term (linear in relative density) and the gas
     pressure term
   - collapse_stress_auto(material, ...) which looks up the cell
     structure and RAISES KeyError if it is unknown -- never guess
   - sanity_check_incumbent(): run both forms on EPS at 15 kg/m3 and
     compare against the published 70-90 kPa. Report the
     understatement factor.
   - PAIRED_RECORDS and derate_strength(): a strength figure may only
     be used with the density it was measured at. Seed with the starch
     case: 22 kg/m3 comes from patent US7638560B2, while the 80-95 kPa
     figure comes from a USDA study whose own note says those foams
     were 2-3x denser than EPS. Deriving starch's strength AT 22 kg/m3
     must give roughly 40-47 kPa.

3. tools/use_to_material/materials.py, match.py, choose.py
   Load a material library, check each material against each spec
   requirement, and print a table of pass/fail with an evidence grade
   (measured / unknown_feasible / unknown). Allow "unknown" to pass
   as unknown_feasible IF the material is documented as foamable at
   all, even for another application -- but never silently.
   choose.py is a CLI: --spec, --out, --include-incumbent.

Tests to write: EPS open-cell must FAIL the requirement and
closed-cell must PASS and land inside 70-90 kPa; collapse_stress_auto
must raise for an unknown cell structure; derate_strength on starch
must not return the undierated 80-95 kPa. Run pytest and show me.
```

### How to verify your output

```bash
python -m tools.use_to_material.choose --spec fruit_foam \
    --out results/u2m_fruit_foam.md --include-incumbent
pytest tests/use_to_material/test_process.py tests/use_to_material/test_closed_cell.py -v
```

1. **Run the model on the incumbent.** EPS closed-cell must land in
   70–90 kPa. If your model rejects EPS, your model is wrong — fruit
   is packed in it today.
2. **Try to file a density with no process.** It must raise.
3. **Check the cheapest process and the best process are listed
   separately.** For PHA they are different.

### What good looks like

```
expanded polystyrene (EPS)         RULED OUT  5/7 passed  measured
PHA / PHBV foam                    candidate  4/7 passed  unknown_feasible
PLA foam                           candidate  6/7 passed  unknown_feasible
thermoplastic starch foam          candidate  6/7 passed  unknown_feasible
```

Three materials clearing every hard requirement — three more than v1
had. EPS is "ruled out" on end-of-life, which is correct and is why
you are doing this at all.

### What failure looks like

| symptom | what went wrong |
|---|---|
| one material has a huge gap and is dropped | check the **process** behind its record — this is the 625 bug |
| the model rejects the incumbent | wrong cell-structure form; open-cell understates by ~3.9× |
| a strength and a density from different papers | the paired-record bug; derate or discard |
| only the best process listed | the cheapest and best are rarely the same |
| everything passes | your requirements are too loose, or `unknown` is passing silently |

### Tutorials — Stage 1

| topic | link |
|---|---|
| Polymer structure and properties, free and excellent | [PSLC Macrogalleria](https://pslc.ws/macrog/index.htm) · [crystallinity](https://pslc.ws/macrog/crystal.htm) |
| Cellular solids, foams, Gibson–Ashby | [DoITPoMS teaching library](https://www.doitpoms.ac.uk/tlplib/index.php) — and the Gibson & Ashby text *Cellular Solids* for the equations |
| Compression and density methods | **ASTM D1621**, **ASTM D1622** (search the designations) |
| Compostability standards | **AS 4736** (industrial) vs **AS 5810** (home) in Australia, **EN 13432** in the EU — [Standards Australia](https://www.standards.org.au/) |
| Arrays and tables | [NumPy beginners](https://numpy.org/doc/stable/user/absolute_beginners.html) · [pandas 10 minutes](https://pandas.pydata.org/docs/user_guide/10min.html) |

---

## Stage 2 — INVERT

**Files:** `tools/use_to_material/design/melt.py`,
`tools/use_to_material/design/foam_physics.py`,
`tools/use_to_material/design/flux.py`,
`tools/use_to_material/design/gap.py`

> This was the strongest part of v1 and the only part that caught its
> own mistake. **Make it longer, not shorter.**

### What we are doing

Running the requirement *downwards*, step by step, until it becomes a
number about a molecule:

```
66.7 kg/m³ and 73.6 kPa
   → the solid polymer must reach 19.9 MPa
   → the foam must be 94.7% air (expansion ratio Φ ≥ 18.7)
   → the comonomer must sit in a WINDOW, 10–16 mol% 4HB
   → molecular weight ≈ 1,000 kDa
   → 4HB-CoA flux, and what PhaC will polymerise
```

### How it is done today

Backwards: pick a polymer, measure it, then ask whether the
application tolerates what you got. That works, but it cannot tell you
what to *change*.

### Three things this stage found that nothing else could

**1. The comonomer is a window, not a maximum.** Below 10 mol% 4HB the
usable foaming temperature range is two degrees wide. At 30 mol% the
expansion ratio collapses below 6. Above ~50 mol% nothing foams at any
temperature. **16 mol% is chosen over 10 mol% on running cost**:
identical expansion, a ten-degree window instead of two, and it foams
20–30 °C cooler.

**2. A hypothesis refuted by its own arithmetic.** The first attempt
to set molecular weight argued from entanglement density — melt
strength rises with entanglements per chain, so demand of PHBV what a
foamable PLA has. **The numbers refuse the argument**: PHBV at 300 kDa
already has two to six times more entanglements per chain than a PLA
that foams to 30 kg/m³. If entanglement density set foamability, PHBV
would foam *better*.

> **Keep the failed derivation in the code.** It is the reason the
> project stopped chasing melt strength, and deleting it would let
> someone chase it again.

**3. The binding constraint is not the one everybody assumed.** The
strain that exists makes 12.6 mol% 4HB; the target is 16 mol%. The
obvious story is "not enough 4HB". The computation says otherwise:

| | foams at | window | crystallinity |
|---|---|---:|---:|
| **12.6 mol%** (what exists) | 116–122 °C | **6.6 °C** | 10.5% |
| **16 mol%** (the target) | 100–110 °C | **10 °C** | 2.7% |

Both reach Φ = 20 against a requirement of 18.7, so **expansion was
never in doubt**. What separates them is **1.19× the heat and a window
1.5× narrower than the 8 °C a production line needs**. The biological
ask survives — but as an operating-cost and robustness ask, which is
exactly the objective Stage 0 set.

### The mechanism, and the bound it puts on engineering

CO₂ dissolves only in the **amorphous** phase, and something must hold
the cell wall while it thins. More 4HB means more gas and less
scaffold, so the foaming window is the **overlap of two one-sided
conditions** — which is why its upper edge is sharp.

Crystallinity comes from the melting enthalpy against ΔH° = 146 J/g
for 100% crystalline P3HB. The picture reproduces **all four** measured
grades. Sweeping the single judgement parameter across every value the
data permits puts the **scaffold cliff at 16.2–27.4 mol% 4HB**.

**16 mol% sits at the very bottom edge of that range.** Safe, but with
no headroom: do not engineer past it, and build in tight composition
control rather than aiming for "more 4HB".

> *A Sanchez–Lacombe equation of state was deliberately **not** built.
> It needs a binary interaction parameter nobody has published for
> this polymer, and fitting one would produce a curve with the look of
> a first-principles result and the content of a guess — the same
> failure as the 625 kg/m³ record, in better clothes.* **Knowing which
> model not to build is a skill. Write down the refusal.**

### The gap is not a yield gap

A 23-reaction stoichiometric model, solved as a linear program, gives
a carbon yield of **0.667 at every 4HB fraction from 0 to 100%** —
exactly flat, because both monomers are C4 and both cost one glucose.
No stoichiometric ceiling, no redox wall, no ATP wall.

> **So any strain programme aimed at "improve the yield to reach
> 16 mol%" is aimed at nothing.**

What remains is where the shared acetyl-CoA pool goes — at 16 mol% the
cell must hold **CS/phaA = 0.19** — and what PhaC is willing to
polymerise, which the flux model cannot see at all. One genuine yield
term does exist: `cat2` frees an acetate per 4HB, and venting rather
than recovering it costs **7.4% of carbon yield**.

### The debugging lesson worth more than the model

The first LP was **infeasible for every 4HB fraction above zero**. A
phase-1 diagnosis with slack variables blamed **succinyl-CoA**.

It was wrong — or rather, it was answering a different question.
Phase-1 finds the *cheapest place to patch* the infeasibility, **not
the reaction that caused it**. The actual cause was transhydrogenase
modelled as irreversible (NADH → NADPH only). Isocitrate dehydrogenase
is tied to `sucD` through the TCA span, so the model was forced to
make NADPH with no way to dispose of it.

> **Record this in the source.** A diagnostic that names the cheapest
> fix will be mistaken for one that names the cause, by you, in about
> three weeks.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 2: invert the requirement down to the molecule.

1. tools/use_to_material/design/melt.py
   PHA_GRADES: four measured P(3HB-co-4HB) grades with 4HB mol%,
   melting enthalpy, foaming temperature range and expansion ratio.
   - required_expansion(max_density, solid_density=1250) -> 18.7 for
     a 66.7 kg/m3 cap
   - predict(mol_pct, max_density): interpolate between bracketing
     measured grades. Return dHm, foam temperature window, window
     width, heat lift, the expansion bracket, and a verdict. Say
     explicitly in the output when a value is INTERPOLATED rather
     than measured.
   - binding_constraint(strain_mol_pct, target_mol_pct, max_density):
     decide which of EXPANSION, PROCESS_WINDOW or TEMPERATURE actually
     separates the strain we have from the one we want. Return the
     heat ratio and window ratio. Use 8 C as the minimum window a
     production line needs and 115 C as the comfort line.

   In the docstring, record a REFUTED hypothesis and keep it: melt
   strength was argued to need ultra-high molecular weight via
   entanglement density, but PHBV at 300 kDa already has 2-6x more
   entanglements per chain than a PLA that foams to 30 kg/m3. The
   argument is refuted by its own numbers. Do not delete it.

2. tools/use_to_material/design/foam_physics.py
   DHM_100_PCT_P3HB = 146.0 J/g.
   - crystallinity(dHm) and amorphous_fraction()
   - explain_window(): the window is the OVERLAP of two one-sided
     conditions -- enough dissolved CO2 (amorphous phase) and enough
     crystalline scaffold to hold the cell wall. That is why the upper
     edge is sharp.
   - validate(): check the picture reproduces all four measured grades
   - scaffold_cliff(min_chi=0.015) and cliff_sensitivity(): sweep the
     judgement parameter across every value the data permits and
     report the RANGE of cliff positions, not a single number.
   In the docstring, state that a Sanchez-Lacombe equation of state
   was deliberately NOT built, because it needs a binary interaction
   parameter nobody has published for this polymer and fitting one
   would look like a first-principles result and be a guess.

3. tools/use_to_material/design/flux.py
   A ~23-reaction core stoichiometric model of glucose -> 3HB-CoA and
   4HB-CoA via sucD/4hbD/cat2, solved with scipy.optimize.linprog
   (method="highs"). Entner-Doudoroff, not glycolysis -- C. necator
   lacks PFK. Include a REVERSIBLE transhydrogenase.
   - solve(frac_4hb, recover_acetate=True), ceiling(), yield_curve()
   - partition_target(): the CS/phaA flux ratio needed at 16 mol%
   - acetate_penalty(): cat2 releases free acetate; venting it costs
     carbon yield

   IMPORTANT, put this in the docstring: the first version of this
   model was infeasible for every 4HB fraction above zero. A phase-1
   diagnosis with slack variables blamed succinyl-CoA. That was the
   CHEAPEST PLACE TO PATCH, NOT the reaction that caused it. The real
   cause was transhydrogenase modelled irreversible, which forced
   NADPH production with no disposal route. Record that phase-1 names
   the cheapest fix, not the cause.

4. tools/use_to_material/design/gap.py
   GAPS: for each candidate material, the remaining gap, its factor,
   its ROOT CAUSE, and the routes that might close it -- each marked
   biological or not, and whether it closes the gap proven/unproven.

Tests: carbon yield must be flat at 0.667 across every 4HB fraction;
binding_constraint(12.6, 16.0, 66.7) must return PROCESS_WINDOW, not
expansion; the cliff sweep must return a RANGE; the flux docstring
must contain the phase-1 lesson. Run pytest and show me.
```

### How to verify your output

```bash
pytest tests/use_to_material/test_melt.py tests/use_to_material/test_foam_physics.py \
       tests/use_to_material/test_flux.py -v
```

1. **The yield curve must be flat.** If it slopes, you have an
   accidental asymmetry between the two C4 monomers.
2. **The crystallinity picture must reproduce all four measured
   grades**, not three.
3. **The cliff must be a range, not a number.** A single cliff
   position means you fixed the judgement parameter and hid it.
4. **`binding_constraint` must return `PROCESS_WINDOW`.** If it
   returns `EXPANSION`, you are testing a variable that two published
   results already bracket.

### What good looks like

```python
predict(12.6, 66.7)
# dhm_jg 15.3 · foam_temp_c (115.9, 122.5) · window_width_c 6.6
# expansion_verdict 'PASS (both ends of the bracket pass)'

binding_constraint(12.6, 16.0, 66.7)
# binding_constraint 'PROCESS_WINDOW' · window_ratio 1.52
# biology_still_justified True
```

### What failure looks like

| symptom | what went wrong |
|---|---|
| the binding constraint is expansion | both grades already reach Φ 20; you are measuring something settled |
| the LP is infeasible everywhere | check transhydrogenase reversibility before trusting phase-1 |
| phase-1 named a metabolite and you fixed that | it named the cheapest patch, not the cause |
| the yield rises with 4HB fraction | a stoichiometry error — both monomers are C4 |
| you built a Sanchez–Lacombe EoS | you fitted an unpublished parameter and made a guess look rigorous |
| the failed hypothesis was deleted | someone will chase melt strength again |

### Tutorials — Stage 2

| topic | link |
|---|---|
| DSC, melting enthalpy and crystallinity | [Macrogalleria: DSC](https://pslc.ws/macrog/dsc.htm) · [crystallinity](https://pslc.ws/macrog/crystal.htm) |
| Linear programming in Python | [`scipy.optimize.linprog`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html) · [SciPy optimize tutorial](https://docs.scipy.org/doc/scipy/tutorial/optimize.html) |
| Flux balance analysis properly | [COBRApy](https://cobrapy.readthedocs.io/en/latest/) · [getting started](https://cobrapy.readthedocs.io/en/latest/getting_started.html) |
| Metabolic pathway maps | [KEGG pathways](https://www.genome.jp/kegg/pathway.html) · [MetaNetX](https://www.metanetx.org/) · [Rhea API](https://www.rhea-db.org/help/rest-api) |

---

## Stage 3 — LOCATE

**Files:** `tools/use_to_material/design/pathway.py`,
`tools/use_to_material/design/hosts.py`,
`tools/use_to_material/route.py`

### What we are doing

Naming the genes, the host, and the gap between what is published and
what the material needs — **weighted by the objective set in Stage 0**.

### How it is done today

Pick the best-studied host, cite the highest published titre, move on.
The objective arrives later and silently contradicts the choice.

### How we do it

Four **verified** accessions that make 4HB **from sugar**, not from a
bought precursor:

| gene | accession | role |
|---|---|---|
| `sucD` | P38947 | succinate semialdehyde dehydrogenase |
| `4hbD` | P38945 | 4-hydroxybutyrate dehydrogenase |
| `cat2` | P38942 | 4HB-CoA transferase |
| `phaC` | P23608 | PHA synthase (native) |

Published glucose-only strains reach **11.1–12.6 mol%** against a
16 mol% target — a **1.27× gap**, and a mitigable one.

**Feeding γ-butyrolactone closes it immediately.** It is excluded **on
input cost, not on biology**, and the code says so rather than
pretending the route does not work. Keep it as the de-risking control:
it proves the foam while the strain work proceeds.

**With running cost weighted, Halomonas overtakes C. necator** on
non-sterile operation alone. The trade is a thinner genetic toolkit,
which matters when you are importing three heterologous genes. Note
this is Stage 0's objective reaching into Stage 3 and changing the
answer — which is exactly why the objective belongs first.

### Verify every accession against its own record

In the sibling project, **five of eight** literature mutations did not
exist in the protein they had been assigned to, because the accessions
came from papers about a different organism. Two 2025 reviews present
mutations from *Aeromonas caviae* PhaC and *Pseudomonas* sp. 61-3
PhaC1 as *C. necator* results. They are not.

> **An accession is a claim, not a fact.** Fetch it, and check the
> residue the paper names is actually that residue in that sequence.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 3: pathway, genes and hosts.

1. tools/use_to_material/design/pathway.py
   The 4HB-from-sugar route: sucD (P38947), 4hbD (P38945), cat2
   (P38942) and native phaC (P23608).
   Write a verification script that FETCHES each accession from the
   UniProt REST API (https://rest.uniprot.org/uniprotkb/<acc>.json)
   and checks organism, length and protein name against what we
   assert. Send a plain User-Agent. Never send my email or any
   personal detail.
   For every literature mutation we might use, check the named
   position actually holds the named residue in that sequence, and
   ABORT if it does not -- a partial match is worse than none.
   Save the fetched records to data/ so the check is reproducible.

2. tools/use_to_material/design/hosts.py
   Rank C. necator, Halomonas and any other plausible host AGAINST
   THE STAGE 0 OBJECTIVE, which is operating cost. Score sterility
   requirement, growth rate, genetic toolkit depth, tolerance, and
   whether the 4HB route is published in it. Show that weighting
   running cost makes Halomonas overtake C. necator on non-sterile
   operation, and state the trade-off (thinner toolkit, and we are
   importing three heterologous genes).

3. Extend design/gap.py with the mitigation routes for the 1.27x gap,
   each marked biological or not and proven or unproven:
   - tune sucD/4hbD/cat2 expression balance (biological, unproven)
   - block 4HB-CoA degradation (biological, unproven)
   - engineer PhaC specificity toward 4HB-CoA (biological, unproven)
   - feed gamma-butyrolactone (NOT biological, PROVEN) -- excluded on
     input cost, not on biology. Say that explicitly; it is how
     commercial P(3HB-co-4HB) is made and it is the de-risking control
   - accept 12.6 mol% and foam it anyway

Tests: the accession check must pass with an empty disagreement list;
a deliberately wrong residue assertion must raise; the GBL route must
be recorded as closes_gap=True and excluded on cost rather than
deleted. Run pytest and show me.
```

### How to verify your output

1. **The accession check returns an empty list.** Anything else means
   a gene is not what you think it is.
2. **A deliberately wrong residue must abort**, not warn.
3. **The excluded route is still in the file**, with the reason. A
   route deleted for cost looks, six months later, like a route that
   does not work.

### What good looks like

Four accessions verified, a 1.27× gap with five named mitigations, and
a host ranking that visibly changes when you change the objective
weight.

### What failure looks like

| symptom | what went wrong |
|---|---|
| accessions taken from a review and not fetched | this is the five-of-eight error |
| a mutation's position does not hold that residue | wrong organism; abort, do not adjust |
| the host was chosen before the objective | Stage 0 exists to prevent exactly this |
| GBL deleted rather than excluded-with-reason | you have hidden the control experiment |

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

**Files:** `targets/*.yaml`, `src/objectives.py`,
`src/structure_zones.py`, and the scoring arms

> **Note the order: calibrate, *then* rank.** v1 ranked first and
> discovered afterwards that its filter passed 92% of everything.

### What we are doing

Taking a protein target, checking whether anything we own can actually
score the property we care about, and only then producing a shortlist.

### How it is done today

Run a stability predictor, take the top 20, order them. The objective
is never written down because the tool implies it, and the filter is
never calibrated because there is nothing obvious to calibrate against.

### The calibration gate, and the most useful result in the project

> Calibrated against the only published thermostabilisation of this
> enzyme family, the sequence-model damage filter passes **92% of all
> substitutions**. The published mutation — the one that **works** —
> sits in the **8th percentile**, among the worst substitutions the
> model can imagine.

That is consistent with the parent benchmark, not contrary to it. A
sequence model separates damaging from harmless *on average*, and
fails exactly where engineering is interesting: at conserved
functional positions, where a substitution damages the natural
function and helps the engineered one.

Two findings point the same way:

- the **structural** ranker agrees the published winners are
  stabilising, but *barely* (−0.03, −0.06) while its own top picks
  score −1.3. Both published winners work by improving **subunit-core
  packing**, and the model is looking at a single subunit. Its
  agreement is weaker evidence than it appears.
- **the pipeline's own exclusion zones would have forbidden both of
  them.** They sit inside the substrate zone.

> **Rule:** if there is no calibration set, or the honest threshold
> passes more than 90% of everything, the arm is **unscoreable**. Emit
> a **design space**, not a ranking.

### The objective-fidelity gate

Two protein arms reached this stage. **Only one is orderable.**

| arm | real objective | verdict |
|---|---|---|
| **L-LDH** `F8RPR7` | thermostability — ferment hotter, spend less on cooling | **order, with caveats** |
| **PhaC** `P23608` | 4HB-CoA substrate specificity | **do not order** — scored against the wrong property |

`src/objectives.py` implements `stability` only. So `phac_cnecator.yaml`
carries `objective: stability` with `objective_is_placeholder: true`
and a comment calling it *"the only dishonest line in this file"*.
Without that flag it would have shipped an order package scoring
variants for a property nobody asked about.

### Two structural traps worth knowing

**The dead mutant.** PDB `5T6O` is the **C319A** mutant — Cys319 is the
catalytic nucleophile, mutated to alanine to trap the enzyme for
crystallography. 379 of 380 observed residues match the wild type; the
single mismatch is the catalytic residue. **Any pipeline reading
residue identities off that file thinks the wild type has alanine
there.** It does not. Also: 209 of PhaC's 589 residues are in no
crystal structure at all, so a third of the protein was never
structurally screened.

**The gate hole.** An exclusion zone protected residue 267 from being
*mutated* — but not from being recruited as a **bonding partner** for
a designed salt bridge. Molecular dynamics then showed three of the
interface designs formed their bridge **within one chain** instead of
across the interface, which is not what was designed:

| design | partner as designed | partner observed | occupancy | as designed? |
|---|---|---|---:|---|
| S51E | R20 | ARG20 chain 0 | 76.2% | **yes** |
| T281K | E267′ | GLU267 **chain 1** | 45.6% | **yes** |
| A274R | D278′ | ASP278 **chain 0** | 100.0% | **no — intra-chain** |
| Q24K | E28 | GLU28 chain 0 | 26.8% | yes |

A274R forms the strongest bridge in the set and it is the wrong one.
The two candidate partners are 0.6 Å apart, so the position is simply
**undesignable** — no mutation there can choose between them.

### The optional extension: a genomic language model

If you want to add Evo 2 (see the NVIDIA step in *Accounts*), it
belongs **here** and it belongs behind the same calibration gate. Do
not add it to get a second opinion from a bigger model; add it only if
you can state what it would take for it to be *wrong*.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Continue the use-to-material tool. Test-first.

Build Stage 4: calibrate BEFORE you rank.

1. A target YAML per protein arm, in targets/, carrying:
   name, description, objective, objective_is_placeholder,
   real_objective, sequences (fasta + key), structure (cif, pdb_id,
   chain, numbering_offset, min_identity, catalytic_residues,
   annotated_sites, mutated_in_structure), zones, background,
   calibration mutations, mechanisms.

   RULES, and they matter more than the schema:
   - If our scoring code cannot optimise the real objective, set
     objective_is_placeholder: true and write real_objective. Say in
     a comment that this is the dishonest line in the file.
   - DERIVE numbering_offset by aligning the PDB SEQRES against the
     UniProt sequence AND confirming against the UniProt Chain
     feature. Two independent anchors. Abort below 0.90 identity.
     An earlier run in this project matched 500 of 7600 positions at
     a WRONG offset purely by coincidence.
   - If the structure is a mutant, say so in capitals. 5T6O is the
     C319A catalytic-nucleophile trap: 379 of 380 observed residues
     match wild type and the one mismatch is the catalytic cysteine.
   - Record how much of the protein has NO structure at all.

2. A calibration module that, before any ranking:
   - loads the published mutations known to improve this property
   - scores ALL possible single substitutions
   - reports what fraction of substitutions the filter passes, and
     what percentile the published winners land in
   - if the pass rate is above 90%, or there are fewer than ~3
     calibration points, declare the arm UNSCOREABLE and emit a
     DESIGN SPACE instead of a ranking. Make this a hard gate, not a
     warning.

3. A zone module that computes exclusion zones from the coordinates
   (metal, substrate, interface, reach radii) and reads residue
   identities from the COORDINATE file, not from a derived CSV.
   Known hole to close: an excluded residue must ALSO be excluded
   from being recruited as a designed bonding PARTNER, not only from
   being mutated.

Tests: a target with objective_is_placeholder must not produce an
order package; a filter passing >90% must return UNSCOREABLE; a
deliberately wrong numbering offset must abort rather than return a
partial match. Run pytest and show me.
```

### How to verify your output

1. **Calibrate before you look at any ranking.** If you read the
   ranking first you will believe it.
2. **Check the pass rate.** Above 90% means the filter is not
   filtering.
3. **Check where the published winner lands.** If it is in the bottom
   decile, your model cannot see what you are trying to do — and that
   is a *finding*, not a bug.
4. **Run your exclusion zones against your own designs.** If the zone
   would have forbidden a mutation that is known to work, say so.

### What good looks like

An arm that **refuses to produce a ranking** and emits a design space
instead — plus a one-line explanation a supervisor can check.

### What failure looks like

| symptom | what went wrong |
|---|---|
| a confident top-20 list | you did not calibrate; v1 did this |
| filter passes 92% and you ranked anyway | the threshold is decorative |
| residue identities read off a derived CSV | read the coordinates |
| 98% structure identity accepted silently | that 2% may be the catalytic residue |
| a designed salt bridge forms intra-chain | the partner was never excluded — the gate hole |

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

Writing the decisive experiment — **stop rule first, both ways** —
and then the order package.

### How it is done today

"Further work is required." A supervisor cannot resource that and a
student cannot finish it.

### The stop rule had to be rewritten, and that is the lesson

The first draft said: *"if expansion beats 15, there is no biological
gap."* It was decided **before the autoclave was switched on**, and it
tested a variable that was never in doubt — the 10 mol% grade reaches
Φ 20 and the 16 mol% grade reaches Φ 20, against a requirement of
18.7. A composition between them is **bracketed by two published
passes**. The rule would have cancelled the project for the wrong
reason.

**What actually separates the strain we have from the one we want is
the process window** (see Stage 2). So:

**The corrected experiment.** Same three weeks, same autoclave.
Bead-foam the 11–12.6 mol% strain at 90 bar across **five temperatures
from 105 to 135 °C** and map the band over which expansion stays
above 18.7.

**The corrected stop rule, both ways:**

- band **≥ 8 °C wide with its floor ≤ 115 °C** → the strain you have
  is good enough. **No biological gap. Cancel the strain work.**
- band **< 5 °C, or floor > 120 °C** → raising 4HB to 16 mol% on
  glucose **is** the project, justified on heat cost and scrap rate
  with your own numbers.
- anything between → repeat at 2 °C spacing before deciding.

Peak expansion is still reported. **It decides nothing.**

> **Write the stop rule before the experiment, and write both
> branches.** A one-sided rule is not a decision; it is a hope. And
> make sure it tests the variable that is actually in doubt — the
> first version of this one did not, and it survived review because
> nobody asked what the other outcome would mean.

### The zeroth experiment: buy before you build

Before any fermenter, buy three foams — EPS, Synbra BioFoam E-PLA, and
starch loose-fill — and measure them: density (ASTM D1622), cell
structure by imaging, compression (ASTM D1621, to ≥30% strain,
recording 10% and 25%), then 7 days at 90% RH over saturated K₂SO₄ and
re-test. This calibrates your whole mechanics model against three real
materials for the price of postage, and it is the fastest way to find
out your model rejects the incumbent.

### The strain, as something you could order

`sucD` (P38947), `4hbD` (P38945), `cat2` (P38942) and native `phaC`
(P23608) in *C. necator* or *Halomonas*, with **seven ranked
interventions**, each declaring whether it is published for this
purpose, published for a related one, derived from our own model, or
merely **proposed**.

Two warnings travel with it:

- **attenuating the thiolase raises 4HB *percentage* while cutting
  total titre.** Composition and titre must always be measured
  together, or you will celebrate a worse strain.
- **PhaC specificity falls under the objective-fidelity gate**, so it
  is a wet-lab screen, not a design task.

### ▶ Paste into Claude Code

```text
Read CLAUDE.md. Finish the use-to-material tool. Test-first.

Build Stage 5: the decisive experiment and the order package.

1. Extend tools/use_to_material/design/gap.py with a decision
   experiment and a TWO-SIDED stop rule.
   - stop_rule_tests must name the VARIABLE being tested, as a tuple
     of field names, so a test can assert the rule tests the binding
     variable and not something already settled
   - keep the superseded rule in a `superseded_stop_rule` field with
     a note saying why it was wrong: it tested expansion, which two
     published grades already bracket, and it was written before the
     experiment ran
   - the rule must have a high branch, a low branch and a middle
     branch, and the HIGH branch here must be "cancel the strain
     work", because an experiment whose likely outcome cancels work
     is the most valuable kind

2. tools/use_to_material/design/strain.py
   CONSTRUCT: the four genes with accessions.
   INTERVENTIONS: seven ranked moves, each with a provenance class --
   published_for_this / published_related / model_derived / proposed.
   ORDER: the recommended sequence.
   Carry two warnings explicitly: attenuating the thiolase raises 4HB
   percentage while cutting titre, so composition and titre must be
   measured together; and PhaC specificity is gated, so it is a
   wet-lab screen not a design task.
   plan() and summarise().

3. docs/protocol_zeroth_experiment.md
   A buy-and-measure protocol a student can run before touching a
   fermenter: purchase EPS, a commercial E-PLA bead foam and starch
   loose-fill; measure density (ASTM D1622), image the cell structure,
   compress to >=30% strain recording 10% and 25% (ASTM D1621),
   calibrate the closed-cell phi parameter, then 7 days at 90% RH over
   saturated K2SO4 and re-test. Include a table of what each possible
   result MEANS for the model.

4. results/order_package_v2/ with constructs.csv, plate_map.csv and a
   README explaining what each construct tests and what a negative
   result would look like.

Tests: every stop rule must have three branches; stop_rule_tests must
name the binding variable; every intervention must declare a
provenance class; the superseded rule must still be present. Run
pytest and show me.
```

### How to verify your output

1. **Read the stop rule and ask: what would make me stop?** If both
   branches lead to more work, it is not a stop rule.
2. **Check it tests the binding variable** from Stage 2, not a settled
   one.
3. **Check every intervention declares its provenance.** "Proposed"
   is an honest label; an unlabelled proposal is not.
4. **Check the superseded rule is still there.** A silently replaced
   rule cannot be audited.

### What good looks like

A three-week experiment with a named temperature range, a named
threshold, and a branch that says **cancel the strain work**.

### What failure looks like

| symptom | what went wrong |
|---|---|
| one-sided stop rule | a hope, not a decision |
| the rule tests expansion | already bracketed by two published passes |
| every outcome leads to more work | you cannot stop, so you have not planned |
| interventions with no provenance | your proposals read as published results |
| no zeroth experiment | you will calibrate your model against nothing |

### Tutorials — Stage 5

| topic | link |
|---|---|
| Compression and density methods | **ASTM D1621**, **ASTM D1622**, **ASTM D6226** (open-cell content) — search the designations |
| Compostability | **AS 4736** industrial vs **AS 5810** home vs **EN 13432** — [Standards Australia](https://www.standards.org.au/) |
| Transport/packaging testing | **ASTM D4169** and ISTA procedures |
| Keeping a reproducible record | [Pro Git](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup) · [pytest](https://docs.pytest.org/en/stable/getting-started.html) |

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

One tool join matched **7% of its rows by coincidence** and produced a
complete, plausible, entirely fictitious shortlist. Nothing looked
wrong.

### 2. Calibration gate

If there is no calibration set, or the honest threshold passes more
than 90% of everything, the arm is **unscoreable**. Emit a design
space, not a ranking.

### 3. Objective-fidelity gate

If the property being scored is not the property the chain asked
about, **no deliverable**. Not hypothetical: one arm declares
`objective: stability` as a placeholder because that is the only
objective implemented, and it nearly shipped an order package.

---

## Back-edges: when a later stage overturns an earlier one

| correction | direction | effect |
|---|---|---|
| process table corrected the material record | 1 → 1 | 625 kg/m³ → **62.5**; gap 10.4× → **0.9×** |
| paired-record check corrected starch | 1 → 1 | 80–95 kPa → **39.9–47.3 kPa** at a real 22 kg/m³ |
| closed-cell mechanics corrected the model | 1 → 1 | EPS 20.5 → **80.6 kPa**; the model had rejected the incumbent |
| derived requirements corrected the verdict | 0 → 2 | both hard numbers were guesses |
| the window computation corrected the stop rule | 2 → 5 | the experiment was testing a settled variable |
| calibration corrected the ranking | 4 → 4 | filter passes 92%; ranking withdrawn |

**Two rules make back-edges safe:**

1. **The superseded number stays visible.** A chain that quietly
   replaces its own numbers teaches nothing and cannot be audited.
2. **Every correction gets a regression test pinned to it.** A finding
   that lives only in prose will be overwritten by the next person who
   needs it to be untrue. That happened in the sibling project: a
   measured negative sat in a comment, and a module written months
   later ignored it.

**When a later stage overturns an earlier one, tests you wrote
yesterday will fail. That is correct.** Rewrite them around the new
answer, and leave a comment saying what they used to assert and why it
changed.

---

## A two-week plan

| day | what you do | what you should have |
|---|---|---|
| 1 | environment, accounts, `CLAUDE.md`, Stage 0 spec validation | a spec that refuses to load when a source is missing |
| 2 | Stage 0 derived requirements + sensitivity | two hard numbers you can defend to an engineer |
| 3 | Stage 1 process table | no density can be filed without a process |
| 4 | Stage 1 Gibson–Ashby, open **and** closed cell | the model agrees with EPS |
| 5 | Stage 1 paired records, material screen | three candidates, EPS ruled out on end-of-life |
| 6 | Stage 2 melt window and expansion | Φ ≥ 18.7, and the 10–16 mol% window |
| 7 | Stage 2 foam physics, the scaffold cliff | a cliff **range**, not a number |
| 8 | Stage 2 flux LP | a flat 0.667 yield, and the phase-1 lesson written down |
| 9 | Stage 3 accessions, verified by fetch | an empty disagreement list |
| 10 | Stage 3 hosts weighted by the objective | the ranking changes when the weight changes |
| 11 | Stage 4 targets, offsets derived twice | placeholder flags set honestly |
| 12 | Stage 4 **calibration** | a 92%-pass filter and a withdrawn ranking |
| 13 | Stage 5 stop rule, both branches, then the strain | an experiment that can end |
| 14 | the write-up and the supervisor conversation | below |

**Commit after every stage.** You will want the before and the after.

---

## Taking it to a supervisor

Do not open with the answer. Open with a correction.

> "I built a tool that goes from a packaging requirement to a gene.
> The first version said PHA's best foam was 625 kg/m³ and the gap was
> ten-fold, so I dropped PHA. Then I added a stage that forces every
> density record to name the process that achieved it, and it turned
> out 625 is the record for *extrusion* — bead foaming reaches
> 62.5 kg/m³ and the real gap was 0.9×. The number wasn't false; my
> table just had no column to check it against.
>
> Two more things fell out of that. My mechanics model was rejecting
> EPS — the material fruit is actually packed in — because I'd used
> the open-cell equation on a closed-cell foam, which understates by
> about four-fold. And when I calibrated my variant filter against the
> only published thermostabilisation of that enzyme family, it passed
> 92% of all substitutions and put the mutation that *works* in the
> 8th percentile. So I withdrew the ranking and reported a design
> space instead.
>
> What I'd like to run is three weeks on an autoclave. The strain that
> exists makes 12.6 mol% 4HB and the target is 16. Everyone assumes
> that's a yield problem — but a stoichiometric model gives a flat
> 0.667 carbon yield at *every* 4HB fraction, so there's no yield
> ceiling to improve. What actually separates them is the process
> window: 6.6 °C versus 10, and 1.19× the heat. I've written the stop
> rule both ways, and one branch cancels the strain work."

**Why this works.** It shows you can be wrong in public, that you
check your own sources, that you know what your tools cannot do, and
that you designed an experiment that can **end**. Those four things
separate a student who will be useful in a lab from one who will need
supervising.

**Have ready:** the before/after numbers, the calibration percentile,
the flat yield curve, and a one-line answer to *"what would make you
abandon this?"*

---

## Troubleshooting

| symptom | likely cause | fix |
|---|---|---|
| `ModuleNotFoundError: tools` | wrong working directory | run from the repo root |
| spec loads with a missing field | validation is advisory | make it `raise` |
| the model rejects the incumbent | open-cell equation on a closed-cell foam | use `collapse_stress_closed`; it understates by ~3.9× |
| LP infeasible at every 4HB fraction | transhydrogenase modelled irreversible | make it reversible; do not patch what phase-1 names |
| the ranking looks great | you have not calibrated | calibrate first, always |
| offset matches ~7% of positions | coincidental alignment | two independent anchors; abort below 0.90 |
| a residue is alanine and should not be | you are reading a trap mutant (5T6O is C319A) | check `mutated_in_structure` |
| tests fail after you fix something upstream | **working as designed** | rewrite them and say why |
| HF model download fails | no token, or no disk | check `.hf_token`; ESM-2 650M is ~2.6 GB |
| Claude Code invents a number | your `CLAUDE.md` is not being followed | ask it to list every constant and label the estimates `conf: low` |

---

## Glossary

| term | meaning |
|---|---|
| **4HB** | 4-hydroxybutyrate, the comonomer; P(3HB-co-4HB) is the copolymer |
| **bead foam vs extrusion foam** | two processes with densities an order of magnitude apart — the distinction that broke v1 |
| **closed vs open cell** | whether cell walls are intact. Closed cells carry load by face stretching, which dominates at low density |
| **creep-safe** | the sustained-load requirement, ~3× the transit requirement |
| **expansion ratio Φ** | solid density ÷ foam density. The cap here needs Φ ≥ 18.7 |
| **Gibson–Ashby** | the standard scaling laws for cellular solids |
| **objective-fidelity gate** | refuse to ship if you scored a property nobody asked about |
| **namespace gate** | check every imported fact against its primary object; a partial match aborts |
| **phase-1 LP diagnosis** | finds the cheapest place to patch an infeasibility, **not** the cause |
| **provenance class** | published-for-this / published-related / model-derived / proposed |
| **scaffold cliff** | the 4HB fraction above which there is too little crystallinity to hold a cell wall: 16.2–27.4 mol% |
| **`conf`** | high (primary source checked), med (review), low (unverified hypothesis) |

---

## What this tool does not do

- **It does not predict a foam.** It predicts a *window* and tells you
  where to point an autoclave.
- **It does not rank variants.** On the arms tested, it refuses to —
  and the refusal is the result.
- **It does not know whether the cells survive expansion.**
  Elongational viscosity coupled to crystallisation over seconds is
  outside everything here.
- **It cannot settle PhaC specificity.** That is a wet-lab screen,
  gated.
- **Every property value is indicative until you replace it with a
  cited measurement.** Do that before showing it to anyone.
