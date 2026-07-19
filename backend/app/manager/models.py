"""
LARS Manager — log schema
=========================

Timestamped, longitudinal daily-life logs entered by a survivor or caregiver
(via chat or voice; a parsing layer turns free text/speech into these structured
entries — that layer is separate from this engine).

Everything is a time-stamped `LogEntry` subtype. The engine reads a stream of
these and reasons across modalities (food, fluid, bowel, meds, sleep, activity,
symptoms) together — never one axis in isolation.

NON-CLINICAL BY DESIGN: these logs and the engine that reads them inform,
organize, and support. They do not diagnose and do not direct medication dosing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class Texture(str, Enum):
    LIQUID = "liquid"
    SEMI_SOLID = "semi_solid"
    SOLID = "solid"


class FiberLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"          # esp. insoluble fiber — a common LARS trigger


class SpiceLevel(str, Enum):
    NONE = "none"
    MILD = "mild"
    MODERATE = "moderate"
    HIGH = "high"


class Consistency(str, Enum):
    """Stool consistency, watery (diarrhoea) -> hard (constipation)."""
    WATERY = "watery"       # diarrhoea
    LOOSE = "loose"
    SOFT = "soft"
    FORMED = "formed"       # typical
    HARD = "hard"           # constipation


@dataclass
class LogEntry:
    timestamp: datetime


@dataclass
class FoodLog(LogEntry):
    description: str = ""
    texture: Texture = Texture.SOLID
    fiber: FiberLevel = FiberLevel.MEDIUM
    spice: SpiceLevel = SpiceLevel.NONE
    fat_heavy: bool = False
    large_portion: bool = False
    caffeine: bool = False
    dairy: bool = False


@dataclass
class FluidLog(LogEntry):
    amount_ml: float = 0.0
    kind: str = "water"      # water, ORS/electrolyte, caffeinated, alcohol, other
    electrolyte: bool = False


@dataclass
class BowelLog(LogEntry):
    consistency: Consistency = Consistency.FORMED
    minutes_on_toilet: Optional[float] = None
    urgency: bool = False              # had to rush
    clustering: bool = False           # another movement within ~1 h of the last
    incontinence: bool = False         # leakage
    blood: bool = False                # RED FLAG signal
    pain: bool = False


@dataclass
class MedicationLog(LogEntry):
    name: str = ""                     # e.g. "imodium" (loperamide), "miralax", "psyllium"
    took: bool = True
    note: str = ""


@dataclass
class SleepLog(LogEntry):
    slept_well: bool = True
    hours: Optional[float] = None
    woke_for_bowels: bool = False


@dataclass
class ActivityLog(LogEntry):
    able_to_move_about: bool = True
    note: str = ""


@dataclass
class SymptomLog(LogEntry):
    """Free-standing symptoms not tied to a bowel event."""
    symptom: str = ""                  # e.g. "abdominal pain", "bloating", "dizziness",
                                       # "nausea", "vomiting", "fever", "cramping"
    severity: int = 1                  # 1 (mild) .. 5 (severe)


# Common antidiarrhoeal / laxative names, for medication-pattern awareness only.
ANTIDIARRHEAL = {"imodium", "loperamide"}
LAXATIVE = {"miralax", "polyethylene glycol", "peg", "psyllium", "metamucil", "senna",
            "lactulose"}


def from_dict(d: dict) -> LogEntry:
    """Build a typed LogEntry from a plain dict (e.g. LLM parser output or API body).

    Requires 'type' and 'timestamp' (ISO string or datetime). Raises ValueError on
    unknown type, missing timestamp, or invalid enum value.
    """
    t = str(d.get("type", "")).strip().lower()
    ts = d.get("timestamp")
    if isinstance(ts, str):
        ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    if not isinstance(ts, datetime):
        raise ValueError("missing or invalid timestamp")

    def b(k):
        return bool(d.get(k, False))

    if t == "food":
        return FoodLog(ts, d.get("description", ""), Texture(d.get("texture", "solid")),
                       FiberLevel(d.get("fiber", "medium")), SpiceLevel(d.get("spice", "none")),
                       b("fat_heavy"), b("large_portion"), b("caffeine"), b("dairy"))
    if t == "fluid":
        return FluidLog(ts, float(d.get("amount_ml") or 0.0), d.get("kind", "water"),
                        b("electrolyte"))
    if t == "bowel":
        return BowelLog(ts, Consistency(d.get("consistency", "formed")),
                        d.get("minutes_on_toilet"), b("urgency"), b("clustering"),
                        b("incontinence"), b("blood"), b("pain"))
    if t == "medication":
        return MedicationLog(ts, d.get("name", ""), bool(d.get("took", True)), d.get("note", ""))
    if t == "sleep":
        return SleepLog(ts, bool(d.get("slept_well", True)), d.get("hours"), b("woke_for_bowels"))
    if t == "activity":
        return ActivityLog(ts, bool(d.get("able_to_move_about", True)), d.get("note", ""))
    if t == "symptom":
        return SymptomLog(ts, d.get("symptom", ""), int(d.get("severity") or 1))
    raise ValueError(f"unknown log type '{t}'")


# Class -> wire type name, for serialising entries back out.
TYPE_NAME = {FoodLog: "food", FluidLog: "fluid", BowelLog: "bowel",
             MedicationLog: "medication", SleepLog: "sleep", ActivityLog: "activity",
             SymptomLog: "symptom"}
