"""Release-kinetics models and the release-shape check.

WHY THIS MODULE EXISTS (the shape test)
    A gel that releases water by DIFFUSION (Fickian) delivers
        released(t) = total * (t / T) ** 0.5
    i.e. fast first, slow later. With this pad's numbers
        total = demand * duration = 2.0 * 28 = 56 mL delivered over T = 28 d
        day-1 release = 56 / sqrt(28)          = 10.58 mL   (ceiling 3 mL/day)
        rate(t)       = 28 / sqrt(28 t)        mL/day
        rate = 3 mL/day (ceiling) at t = 28/9  = 3.11 days
        rate = 2 mL/day (demand)  at t = 28/4  = 7.00 days
    so a diffusion-only pad is ABOVE the rot-safe ceiling for the first 3.1
    days and BELOW the plant's demand after day 7.0: it is inside the 2-3
    mL/day window for 3.89 of 28 days, 13.9 % of its life.
    What the plant needs is closer to ZERO-ORDER release (constant rate).
    A release model that cannot tell these shapes apart cannot screen
    anything.

    Idealisation (conf: low): the square-root law is an early-time
    approximation, normally quoted for the first part of release. It is the
    right first check, not a prediction.

    Sourcing pass 2026-12-21 (see design/sourced_records.py): the exponents
    n = 0.5 (Fickian) and n = 1.0 (relaxation-controlled, i.e. zero-order)
    are supported for thin films by a Europe PMC table note (conf: med). The
    originals are Ritger & Peppas 1987, J Control Release 5:23-36 and 5:37-42
    (the second is for SWELLABLE devices, the relevant one for gels). The
    geometry-specific values 0.45 and 0.43 conflict across sources and are NOT
    used here.

THE INCUMBENT CHECK
    Run the model on the thing that already works. Manual watering today is
    42 mL every 21 days: 2.0 mL/day on average, INSIDE the window, but it
    arrives as one pulse followed by a dry spell. Succulents are normally
    watered that way because their roots rot in soil that stays wet
    (conf: low). A window defined only on AVERAGE rate cannot tell a
    damp-all-the-time pad from a soak-and-dry routine. That is a candidate
    back-edge to Stage 0. No value is invented for it.

THE REJECTED ARGUMENT (kept on purpose, do not delete)
    "Make the pad bigger and it lasts longer." REJECTED by the arithmetic.
    Capacity was never in doubt (an 8 cm disc holding 80 mL is about 1.6 cm
    thick). Doubling a diffusion-driven pad (56 -> 112 mL delivered) doubles
    day-1 release, quadruples the time spent ABOVE the ceiling (3.11 -> 12.44
    days), and averages 4 mL/day, over the 3 mL/day rot-safe ceiling. Its
    in-window FRACTION does rise (to about 55.6 %), which is exactly why the
    argument is tempting; it gets there by over-delivering. A bigger pad is
    still front-loaded. If this argument is deleted, someone will make the pad
    bigger and be surprised.

DESIGN TARGET (user decision, 2026-12-29)
    80 mL stays the design target. Stage 0 sized it to deliver exactly the
    plant's demand, the LOWER edge of the window. A pad centred in the window
    would be 100 mL (2.5 x 28 / 0.70). That figure is INFORMATIONAL: it
    shows how little margin 80 mL has, and it does not replace the target.

All window bounds and the delivered total come from
design/requirements_model.py. Nothing here is typed in twice.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import requirements_model as rm


class PairingRefused(ValueError):
    """A release figure and a capacity figure do not describe the same gel."""


# --------------------------------------------------------------------------
# Derived inputs (from Stage 0, not typed)
# --------------------------------------------------------------------------
def delivered_total_ml() -> float:
    """Water the plant must actually receive: demand x duration = 56 mL."""
    return rm.CONSTANTS["plant_demand_ml_per_day"]["value"] * rm.CONSTANTS["duration_days"]["value"]


def _duration_days() -> float:
    return float(rm.CONSTANTS["duration_days"]["value"])


# --------------------------------------------------------------------------
# Models: cumulative(t) = total * (t / T) ** n, clipped at T.
#   n = 0.5 -> Fickian diffusion; n = 1 -> zero-order (constant rate).
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class ReleaseModel:
    total_ml: float
    duration_days: float
    n: float
    label: str = ""

    def cumulative(self, t: float) -> float:
        t = min(max(t, 0.0), self.duration_days)
        return self.total_ml * (t / self.duration_days) ** self.n

    def rate(self, t: float) -> float:
        """Instantaneous rate, mL/day. Undefined at t = 0 for n < 1."""
        if t <= 0:
            raise ValueError("rate is undefined at t <= 0 (infinite for n < 1)")
        return self.total_ml * self.n * t ** (self.n - 1) / self.duration_days ** self.n


def power_law(total_ml: float | None = None, duration_days: float | None = None,
              n: float = 0.5) -> ReleaseModel:
    """Korsmeyer-Peppas form: fraction = (t/T)**n. n = 0.5 is the Fickian case."""
    return ReleaseModel(
        delivered_total_ml() if total_ml is None else total_ml,
        _duration_days() if duration_days is None else duration_days,
        n, f"power-law n={n}",
    )


def fickian(total_ml: float | None = None, duration_days: float | None = None) -> ReleaseModel:
    return ReleaseModel(
        delivered_total_ml() if total_ml is None else total_ml,
        _duration_days() if duration_days is None else duration_days,
        0.5, "Fickian (n=0.5)",
    )


def zero_order(total_ml: float | None = None, duration_days: float | None = None) -> ReleaseModel:
    return ReleaseModel(
        delivered_total_ml() if total_ml is None else total_ml,
        _duration_days() if duration_days is None else duration_days,
        1.0, "zero-order (n=1)",
    )


def first_day_release(model: ReleaseModel) -> float:
    """mL delivered in the first day."""
    return model.cumulative(1.0)


def time_at_rate(model: ReleaseModel, r: float) -> float:
    """Time (days) at which the instantaneous rate equals r. Not defined for
    zero-order (constant rate)."""
    if math.isclose(model.n, 1.0):
        raise ValueError("zero-order rate is constant; there is no time at which it crosses r")
    k = model.total_ml / model.duration_days ** model.n
    return (r / (k * model.n)) ** (1.0 / (model.n - 1.0))


def time_in_window(model: ReleaseModel, lower: float | None = None,
                   upper: float | None = None) -> dict:
    """Days and fraction of the pad's life with lower <= rate <= upper.
    Bounds default to requirements_model.release_window()."""
    if lower is None or upper is None:
        w = rm.release_window()
        lower = w["lower"] if lower is None else lower
        upper = w["upper"] if upper is None else upper
    T = model.duration_days
    if math.isclose(model.n, 1.0):
        r = model.total_ml / T
        inside = (r >= lower or math.isclose(r, lower)) and (r <= upper or math.isclose(r, upper))
        days = T if inside else 0.0
    else:
        t_a, t_b = time_at_rate(model, upper), time_at_rate(model, lower)
        start, end = (t_a, t_b) if model.n < 1.0 else (t_b, t_a)  # decreasing vs increasing rate
        days = max(0.0, min(end, T) - max(start, 0.0))
    return {"days": days, "fraction": days / T, "lower": lower, "upper": upper,
            "model": model.label}


# --------------------------------------------------------------------------
# The incumbent check
# --------------------------------------------------------------------------
MANUAL_WATERING = {
    "dose_ml": rm.CONSTANTS["plant_demand_ml_per_day"]["value"] * 21,
    "interval_days": 21,
    "conf": "low",
    "note": ("illustrative routine from the guide text (42 mL every 21 days = demand x "
             "interval); no source supplied, REPLACE with a real routine"),
}


def sanity_check_incumbent() -> dict:
    """Run the window on manual watering and say what an average cannot see."""
    avg = MANUAL_WATERING["dose_ml"] / MANUAL_WATERING["interval_days"]
    w = rm.release_window()
    inside = (avg >= w["lower"] or math.isclose(avg, w["lower"])) and avg <= w["upper"]
    return {
        "dose_ml": MANUAL_WATERING["dose_ml"],
        "interval_days": MANUAL_WATERING["interval_days"],
        "average_rate_ml_per_day": avg,
        "in_window_on_average": inside,
        "statement": (
            f"Manual watering ({MANUAL_WATERING['dose_ml']:.0f} mL every "
            f"{MANUAL_WATERING['interval_days']} days) averages {avg:.2f} mL/day, inside the "
            f"{w['lower']:.1f}-{w['upper']:.1f} mL/day window. But it arrives as one pulse "
            "followed by a dry spell (soak-and-dry), and succulents are normally watered that "
            "way (conf: low). A window defined only on AVERAGE rate cannot tell a "
            "damp-all-the-time pad from a soak-and-dry routine."
        ),
        "candidate_back_edge": {
            "stage": 0,
            "requirement": "how long the soil is allowed to stay wet (soil dry-down)",
            "value": None,   # no value supplied: none is invented
            "note": "candidate only; needs a sourced value before it can be a requirement",
        },
        "conf": MANUAL_WATERING["conf"],
    }


# --------------------------------------------------------------------------
# Paired records: a release figure is only valid with the gel it came from.
# --------------------------------------------------------------------------
PAIRED_RECORDS: list[tuple[dict, dict]] = []
_PAIR_KEYS = ("geometry", "thickness_mm", "medium")


def pair_or_refuse(release_record: dict, capacity_record: dict) -> tuple[dict, dict]:
    """A release figure may only be used with the capacity measured at the same
    geometry, thickness and medium. Otherwise REFUSE (raise)."""
    for key in _PAIR_KEYS:
        if key not in release_record or key not in capacity_record:
            raise PairingRefused(f"cannot pair: '{key}' is missing from one of the records")
        if release_record[key] != capacity_record[key]:
            raise PairingRefused(
                f"refusing to pair: {key} differs "
                f"({release_record[key]!r} vs {capacity_record[key]!r}); "
                "two numbers from two different gels are not one material"
            )
    return release_record, capacity_record


# --------------------------------------------------------------------------
# Stage 2: margin at the design point, and what binds
# --------------------------------------------------------------------------
DISC_DIAMETER_CM = {
    "value": 8, "unit": "cm", "conf": "low",
    "note": "illustrative pad diameter on a 10 cm pot from the guide text; no pad size supplied",
}
PROBE_FRACTION = {
    "value": 0.25, "conf": "low",
    "note": "the same +/-25% probe magnitude as requirements_model.sensitivity(); a probe, not a finding",
}
DESIGN_DECISION = {
    "design_target_ml": rm.water_payload(),
    "note": ("2026-12-29 user decision: 80 mL stays the design target. The centred 100 mL figure "
             "is informational only."),
    "conf": "low",
}


def centred_payload() -> dict:
    """The design target (80 mL, a user decision) and, for information, the pad that would sit
    in the MIDDLE of the window (100 mL), with the margins the design point actually has."""
    w = rm.release_window()
    eff = rm.CONSTANTS["usable_efficiency"]["value"]
    days = rm.CONSTANTS["duration_days"]["value"]
    target = rm.water_payload()
    mid = (w["lower"] + w["upper"]) / 2
    design_rate = w["design_rate"]
    return {
        "design_target_ml": target,
        "minimum_ml": target,
        "centred_ml": mid * days / eff,
        "decision_note": DESIGN_DECISION["note"],
        "margins_at_design": {
            "starve_margin": design_rate / w["lower"] - 1.0,
            "ceiling_margin": w["upper"] / design_rate - 1.0,
            "efficiency_floor": eff * w["lower"] / design_rate,
            "rate_if_efficiency_drops_25pct": target * eff * (1 - PROBE_FRACTION["value"]) / days,
        },
        "conf": "low",
        "note": "every input is a Stage 0 placeholder (conf: low)",
    }


def binding_constraint(model: ReleaseModel | None = None) -> dict:
    """Which constraint separates a workable pad from this one?

    Order of attack: RELEASE_SHAPE first (the pad spends part of its life outside the window),
    then WINDOW_MARGIN (the design point sits on the lower edge, so any under-delivery starves
    the plant). CAPACITY is reported as a thickness and never judged: no thickness budget was
    given. NUTRIENT_EC is CANNOT_EVALUATE because the spec target is null.
    """
    from ..spec import load_spec

    model = model or fickian()
    tw = time_in_window(model)
    margins = centred_payload()["margins_at_design"]
    diameter_cm = DISC_DIAMETER_CM["value"]
    thickness_cm = rm.water_payload() / (math.pi * (diameter_cm / 2) ** 2)

    ec_req = next(r for r in load_spec("succulent_gel_pad")["requirements"]
                  if r["id"] == "nutrient_solution_ec")
    nutrient_ec = "CANNOT_EVALUATE" if ec_req["target"] is None else "EVALUABLE"

    ranked = []
    if tw["fraction"] < 1.0 - 1e-9:
        ranked.append({"name": "RELEASE_SHAPE", "detail": f"in window {tw['fraction'] * 100:.1f}% of life"})
    if margins["starve_margin"] <= 1e-9:
        ranked.append({"name": "WINDOW_MARGIN", "detail": "design point on the lower edge, zero margin"})
    return {
        "binding": ranked[0]["name"] if ranked else None,
        "ranked": ranked,
        "model": tw["model"],
        "time_in_window_fraction": tw["fraction"],
        "capacity": {"status": "NOT_JUDGED", "disc_thickness_cm": thickness_cm,
                     "disc_diameter_cm": diameter_cm,
                     "note": "no thickness budget was given, so no pass/fail"},
        "nutrient_ec": nutrient_ec,
        "conf": "low",
    }
