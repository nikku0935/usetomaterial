"""Stage 0 tests: the spec must refuse to load unless it is numbers + provenance."""
import copy

import pytest
import yaml

from tools.use_to_material import spec as spec_mod
from tools.use_to_material.spec import (
    SpecError,
    candidate_requirements,
    hard_requirements,
    load_spec,
)

NAME = "succulent_gel_pad"


def _raw():
    path = spec_mod.SPECS_DIR / f"{NAME}.yaml"
    return yaml.safe_load(path.read_text())


def _write(tmp_path, data):
    (tmp_path / "bad.yaml").write_text(yaml.safe_dump(data))
    return load_spec("bad", specs_dir=tmp_path)


def test_real_spec_loads_with_7_requirements_5_hard():
    s = load_spec(NAME)
    assert len(s["requirements"]) == 7
    assert len(hard_requirements(s)) == 5
    assert len(candidate_requirements(s)) == 2


def test_hard_and_candidate_ids():
    s = load_spec(NAME)
    assert {r["id"] for r in hard_requirements(s)} == {
        "water_payload", "release_rate", "nutrient_solution_ec",
        "non_toxic_indoor", "end_of_life",
    }
    assert {r["id"] for r in candidate_requirements(s)} == {
        "mold_free_shelf_life", "cost_per_pad",
    }


def test_missing_source_raises(tmp_path):
    data = _raw()
    del data["requirements"][0]["source"]
    with pytest.raises(SpecError, match="source"):
        _write(tmp_path, data)


@pytest.mark.parametrize("field", ["use", "form_factor", "incumbent", "requirements"])
def test_missing_top_level_field_raises(tmp_path, field):
    data = _raw()
    del data[field]
    with pytest.raises(SpecError, match=field):
        _write(tmp_path, data)


@pytest.mark.parametrize(
    "field", ["id", "description", "unit", "direction", "target", "hard", "source", "conf", "note"]
)
def test_missing_requirement_field_raises(tmp_path, field):
    data = _raw()
    del data["requirements"][1][field]
    with pytest.raises(SpecError, match=field):
        _write(tmp_path, data)


def test_bad_direction_raises(tmp_path):
    data = copy.deepcopy(_raw())
    data["requirements"][0]["direction"] = "around"
    with pytest.raises(SpecError, match="direction"):
        _write(tmp_path, data)


def test_bad_conf_raises(tmp_path):
    data = copy.deepcopy(_raw())
    data["requirements"][0]["conf"] = "certain"
    with pytest.raises(SpecError, match="conf"):
        _write(tmp_path, data)


def test_missing_spec_file_raises_clearly(tmp_path):
    with pytest.raises(SpecError, match="not found"):
        load_spec("nope", specs_dir=tmp_path)


def test_derived_targets_come_from_the_model_not_the_yaml():
    s = load_spec(NAME)
    by_id = {r["id"]: r for r in s["requirements"]}
    assert by_id["water_payload"]["target"] == pytest.approx(80.0, rel=0.01)
    assert by_id["release_rate"]["target"] == [2.0, 3.0]


def test_unset_targets_are_visible_not_guessed():
    s = load_spec(NAME)
    by_id = {r["id"]: r for r in s["requirements"]}
    for rid in ("nutrient_solution_ec", "mold_free_shelf_life", "cost_per_pad"):
        assert by_id[rid]["target"] is None
        assert by_id[rid]["conf"] == "low"
