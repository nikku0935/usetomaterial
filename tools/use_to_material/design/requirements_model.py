"""Derive the two hard numbers for the succulent gel pad. Do not store them.

Application: a flat gel pad on the soil of a 10 cm indoor succulent pot that
replaces routine watering with one pad every 2-4 weeks.

Every constant below carries a conf label and a note (CLAUDE.md). All are
conf: low. They are assumptions to REPLACE with measured values.

1. water_payload()  -- mL of water loaded into one pad
   plant demand        = 2.0 mL/day              (assumption, low)
   pad duration        = 28 days                 (user's upper target, low)
   usable efficiency   = 0.70                    (assumption, low)
   payload = demand * duration / efficiency
           = 2.0 * 28 / 0.70
           = 56 / 0.70
           = 80 mL

2. release_rate_ceiling(rot_safe)  -- mL/day the pad must never exceed
   ordinary houseplant factor = 3.0 x demand = 3.0 * 2.0 = 6.0 mL/day
   succulent (rot-safe) factor = 1.5 x demand = 1.5 * 2.0 = 3.0 mL/day
   rot_safe=True is exactly HALF of rot_safe=False, because succulent roots
   rot if the soil stays wet.

3. release_window()
   lower = plant demand               = 2.0 mL/day
   upper = rot-safe ceiling           = 3.0 mL/day
   delivered rate = payload * efficiency / duration
                  = 80 * 0.70 / 28    = 2.0 mL/day
   The design point sits exactly on the LOWER edge: the pad is sized to the
   plant's demand with no margin for under-delivery. That is a finding, not
   a bug; sensitivity() shows how thin it is.

History: v1 of this tool used 60 mL per pad and 3 mL/day as GUESSES, each
labelled "REPLACE with your own figure". Derivation shows the guessed
3 mL/day turns out to be the rot-safe ceiling, and the guessed 60 mL covers
only 21 days (60 * 0.70 / 2.0), not 28.
"""
from __future__ import annotations

import math

# Every constant: value + conf + note. conf: low = prior knowledge, UNVERIFIED.
CONSTANTS: dict[str, dict] = {
    "plant_demand_ml_per_day": {
        "value": 2.0, "unit": "mL/day", "conf": "low",
        "note": "assumed water use of a 10 cm succulent pot; no source given, REPLACE with a measured value",
    },
    "duration_days": {
        "value": 28, "unit": "days", "conf": "low",
        "note": "upper end of the user's 2-4 week brief; a design target, not a measured fact",
    },
    "usable_efficiency": {
        "value": 0.70, "unit": "fraction", "conf": "low",
        "note": "assumed share of loaded water the plant can use (rest lost to evaporation or held in gel); no source given",
    },
    "ordinary_ceiling_factor": {
        "value": 3.0, "unit": "x demand", "conf": "low",
        "note": "assumed tolerance of an ordinary houseplant to over-delivery; no source given",
    },
    "rot_safe_ceiling_factor": {
        "value": 1.5, "unit": "x demand", "conf": "low",
        "note": "assumed tolerance of a succulent to over-delivery; no source given",
    },
}

V1_GUESSES = {
    "payload_ml": 60,   # REPLACE with your own figure
    "rate_ml_per_day": 3,  # REPLACE with your own figure
}


def _v(name: str, override: dict | None = None) -> float:
    if override and name in override:
        return override[name]
    return CONSTANTS[name]["value"]


def water_payload(**override) -> float:
    """mL of water loaded per pad = demand * duration / efficiency."""
    d = _v("plant_demand_ml_per_day", override)
    t = _v("duration_days", override)
    e = _v("usable_efficiency", override)
    return d * t / e


def release_rate_ceiling(rot_safe: bool = False, **override) -> float:
    """Max mL/day the pad may deliver. rot_safe=True is exactly half of False."""
    d = _v("plant_demand_ml_per_day", override)
    f = _v("rot_safe_ceiling_factor" if rot_safe else "ordinary_ceiling_factor", override)
    return d * f


def release_window(**override) -> dict:
    """Allowed delivery window and whether the design point lies inside it."""
    lower = _v("plant_demand_ml_per_day", override)
    upper = release_rate_ceiling(rot_safe=True, **override)
    rate = (
        water_payload(**override)
        * _v("usable_efficiency", override)
        / _v("duration_days", override)
    )
    inside = (rate >= lower or math.isclose(rate, lower)) and rate <= upper
    return {"lower": lower, "upper": upper, "design_rate": rate, "inside": inside}


def sensitivity() -> dict:
    """How each answer moves with demand, duration and efficiency.

    demand and efficiency: +/-25%.  duration: 14, 21 and 28 days.
    rate_if_payload_fixed = the baseline 80 mL pad delivered over that
    duration, i.e. what happens if you keep the pad and change the life.
    """
    base = water_payload()
    eff = _v("usable_efficiency")
    out: dict = {"plant_demand": {}, "efficiency": {}, "duration_days": {}}
    for label, k in (("-25%", 0.75), ("+25%", 1.25)):
        d = _v("plant_demand_ml_per_day") * k
        out["plant_demand"][label] = {
            "value": d,
            "payload": water_payload(plant_demand_ml_per_day=d),
            "ceiling_rot_safe": release_rate_ceiling(True, plant_demand_ml_per_day=d),
        }
        e = eff * k
        out["efficiency"][label] = {
            "value": e,
            "payload": water_payload(usable_efficiency=e),
        }
    for days in (14, 21, 28):
        out["duration_days"][days] = {
            "payload": water_payload(duration_days=days),
            "rate_if_payload_fixed": base * eff / days,
            "ceiling_rot_safe": release_rate_ceiling(True),
        }
    return out


def summarise() -> str:
    w = release_window()
    s = sensitivity()
    lines = [
        "Succulent gel pad: derived hard requirements (ALL inputs conf: low)",
        f"  water_payload              = {water_payload():.1f} mL",
        f"  release ceiling, ordinary  = {release_rate_ceiling(False):.1f} mL/day",
        f"  release ceiling, rot-safe  = {release_rate_ceiling(True):.1f} mL/day",
        f"  release window             = {w['lower']:.1f} .. {w['upper']:.1f} mL/day "
        f"(design rate {w['design_rate']:.2f}, inside={w['inside']})",
        "  sensitivity:",
    ]
    for label, r in s["plant_demand"].items():
        lines.append(f"    demand {label}: payload {r['payload']:.1f} mL, rot-safe ceiling {r['ceiling_rot_safe']:.2f} mL/day")
    for label, r in s["efficiency"].items():
        lines.append(f"    efficiency {label}: payload {r['payload']:.1f} mL")
    for days, r in s["duration_days"].items():
        flag = "EXCEEDS ceiling" if r["rate_if_payload_fixed"] > r["ceiling_rot_safe"] else "ok"
        lines.append(f"    {days} days: payload {r['payload']:.1f} mL; 80 mL pad would deliver {r['rate_if_payload_fixed']:.2f} mL/day ({flag})")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summarise())
