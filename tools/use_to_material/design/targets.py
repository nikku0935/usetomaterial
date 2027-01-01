"""Stage 4 target files (targets/*.yaml). The honest flag matters more than the schema."""
from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
TARGET_DIR = ROOT / "targets"

COMMON = ("name", "description", "kind", "objective", "objective_is_placeholder", "real_objective", "calibration")
BY_KIND = {
    "architecture": ("scored", "not_scored"),
    "protein": ("sequences", "structure", "mutations_in_use"),
}


class TargetError(ValueError):
    pass


def validate(t: dict) -> dict:
    missing = [k for k in COMMON if k not in t]
    if missing:
        raise TargetError(f"target is missing {missing}")
    if t["kind"] not in BY_KIND:
        raise TargetError(f"unknown kind {t['kind']!r}")
    missing = [k for k in BY_KIND[t["kind"]] if k not in t]
    if missing:
        raise TargetError(f"{t['kind']} target is missing {missing}")
    if t["objective_is_placeholder"] and not t["real_objective"]:
        raise TargetError("a placeholder objective must name the real objective")
    return t


def load_target(name: str) -> dict:
    return validate(yaml.safe_load((TARGET_DIR / f"{name}.yaml").read_text()))
