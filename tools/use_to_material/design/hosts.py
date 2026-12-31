"""Stage 3: rank candidate hosts AGAINST THE STAGE 0 OBJECTIVE.

Stage 0's objective is how long the pad can leave the plant alone safely. Stage 2 showed the
release window is narrow, so what biology must deliver is composition you can control and
repeat; and the pad sits in a home, so biosafety counts. Criteria (each 0-5, higher is better):

    composition_control   can the M/G composition be set and repeated?
    biosafety_product     risk if the finished pad reaches a home (cells could be present)
    biosafety_process     risk to the people running the fermenter
    toolkit_depth         ready-made genetic parts, protocols, strains (n/a for seaweed)
    published_alginate    is alginate production published in this host?

BIOSAFETY IS SPLIT in two (user decision 2026-12-29): the pad may contain no live cells at all,
in which case a host's risk matters only in manufacturing. Whether cells remain is unknown, so
the product score is the conservative one.

EVERY SCORE IS conf: low. Nothing was fetched; these are prior-knowledge judgements, not
findings. The ranking shows how the answer MOVES with the weights; it does not prove an order.
`crossover()` reports the weight at which two hosts swap, if they do.

SEAWEED ALGINATE IS THE CONTROL, NOT A RIVAL. It is not biological, has no genetic toolkit, and
is scored on the criteria that apply to it (weights renormalised). It stays in the ranking so
an engineered result has something to be measured against.
"""
from __future__ import annotations

OBJECTIVE_NOTE = ("Stage 0 objective: time the pad can be left alone safely. Stage 2: the window is "
                  "narrow, so composition control is weighted highest; a home product, so biosafety counts")
TOOLKIT_POLICY = ("a thin toolkit is a COST (it lowers the score and schedules work), not a veto: "
                  "novel engineering is acceptable here (user decision 2026-12-29)")

CRITERIA = ["composition_control", "biosafety_product", "biosafety_process",
            "toolkit_depth", "published_alginate"]

# Weights at the default biosafety weight (0.30, split evenly between product and process).
_BASE = {"composition_control": 0.35, "toolkit_depth": 0.15, "published_alginate": 0.20}
DEFAULT_BIOSAFETY_WEIGHT = 0.30


def _s(score: int, note: str) -> dict:
    return {"score": score, "conf": "low", "verified_via": "prior_knowledge", "note": note}


HOSTS: dict[str, dict] = {
    "A. vinelandii": {
        "biological": True,
        "scores": {
            "composition_control": _s(4, "native pathway and a family of secreted AlgE epimerases to tune"),
            "biosafety_product":   _s(4, "soil bacterium, not known as a human pathogen; strain-specific"),
            "biosafety_process":   _s(4, "as above"),
            "toolkit_depth":       _s(2, "thinner toolkit than the model hosts"),
            "published_alginate":  _s(5, "the classic native alginate producer"),
        }},
    "P. aeruginosa": {
        "biological": True,
        "scores": {
            "composition_control": _s(3, "native pathway, but one periplasmic epimerase (AlgG) as the lever"),
            "biosafety_product":   _s(1, "opportunistic pathogen: unsuitable for a home product"),
            "biosafety_process":   _s(1, "opportunistic pathogen: containment burden in the lab"),
            "toolkit_depth":       _s(4, "well-studied genetics"),
            "published_alginate":  _s(5, "alginate production is very well studied in it"),
        }},
    "E. coli": {
        "biological": True,
        "scores": {
            "composition_control": _s(2, "no native pathway: every gene is imported, so composition is unproven"),
            "biosafety_product":   _s(4, "lab strains are attenuated"),
            "biosafety_process":   _s(5, "routine biosafety level"),
            "toolkit_depth":       _s(5, "deepest genetic toolkit"),
            "published_alginate":  _s(2, "alginate production in E. coli is not the standard route"),
        }},
    "seaweed alginate": {
        "biological": False,
        "scores": {
            "composition_control": _s(2, "composition drifts with species, season and harvest; blends possible"),
            "biosafety_product":   _s(5, "food-grade material; a pad has not been assessed"),
            "biosafety_process":   _s(5, "no organism"),
            "toolkit_depth":       None,
            "published_alginate":  _s(5, "commercial, proven as a material"),
        }},
}


