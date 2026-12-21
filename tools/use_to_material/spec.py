"""Load and VALIDATE an application spec.

The tool must refuse to rank materials against an application that has not
been turned into numbers with provenance. Any missing field raises SpecError.

A target may be:
  - a literal value,
  - null  (visible gap: "not set"; never guessed), or
  - {derived: <function>} resolved from design/requirements_model.py,
    so derived numbers are computed, never typed into the YAML.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .design import requirements_model as rm

SPECS_DIR = Path(__file__).parent / "specs"

TOP_LEVEL = ("use", "form_factor", "incumbent", "requirements")
REQUIREMENT = ("id", "description", "unit", "direction", "target", "hard", "source", "conf", "note")
DIRECTIONS = {"min", "max", "in"}
CONFS = {"high", "med", "low"}

DERIVED = {
    "water_payload": lambda: rm.water_payload(),
    "release_window": lambda: [rm.release_window()["lower"], rm.release_window()["upper"]],
}


class SpecError(ValueError):
    pass


def _validate(spec: dict, name: str) -> None:
    if not isinstance(spec, dict):
        raise SpecError(f"{name}: spec must be a mapping")
    for f in TOP_LEVEL:
        if f not in spec:
            raise SpecError(f"{name}: missing top-level field '{f}'")
    reqs = spec["requirements"]
    if not isinstance(reqs, list) or not reqs:
        raise SpecError(f"{name}: 'requirements' must be a non-empty list")
    for i, r in enumerate(reqs):
        rid = r.get("id", f"#{i}") if isinstance(r, dict) else f"#{i}"
        if not isinstance(r, dict):
            raise SpecError(f"{name}: requirement {rid} must be a mapping")
        for f in REQUIREMENT:
            if f not in r:
                raise SpecError(f"{name}: requirement '{rid}' is missing field '{f}'")
        if r["direction"] not in DIRECTIONS:
            raise SpecError(f"{name}: requirement '{rid}' direction '{r['direction']}' must be one of {sorted(DIRECTIONS)}")
        if r["conf"] not in CONFS:
            raise SpecError(f"{name}: requirement '{rid}' conf '{r['conf']}' must be one of {sorted(CONFS)}")
        if not isinstance(r["hard"], bool):
            raise SpecError(f"{name}: requirement '{rid}' hard must be true/false")


def _resolve_derived(spec: dict, name: str) -> None:
    for r in spec["requirements"]:
        t = r["target"]
        if isinstance(t, dict) and "derived" in t:
            key = t["derived"]
            if key not in DERIVED:
                raise SpecError(f"{name}: requirement '{r['id']}' unknown derived target '{key}'")
            r["target"] = DERIVED[key]()


def load_spec(name: str, specs_dir: Path | None = None) -> dict:
    path = Path(specs_dir or SPECS_DIR) / f"{name}.yaml"
    if not path.exists():
        raise SpecError(f"spec '{name}' not found at {path}")
    spec = yaml.safe_load(path.read_text())
    _validate(spec, name)
    _resolve_derived(spec, name)
    return spec


def hard_requirements(spec: dict) -> list[dict]:
    return [r for r in spec["requirements"] if r["hard"]]


def candidate_requirements(spec: dict) -> list[dict]:
    return [r for r in spec["requirements"] if not r["hard"]]
