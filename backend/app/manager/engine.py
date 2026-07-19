"""
LARS Manager — recommendation engine (v0)
=========================================

Reads a stream of timestamped logs and returns day-tuned, EDUCATIONAL guidance,
reasoning across modalities together (the core doctrine: symptoms are coupled
signals from one system, not independent events).

Safety & scope (non-negotiable):
  * NON-CLINICAL. Educational/self-management support only. No diagnosis.
  * NEVER directs medication dosing. It may *notice* a medication pattern and
    route it to the care team; it never says to start/stop/change a dose.
  * RED FLAGS FIRST. Escalation signals ("when to reach out") surface at the top.

Deterministic & testable: pass `now` explicitly; the engine never reads the
system clock.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from .models import (
    LogEntry, FoodLog, FluidLog, BowelLog, MedicationLog, SleepLog, ActivityLog,
    SymptomLog, Consistency, FiberLevel, SpiceLevel, ANTIDIARRHEAL, LAXATIVE,
)

TARGET_FLUID_ML = 1500          # rough minimum; educational, not a prescription
TRIGGER_LOOKBACK_H = 4          # food -> subsequent bowel-event window


# --------------------------------------------------------------------------- #
# Derived features
# --------------------------------------------------------------------------- #
@dataclass
class Features:
    fluid_ml_24h: float = 0.0
    electrolyte_24h: bool = False
    bowel_count_24h: int = 0
    watery_24h: int = 0
    hard_24h: int = 0
    urgency_24h: int = 0
    clustering_24h: int = 0
    incontinence_24h: int = 0
    minutes_toilet_24h: float = 0.0
    hours_since_last_bowel: Optional[float] = None
    blood: bool = False
    bowel_pain: bool = False
    antidiarrheal_24h: int = 0
    laxative_24h: int = 0
    slept_well: Optional[bool] = None
    woke_for_bowels: bool = False
    able_to_move: Optional[bool] = None
    trigger_hits: list = field(default_factory=list)   # (food_desc, event_time)
    symptoms: dict = field(default_factory=dict)       # symptom -> max severity


def _within(ts: datetime, now: datetime, hours: float) -> bool:
    return timedelta(0) <= (now - ts) <= timedelta(hours=hours)


def derive_features(logs: list[LogEntry], now: datetime) -> Features:
    f = Features()
    bowel_times: list[datetime] = []

    for e in logs:
        recent = _within(e.timestamp, now, 24)

        if isinstance(e, FluidLog):
            if recent:
                f.fluid_ml_24h += e.amount_ml
                if e.electrolyte:
                    f.electrolyte_24h = True

        elif isinstance(e, BowelLog):
            if e.timestamp <= now:
                bowel_times.append(e.timestamp)
            if e.blood:
                f.blood = True
            if e.pain:
                f.bowel_pain = True
            if recent:
                f.bowel_count_24h += 1
                if e.consistency == Consistency.WATERY:
                    f.watery_24h += 1
                if e.consistency == Consistency.HARD:
                    f.hard_24h += 1
                f.urgency_24h += int(e.urgency)
                f.clustering_24h += int(e.clustering)
                f.incontinence_24h += int(e.incontinence)
                f.minutes_toilet_24h += e.minutes_on_toilet or 0.0

        elif isinstance(e, MedicationLog) and e.took and recent:
            name = e.name.strip().lower()
            if name in ANTIDIARRHEAL:
                f.antidiarrheal_24h += 1
            if name in LAXATIVE:
                f.laxative_24h += 1

        elif isinstance(e, SleepLog) and _within(e.timestamp, now, 24):
            f.slept_well = e.slept_well
            f.woke_for_bowels = f.woke_for_bowels or e.woke_for_bowels

        elif isinstance(e, ActivityLog) and recent:
            f.able_to_move = e.able_to_move_about

        elif isinstance(e, SymptomLog) and recent:
            s = e.symptom.strip().lower()
            f.symptoms[s] = max(f.symptoms.get(s, 0), e.severity)

    if bowel_times:
        f.hours_since_last_bowel = (now - max(bowel_times)).total_seconds() / 3600.0

    # Trigger correlation: bowel events with urgency/clustering/watery preceded
    # (<= lookback) by a "provoking" food. Look across up to 72 h.
    provoking = [
        e for e in logs if isinstance(e, FoodLog) and _within(e.timestamp, now, 72)
        and (e.spice == SpiceLevel.HIGH or e.fiber == FiberLevel.HIGH
             or e.fat_heavy or e.large_portion or e.caffeine)
    ]
    events = [
        e for e in logs if isinstance(e, BowelLog) and _within(e.timestamp, now, 72)
        and (e.urgency or e.clustering or e.consistency == Consistency.WATERY)
    ]
    for ev in events:
        for food in provoking:
            if timedelta(0) <= (ev.timestamp - food.timestamp) <= timedelta(hours=TRIGGER_LOOKBACK_H):
                f.trigger_hits.append((food.description or "a flagged food", ev.timestamp))
                break
    return f


# --------------------------------------------------------------------------- #
# Output
# --------------------------------------------------------------------------- #
@dataclass
class Recommendation:
    title: str
    guidance: str
    rationale: str
    category: str
    discuss_with_care_team: bool = False


@dataclass
class RedFlag:
    concern: str
    action: str
    urgency: str  # "urgent" | "soon"


DISCLAIMER = (
    "DeLARSify Manager gives educational, self-management support based on your "
    "own logs. It is not medical advice, it does not diagnose, and it never tells "
    "you to start, stop, or change a medication or its dose. Anything in 'When to "
    "reach out', and any medication question, is for your care team."
)


def _red_flags(f: Features) -> list[RedFlag]:
    flags: list[RedFlag] = []
    sym = f.symptoms

    def has(name, sev=1):
        return sym.get(name, 0) >= sev

    if f.blood:
        flags.append(RedFlag(
            "Blood noted with a bowel movement",
            "Contact your care team promptly to have this checked.", "soon"))
    # Possible obstruction picture
    no_bm = f.hours_since_last_bowel is not None and f.hours_since_last_bowel >= 48
    if (has("vomiting") or f.bowel_pain or has("abdominal pain", 3) or has("distension")) and no_bm:
        flags.append(RedFlag(
            "No bowel movement for 2+ days with pain, distension, or vomiting",
            "This can signal a blockage — seek urgent medical care.", "urgent"))
    if has("fever", 1) and (f.bowel_pain or has("abdominal pain", 2)):
        flags.append(RedFlag(
            "Fever together with abdominal symptoms",
            "Contact your care team today / seek urgent care.", "urgent"))
    if (has("dizziness") or has("lightheaded")) and (f.watery_24h or f.bowel_count_24h >= 6) \
            and f.fluid_ml_24h < TARGET_FLUID_ML:
        flags.append(RedFlag(
            "Light-headedness with high output and low fluids",
            "This can be dehydration — rehydrate now and contact your care team "
            "if it continues.", "urgent"))
    if has("abdominal pain", 4) or has("cramping", 4):
        flags.append(RedFlag(
            "Severe or worsening abdominal pain",
            "Contact your care team.", "soon"))
    return flags


def recommend(logs: list[LogEntry], now: datetime) -> dict:
    f = derive_features(logs, now)
    recs: list[Recommendation] = []

    # 1. Hydration (the hydration-LARS coupling from the doctrine)
    if (f.watery_24h or f.bowel_count_24h >= 5) and f.fluid_ml_24h < TARGET_FLUID_ML:
        recs.append(Recommendation(
            "Rebuild your fluids and salts",
            "With higher output today and fluids on the low side, sip water plus an "
            "electrolyte/ORS drink through the day rather than a lot at once."
            + ("" if f.electrolyte_24h else " You haven't logged an electrolyte drink today."),
            f"~{int(f.fluid_ml_24h)} ml logged in 24 h with "
            f"{f.watery_24h} loose/watery of {f.bowel_count_24h} movements.",
            "hydration"))

    # 2. Dietary trigger pattern
    if len(f.trigger_hits) >= 2:
        foods = ", ".join(sorted({d for d, _ in f.trigger_hits}))
        recs.append(Recommendation(
            "A possible food–symptom pattern",
            "Urgency/clustering/loose stools have followed certain foods within a few "
            f"hours ({foods}). You could try spacing out or reducing these and see if "
            "it settles — and mention the pattern to your care team.",
            f"{len(f.trigger_hits)} bowel events followed a flagged food within "
            f"{TRIGGER_LOOKBACK_H} h.", "diet", discuss_with_care_team=True))

    # 3. Constipation picture
    if (f.hours_since_last_bowel is not None and f.hours_since_last_bowel >= 48) or \
            (f.hard_24h and f.minutes_toilet_24h >= 20):
        recs.append(Recommendation(
            "Things feel slow — gentle support",
            "Warm fluids, soluble fibre (e.g. oats), and light movement can help things "
            "along. If you use a laxative, keep it in the routine your care team set — "
            "any dose change is a conversation with them.",
            (f"~{f.hours_since_last_bowel:.0f} h since last movement"
             if f.hours_since_last_bowel is not None else "hard stools with straining")
            + ".", "bowel", discuss_with_care_team=True))

    # 4. Clustering / urgency burden
    if (f.urgency_24h + f.clustering_24h) >= 3:
        recs.append(Recommendation(
            "Taking the pressure off clustering",
            "On high-urgency days, a planned sit after meals and knowing where "
            "bathrooms are can restore some control. This is common and it is not a "
            "setback.",
            f"{f.urgency_24h} urgency and {f.clustering_24h} clustering episodes in 24 h.",
            "coping"))

    # 5. Sleep coupling
    if f.slept_well is False or f.woke_for_bowels:
        recs.append(Recommendation(
            "Protecting your sleep",
            "Bowel symptoms and sleep feed each other. Finishing your last meal and "
            "big fluids a couple of hours before bed can reduce night-time trips.",
            "poor sleep" + (" with night-time bowel waking" if f.woke_for_bowels else "")
            + " logged.", "sleep"))

    # 6. Mobility
    if f.able_to_move is False:
        recs.append(Recommendation(
            "Small movements count",
            "When you're up to it, even short, gentle walks help gut motility and "
            "confidence. Rest is fine too — go by how you feel.",
            "reduced mobility logged.", "activity"))

    # 7. Medication-pattern awareness (never a dose instruction)
    if f.antidiarrheal_24h >= 2:
        recs.append(Recommendation(
            "Worth flagging to your care team",
            "You've relied on anti-diarrhoeal support more than usual today. That's "
            "useful information for your care team to see — it can guide the plan.",
            f"{f.antidiarrheal_24h} anti-diarrhoeal doses logged in 24 h.",
            "medication", discuss_with_care_team=True))
    if f.antidiarrheal_24h and f.laxative_24h:
        recs.append(Recommendation(
            "An up-and-down pattern to share",
            "Using both an anti-diarrhoeal and a laxative in the same day can mean the "
            "pattern is swinging. Share this with your care team so they can help you "
            "steady it.",
            "both anti-diarrhoeal and laxative logged in 24 h.",
            "medication", discuss_with_care_team=True))

    if not recs:
        recs.append(Recommendation(
            "Steady day — keep logging",
            "Nothing stands out today. Consistent logging is what lets patterns show "
            "up early, so keep it going.",
            "no strong signals in the last 24 h.", "general"))

    summary = {
        "fluid_ml_24h": round(f.fluid_ml_24h),
        "bowel_movements_24h": f.bowel_count_24h,
        "loose_or_watery_24h": f.watery_24h,
        "urgency_episodes_24h": f.urgency_24h,
        "clustering_episodes_24h": f.clustering_24h,
        "hours_since_last_bowel": (round(f.hours_since_last_bowel, 1)
                                   if f.hours_since_last_bowel is not None else None),
        "slept_well": f.slept_well,
    }
    return {
        "daily_summary": summary,
        "when_to_reach_out": [rf.__dict__ for rf in _red_flags(f)],
        "recommendations": [r.__dict__ for r in recs],
        "disclaimer": DISCLAIMER,
    }
