"""Stage 1 tests: a record cannot be filed without its process and medium.

The trap: a water capacity measured in distilled water, filed with no medium,
looks like a strong candidate and is the wrong number for a pad that carries
fertiliser salts. These tests make that impossible.
"""
import pytest

from tools.use_to_material.design import process as P


def _record(**over):
    rec = dict(
        property="water_capacity", value=None, unit="g/g",
        process="calcium alginate ionic gelation", medium="nutrient solution",
        medium_ec=None, temperature_c=None, geometry="bead", thickness_mm=None,
        time_days=None, basis="test fixture", caveat="none", source="none supplied",
        conf="low", note="fixture, not a real measurement",
    )
    rec.update(over)
    return rec


def test_complete_record_files():
    table = []
    P.file_record(_record(), table=table)
    assert len(table) == 1


def test_record_with_no_medium_raises():
    rec = _record()
    del rec["medium"]
    with pytest.raises(P.RecordError, match="medium"):
        P.file_record(rec, table=[])


def test_record_with_empty_medium_raises():
    with pytest.raises(P.RecordError, match="medium"):
        P.file_record(_record(medium=""), table=[])


def test_record_with_no_process_raises():
    rec = _record()
    del rec["process"]
    with pytest.raises(P.RecordError, match="process"):
        P.file_record(rec, table=[])


def test_record_with_unknown_process_raises():
    with pytest.raises(P.RecordError, match="process"):
        P.file_record(_record(process="made up in a garage"), table=[])


@pytest.mark.parametrize("field", ["medium_ec", "temperature_c", "geometry",
                                   "thickness_mm", "time_days", "source", "conf", "note"])
def test_every_context_field_is_required(field):
    rec = _record()
    del rec[field]
    with pytest.raises(P.RecordError, match=field):
        P.file_record(rec, table=[])


def test_bad_conf_raises():
    with pytest.raises(P.RecordError, match="conf"):
        P.file_record(_record(conf="certain"), table=[])


def test_seeded_processes_carry_conf_and_note():
    for name, proc in P.PROCESSES.items():
        assert proc["conf"] in {"high", "med", "low"}, name
        assert proc["note"], name


def test_the_six_candidates_are_seeded_and_polyacrylate_is_the_comparator():
    names = {m["name"] for m in P.MATERIALS}
    assert {"calcium alginate", "agar", "starch gel", "crosslinked cellulose derivative",
            "polyvinyl alcohol (freeze-thaw)", "polyacrylate water crystals"} <= names
    comp = [m for m in P.MATERIALS if m.get("comparator")]
    assert [m["name"] for m in comp] == ["polyacrylate water crystals"]


def test_no_property_value_is_invented():
    """CLAUDE.md: a missing number I can see is safe. Seeds carry no values."""
    for m in P.MATERIALS:
        for req_id, prop in m["properties"].items():
            assert prop is None, f"{m['name']}.{req_id} was seeded with a value"
    assert P.RECORDS == []


def test_every_material_names_a_known_process():
    for m in P.MATERIALS:
        assert m["process"] in P.PROCESSES, m["name"]


def test_opex_score_is_out_of_ten_and_orders_sensibly():
    alginate = P.opex_score("calcium alginate ionic gelation")
    agar = P.opex_score("agar thermal gelation")
    for s in (alginate, agar):
        assert 0 <= s <= 10
    # agar needs heat to dissolve; ionic gelation in cold water does not
    assert agar > alginate


def test_opex_score_changes_with_inputs():
    base = dict(energy="none", solvents="water", crosslinker="ionic", batch=True)
    hot = dict(base, energy="high")
    assert P.opex_score(hot) > P.opex_score(base)
    continuous = dict(base, batch=False)
    assert P.opex_score(continuous) < P.opex_score(base)


def test_opex_weights_carry_conf_and_note():
    assert P.OPEX_WEIGHTS_META["conf"] == "low"
    assert P.OPEX_WEIGHTS_META["note"]


def test_docstring_records_the_distilled_water_trap():
    doc = P.__doc__.lower()
    assert "distilled water" in doc and "medium" in doc
