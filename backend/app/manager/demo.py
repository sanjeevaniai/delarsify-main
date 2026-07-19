"""Two illustrative days through the LARS Manager engine."""
import json
from datetime import datetime, timedelta

from .models import (FoodLog, FluidLog, BowelLog, MedicationLog, SleepLog,
                     ActivityLog, SymptomLog, Texture, FiberLevel, SpiceLevel, Consistency)
from .engine import recommend

# Fixed reference "now" so the demo is deterministic.
NOW = datetime(2026, 7, 18, 20, 0, 0)
h = lambda n: NOW - timedelta(hours=n)  # noqa: E731


def day_a():
    """High-output, under-hydrated day with a spicy-meal trigger + heavy Imodium use."""
    return [
        FoodLog(h(9), "spicy curry takeout", Texture.SOLID, FiberLevel.HIGH, SpiceLevel.HIGH,
                fat_heavy=True, large_portion=True),
        BowelLog(h(7), Consistency.WATERY, minutes_on_toilet=8, urgency=True, clustering=True),
        BowelLog(h(6), Consistency.WATERY, minutes_on_toilet=5, urgency=True, clustering=True),
        FoodLog(h(5), "coffee + pastry", Texture.SOLID, FiberLevel.LOW, SpiceLevel.NONE, caffeine=True),
        BowelLog(h(4), Consistency.LOOSE, minutes_on_toilet=6, urgency=True),
        MedicationLog(h(6.5), "imodium"),
        MedicationLog(h(3), "imodium"),
        FluidLog(h(8), 250, "water"),
        FluidLog(h(2), 300, "water"),
        ActivityLog(h(3), able_to_move_about=True),
    ]


def day_b():
    """Constipation picture with pain + vomiting — should raise a red flag."""
    return [
        BowelLog(h(60), Consistency.HARD, minutes_on_toilet=25),   # last BM 60h ago
        FluidLog(h(10), 400, "water"),
        SymptomLog(h(5), "abdominal pain", severity=4),
        SymptomLog(h(4), "vomiting", severity=2),
        SymptomLog(h(3), "distension", severity=2),
        SleepLog(h(12), slept_well=False, woke_for_bowels=True),
        ActivityLog(h(6), able_to_move_about=False),
    ]


def show(name, logs):
    out = recommend(logs, NOW)
    print("=" * 78, f"\n{name}\n" + "-" * 78)
    print("summary:", json.dumps(out["daily_summary"]))
    if out["when_to_reach_out"]:
        print("WHEN TO REACH OUT:")
        for rf in out["when_to_reach_out"]:
            print(f"  [{rf['urgency'].upper()}] {rf['concern']} -> {rf['action']}")
    print("recommendations:")
    for r in out["recommendations"]:
        tag = " (discuss w/ care team)" if r["discuss_with_care_team"] else ""
        print(f"  • {r['title']}{tag}\n      {r['guidance']}\n      why: {r['rationale']}")


if __name__ == "__main__":
    show("DAY A — high output, under-hydrated, spicy trigger, heavy Imodium", day_a())
    show("DAY B — constipation with pain/vomiting (red flag)", day_b())
