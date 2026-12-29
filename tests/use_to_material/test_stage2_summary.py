"""Stage 2 summary: one reproducible report of everything Stage 2 derived."""
from tools.use_to_material import stage2


def test_summary_states_the_binding_constraint_and_the_user_decision():
    text = stage2.render_markdown()
    assert "RELEASE_SHAPE" in text
    assert "80 mL" in text and "user decision" in text.lower()
    assert "100 mL" in text and "informational" in text.lower()


def test_summary_flags_the_gel_network_as_an_illustrative_placeholder():
    text = stage2.render_markdown().lower()
    assert "illustrative" in text and "not a finding" in text


def test_summary_reports_what_the_flux_model_shows_without_overclaiming():
    text = stage2.render_markdown().lower()
    assert "upper bound" in text and "no biomass" in text
    assert "nadph" in text and "cheapest" in text


def test_summary_reports_the_stacked_pad_finding():
    text = stage2.render_markdown().lower()
    assert "stack" in text and "implied" in text


def test_summary_keeps_the_nutrient_ec_branch_visible():
    assert "CANNOT_EVALUATE" in stage2.render_markdown()


def test_cli_writes_the_file(tmp_path):
    out = tmp_path / "s2.md"
    assert stage2.main(["--out", str(out)]) == 0
    assert out.read_text().startswith("# Stage 2")