def default_weights() -> dict[str, float]:
    return weights(DEFAULT_BIOSAFETY_WEIGHT)


def weights(biosafety_weight: float) -> dict[str, float]:
    """Biosafety gets `biosafety_weight` split evenly; the rest keep their relative proportions."""
    if not 0.0 <= biosafety_weight <= 1.0:
        raise ValueError("biosafety_weight must be between 0 and 1")
    rest = sum(_BASE.values())
    w = {k: v / rest * (1.0 - biosafety_weight) for k, v in _BASE.items()}
    w["biosafety_product"] = biosafety_weight / 2
    w["biosafety_process"] = biosafety_weight / 2
    return w


def _total(host: str, w: dict[str, float]) -> tuple[float, dict[str, float]]:
    scores = HOSTS[host]["scores"]
    applicable = {k: w[k] for k in CRITERIA if scores[k] is not None}
    norm = sum(applicable.values())
    if norm == 0:
        return 0.0, {k: 0.0 for k in applicable}
    contrib = {k: applicable[k] * scores[k]["score"] / norm for k in applicable}
    return sum(contrib.values()), contrib


def rank(biosafety_weight: float | None = None) -> list[dict]:
    w = default_weights() if biosafety_weight is None else weights(biosafety_weight)
    rows = []
    for h in HOSTS:
        total, contrib = _total(h, w)
        rows.append({"host": h, "total": total, "contributions": contrib,
                     "biological": HOSTS[h]["biological"], "conf": "low"})
    return sorted(rows, key=lambda r: r["total"], reverse=True)


def crossover(a: str, b: str, steps: int = 1000) -> float | None:
    """The biosafety weight at which a and b swap order, or None if they never do (or a == b)."""
    if a == b:
        return None
    prev = None
    for i in range(steps + 1):
        w = i / steps
        t = {r["host"]: r["total"] for r in rank(w)}
        sign = (t[a] > t[b]) - (t[a] < t[b])
        if prev is not None and sign != prev and sign != 0 and prev != 0:
            return w
        if sign != 0:
            prev = sign
    return None


def trade_off() -> dict:
    return {
        "text": ("weighting biosafety pushes P. aeruginosa down the ranking and widens A. vinelandii's "
                 "lead over it (with these conf: low scores A. vinelandii already leads at weight 0, so "
                 "biosafety widens the lead and does not flip it); at a high weight the seaweed control "
                 "overtakes both. The cost is a thinner genetic toolkit in A. vinelandii; " + TOOLKIT_POLICY),
        "a_vinelandii_toolkit": HOSTS["A. vinelandii"]["scores"]["toolkit_depth"]["score"],
        "e_coli_toolkit": HOSTS["E. coli"]["scores"]["toolkit_depth"]["score"],
        "conf": "low",
    }


def render_markdown() -> str:
    lines = ["# Stage 3: host ranking (every score conf: low)", "", OBJECTIVE_NOTE, ""]
    for w in (0.0, DEFAULT_BIOSAFETY_WEIGHT, 0.6):
        lines += [f"## biosafety weight {w}", "", "| rank | host | total |", "|---|---|---|"]
        for i, r in enumerate(rank(w), 1):
            lines.append(f"| {i} | {r['host']} | {r['total']:.2f} |")
        lines.append("")
    c = crossover("A. vinelandii", "P. aeruginosa")
    lines.append("A. vinelandii vs P. aeruginosa crossover weight: "
                 + ("none (A. vinelandii leads at every weight with these scores)" if c is None else f"{c:.3f}"))
    lines += ["", trade_off()["text"], ""]
    return "\n".join(lines)


if __name__ == "__main__":
    print(render_markdown())
