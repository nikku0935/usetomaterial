"""Materials, processes and the record table. A record cannot be filed
without the process and the medium it was measured in.

THE TRAP THIS MODULE EXISTS TO PREVENT
    A water capacity measured in distilled water and filed with no medium
    looks like a strong candidate and is the WRONG number for a pad that
    carries fertiliser salts and sits on damp soil. Superabsorbent gels are
    widely reported to hold far less in salty solutions than in distilled
    water (conf: low, prior knowledge: find a primary source before relying
    on it). Nothing about such a record is false. The table simply had no
    column for the MEDIUM, so there was nothing to check it against.

    The same shape of error, in the earlier fruit-foam project, filed a
    foam density with no column for the process that achieved it. This
    module therefore REFUSES a record with no process or no medium.

CLAUDE.md rules applied here
    - Every seeded property value is None. No number is invented. A missing
      number you can see is safe; a guessed one you cannot see is not.
    - Every categorical judgement below (energy, solvents, crosslinker,
      batch) is conf: low and says where it came from.
"""
from __future__ import annotations

CONFS = {"high", "med", "low"}


class RecordError(ValueError):
    """A record was filed without the context needed to check it."""


# Every capacity or release record MUST carry all of these keys.
REQUIRED_RECORD_FIELDS = (
    "property", "value", "unit",
    "process", "medium", "medium_ec", "temperature_c",
    "geometry", "thickness_mm", "time_days",
    "basis", "caveat", "source", "conf", "note",
)
# These two must also be non-empty. The others may be None: a visible gap.
MUST_BE_NONEMPTY = ("process", "medium")

# ---------------------------------------------------------------------------
# PROCESSES: how a gel is made and loaded. Judgements are prior knowledge.
# ---------------------------------------------------------------------------
_NOTE = "prior knowledge of the process; no source fetched this session"

PROCESSES: dict[str, dict] = {
    "calcium alginate ionic gelation": {
        "description": "alginate solution gelled with a calcium salt",
        "energy": "none", "solvents": "water", "crosslinker": "ionic", "batch": True,
        "conf": "low", "note": _NOTE,
    },
    "agar thermal gelation": {
        "description": "heat to dissolve, then cool to set",
        "energy": "high", "solvents": "water", "crosslinker": "none", "batch": True,
        "conf": "low", "note": _NOTE,
    },
    "starch gelatinisation": {
        "description": "heat-gelatinise starch, then cool",
        "energy": "high", "solvents": "water", "crosslinker": "none", "batch": True,
        "conf": "low", "note": _NOTE,
    },
    "cellulose derivative crosslinking": {
        "description": "chemical or physical crosslinking of a cellulose derivative",
        "energy": "low", "solvents": "water", "crosslinker": "chemical", "batch": True,
        "conf": "low", "note": _NOTE,
    },
    "PVA freeze-thaw": {
        "description": "polyvinyl alcohol physically crosslinked by freeze-thaw cycles",
        "energy": "low", "solvents": "water", "crosslinker": "physical", "batch": True,
        "conf": "low", "note": _NOTE + "; freezing counted as low energy",
    },
    "polyacrylate chemical crosslinking": {
        "description": "commercial polyacrylate 'water crystals'; bought, not made here",
        "energy": "low", "solvents": "water", "crosslinker": "chemical", "batch": True,
        "conf": "low", "note": _NOTE + "; comparator only, manufacturing route assumed",
    },
}

# ---------------------------------------------------------------------------
# opex_score: cost to RUN, out of 10. Not capital cost.
# ---------------------------------------------------------------------------
OPEX_WEIGHTS = {
    "energy": {"none": 0.0, "low": 1.5, "high": 3.0},
    "solvents": {"none": 0.0, "water": 0.5, "organic": 2.5},
    "crosslinker": {"none": 0.0, "physical": 0.5, "ionic": 1.0, "chemical": 2.5},
    "batch": {True: 2.0, False: 0.0},
}
OPEX_WEIGHTS_META = {
    "conf": "low",
    "note": ("ranking heuristic chosen by the author of this tool, NOT measured; "
             "larger = costlier to run; the four maxima sum to 10"),
}


