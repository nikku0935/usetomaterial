"""The material library: candidates and the comparator.

Every property value is None until a source is fetched (see design/process.py).
The polyacrylate comparator is only included when asked for.
"""
from __future__ import annotations

import copy

from .design import process


def load_library(include_comparator: bool = False) -> list[dict]:
    """Return a copy of the candidate materials. The comparator (the thing that
    already works, used to test the model) is excluded unless requested."""
    return [
        copy.deepcopy(m)
        for m in process.MATERIALS
        if include_comparator or not m.get("comparator")
    ]
