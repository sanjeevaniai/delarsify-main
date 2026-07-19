"""
Validated LARS Score (Emmertsen & Laurberg, 2012)
=================================================

The internationally validated instrument for grading Low Anterior Resection
Syndrome. Five items, total 0-42, three categories.

This replaces the earlier, INCORRECT scoring in the repo (three divergent
implementations, none matching the validated weights — the bowel-frequency item
in particular was scored wrong). Measuring LARS correctly is foundational: the
symptom tracker, outcome tracking, and the LLP's outcome label all depend on it.

Reference:
    Emmertsen KJ, Laurberg S. Low anterior resection syndrome score: development
    and validation of a symptom-based scoring system for bowel dysfunction after
    low anterior resection for rectal cancer. Ann Surg. 2012;255(5):922-928.

Scoring (each item -> points; note the frequency item is deliberately
non-monotonic — very low frequency scores HIGH):

    1. Incontinence for flatus:        never 0 | <1/wk 4  | >=1/wk 7
    2. Incontinence for liquid stool:  never 0 | <1/wk 3  | >=1/wk 3
    3. Frequency of bowel movements:   >7/day 4 | 4-7/day 2 | 1-3/day 0 | <1/day 5
    4. Clustering (again within 1 h):  never 0 | <1/wk 9  | >=1/wk 11
    5. Urgency:                        never 0 | <1/wk 11 | >=1/wk 16

    Total 0-42.  0-20 No LARS | 21-29 Minor LARS | 30-42 Major LARS
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Union


# --------------------------------------------------------------------------- #
# Canonical questionnaire — expose so the front end renders the EXACT validated
# wording and options (option `key` -> points). Do not paraphrase the options.
# --------------------------------------------------------------------------- #
QUESTIONNAIRE = [
    {
        "id": "flatus",
        "question": "Incontinence for flatus — do you ever have occasions when you "
                    "cannot control your flatus (wind)?",
        "options": [
            {"key": "never", "label": "No, never", "points": 0},
            {"key": "lt_weekly", "label": "Yes, less than once per week", "points": 4},
            {"key": "ge_weekly", "label": "Yes, at least once per week", "points": 7},
        ],
    },
    {
        "id": "liquid_stool",
        "question": "Incontinence for liquid stool — do you ever have any accidental "
                    "leakage of liquid stool?",
        "options": [
            {"key": "never", "label": "No, never", "points": 0},
            {"key": "lt_weekly", "label": "Yes, less than once per week", "points": 3},
            {"key": "ge_weekly", "label": "Yes, at least once per week", "points": 3},
        ],
    },
    {
        "id": "frequency",
        "question": "Frequency — how often do you open your bowels?",
        "options": [
            {"key": "gt7_day", "label": "More than 7 times per day (24 h)", "points": 4},
            {"key": "4_7_day", "label": "4–7 times per day", "points": 2},
            {"key": "1_3_day", "label": "1–3 times per day", "points": 0},
            {"key": "lt1_day", "label": "Less than once per day", "points": 5},
        ],
    },
    {
        "id": "clustering",
        "question": "Clustering — do you ever have to open your bowels again within "
                    "one hour of the last bowel opening?",
        "options": [
            {"key": "never", "label": "No, never", "points": 0},
            {"key": "lt_weekly", "label": "Yes, less than once per week", "points": 9},
            {"key": "ge_weekly", "label": "Yes, at least once per week", "points": 11},
        ],
    },
    {
        "id": "urgency",
        "question": "Urgency — do you ever have such a strong urge to open your bowels "
                    "that you have to rush to the toilet?",
        "options": [
            {"key": "never", "label": "No, never", "points": 0},
            {"key": "lt_weekly", "label": "Yes, less than once per week", "points": 11},
            {"key": "ge_weekly", "label": "Yes, at least once per week", "points": 16},
        ],
    },
]

# Fast lookup: item_id -> {option_key -> points}
_POINTS = {q["id"]: {o["key"]: o["points"] for o in q["options"]} for q in QUESTIONNAIRE}
_MAX_TOTAL = sum(max(o["points"] for o in q["options"]) for q in QUESTIONNAIRE)  # == 42

CATEGORIES = [(20, "No LARS"), (29, "Minor LARS"), (42, "Major LARS")]


@dataclass
class LARSResult:
    total: int
    category: str
    is_major: bool
    item_points: dict
    max_total: int = _MAX_TOTAL

    def as_dict(self) -> dict:
        return {
            "total": self.total,
            "max_total": self.max_total,
            "category": self.category,
            "is_major_lars": self.is_major,
            "item_points": self.item_points,
            "instrument": "Emmertsen & Laurberg 2012 (validated LARS score)",
        }


def _category(total: int) -> str:
    return next(label for thr, label in CATEGORIES if total <= thr)


def score(answers: dict[str, str]) -> LARSResult:
    """Score a validated LARS questionnaire.

    Args:
        answers: {item_id: option_key} for all five items, e.g.
            {"flatus": "ge_weekly", "liquid_stool": "never", "frequency": "1_3_day",
             "clustering": "lt_weekly", "urgency": "never"}

    Raises:
        ValueError: if an item is missing or an option key is invalid.
    """
    item_points: dict[str, int] = {}
    for q in QUESTIONNAIRE:
        item = q["id"]
        if item not in answers:
            raise ValueError(f"Missing answer for '{item}'")
        key = answers[item]
        if key not in _POINTS[item]:
            valid = ", ".join(_POINTS[item])
            raise ValueError(f"Invalid option '{key}' for '{item}'. Valid: {valid}")
        item_points[item] = _POINTS[item][key]

    total = sum(item_points.values())
    return LARSResult(total=total, category=_category(total),
                      is_major=total >= 30, item_points=item_points)


if __name__ == "__main__":
    import json
    # Sanity: max profile must total 42 and be Major.
    worst = {"flatus": "ge_weekly", "liquid_stool": "ge_weekly", "frequency": "lt1_day",
             "clustering": "ge_weekly", "urgency": "ge_weekly"}
    best = {"flatus": "never", "liquid_stool": "never", "frequency": "1_3_day",
            "clustering": "never", "urgency": "never"}
    mid = {"flatus": "lt_weekly", "liquid_stool": "never", "frequency": "4_7_day",
           "clustering": "lt_weekly", "urgency": "lt_weekly"}
    for name, a in [("worst", worst), ("best", best), ("mid", mid)]:
        print(name, "->", json.dumps(score(a).as_dict()))
    assert score(worst).total == 42 and score(worst).is_major
    assert score(best).total == 0 and score(best).category == "No LARS"
    print("MAX_TOTAL =", _MAX_TOTAL, "(must be 42)")