def opex_score(route) -> float:
    """Cost to run a route, out of 10, from energy, solvents, crosslinker and
    batch-vs-continuous. `route` is a process name or a dict with those keys.
    Not capital cost. Weights are in OPEX_WEIGHTS and are conf: low."""
    spec = PROCESSES[route] if isinstance(route, str) else route
    return (
        OPEX_WEIGHTS["energy"][spec["energy"]]
        + OPEX_WEIGHTS["solvents"][spec["solvents"]]
        + OPEX_WEIGHTS["crosslinker"][spec["crosslinker"]]
        + OPEX_WEIGHTS["batch"][bool(spec["batch"])]
    )


# ---------------------------------------------------------------------------
# RECORDS: starts EMPTY on purpose. File a record only from a fetched source.
# ---------------------------------------------------------------------------
RECORDS: list[dict] = []


def file_record(rec: dict, table: list | None = None) -> dict:
    """File a capacity or release record. Raises RecordError if the process
    or medium (or any other required field) is missing."""
    missing = [f for f in REQUIRED_RECORD_FIELDS if f not in rec]
    if missing:
        raise RecordError(f"record is missing required field(s): {missing}")
    for f in MUST_BE_NONEMPTY:
        if not rec[f]:
            raise RecordError(f"record field '{f}' must not be empty")
    if rec["process"] not in PROCESSES:
        raise RecordError(
            f"record process '{rec['process']}' is not a known process; "
            f"add it to PROCESSES first (known: {sorted(PROCESSES)})"
        )
    if rec["conf"] not in CONFS:
        raise RecordError(f"record conf '{rec['conf']}' must be one of {sorted(CONFS)}")
    (RECORDS if table is None else table).append(rec)
    return rec


# ---------------------------------------------------------------------------
# MATERIALS: the candidates. Every property is None until a source is fetched.
# ---------------------------------------------------------------------------
_REQ_IDS = (
    "water_payload", "release_rate", "nutrient_solution_ec", "non_toxic_indoor",
    "end_of_life", "mold_free_shelf_life", "cost_per_pad",
)


def _props() -> dict:
    return {rid: None for rid in _REQ_IDS}


_GEL_NOTE = "forms a gel is prior knowledge (conf: low); no source fetched this session"

MATERIALS: list[dict] = [
    {
        "name": "calcium alginate", "process": "calcium alginate ionic gelation",
        "forms_gel_documented": True, "forms_gel_conf": "low", "forms_gel_note": _GEL_NOTE,
        "worry": "gel strength depends on composition; may weaken in salty media",
        "properties": _props(),
    },
    {
        "name": "agar", "process": "agar thermal gelation",
        "forms_gel_documented": True, "forms_gel_conf": "low", "forms_gel_note": _GEL_NOTE,
        "worry": "needs heat to make; thermal limits in use",
        "properties": _props(),
    },
    {
        "name": "starch gel", "process": "starch gelatinisation",
        "forms_gel_documented": True, "forms_gel_conf": "low", "forms_gel_note": _GEL_NOTE,
        "worry": "gels change over days as they age",
        "properties": _props(),
    },
    {
        "name": "crosslinked cellulose derivative", "process": "cellulose derivative crosslinking",
        "forms_gel_documented": True, "forms_gel_conf": "low", "forms_gel_note": _GEL_NOTE,
        "worry": "the crosslinker may fail the end-of-life or non-toxic requirement",
        "properties": _props(),
    },
    {
        "name": "polyvinyl alcohol (freeze-thaw)", "process": "PVA freeze-thaw",
        "forms_gel_documented": True, "forms_gel_conf": "low", "forms_gel_note": _GEL_NOTE,
        "worry": "how it breaks down in soil is unclear",
        "properties": _props(),
    },
    {
        "name": "polyacrylate water crystals", "process": "polyacrylate chemical crosslinking",
        "comparator": True,
        "forms_gel_documented": True, "forms_gel_conf": "low", "forms_gel_note": _GEL_NOTE,
        "worry": "widely described as not biodegradable; check against end_of_life",
        "properties": _props(),
    },
]
