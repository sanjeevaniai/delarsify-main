"""
Chat / voice → structured logs
===============================

Turns a free-text or transcribed-voice message from a survivor or caregiver
("had a big spicy takeout at lunch, then had to rush to the loo twice and it was
watery") into structured LARS Manager log entries.

Voice: speech-to-text happens upstream (e.g. the browser Web Speech API in the
front end); this module parses the resulting TEXT. It uses the pluggable,
free-first LLMService, so it runs on Groq/Gemini free tiers, a local Ollama, or a
paid provider — configured by environment, never hard-coded.

The LLM does one narrow job: extract entries as strict JSON matching the schema.
All validation and typing happens deterministically in `models.from_dict`, so a
malformed field drops that one entry (reported in `unparsed`) rather than
corrupting the log.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Optional

from .models import from_dict, LogEntry, TYPE_NAME
from ..services.llm_service import LLMService

SYSTEM_PROMPT = (
    "You convert a patient's or caregiver's plain-language message about their day "
    "into structured health-log entries for a bowel-symptom tracker. "
    "You output ONLY a JSON array. No prose, no explanation."
)

# Enum vocabularies the model must stick to.
_SCHEMA = """
Each entry is an object with "type", "timestamp" (ISO 8601, absolute — resolve
relative times like "lunch"/"this morning"/"2 hours ago" against NOW), and the
fields for that type:

- food:       description, texture(liquid|semi_solid|solid), fiber(low|medium|high),
              spice(none|mild|moderate|high), fat_heavy(bool), large_portion(bool),
              caffeine(bool), dairy(bool)
- fluid:      amount_ml(number), kind(water|electrolyte|caffeinated|alcohol|other),
              electrolyte(bool)
- bowel:      consistency(watery|loose|soft|formed|hard), minutes_on_toilet(number),
              urgency(bool), clustering(bool), incontinence(bool), blood(bool), pain(bool)
- medication: name(e.g. imodium, miralax), took(bool)
- sleep:      slept_well(bool), hours(number), woke_for_bowels(bool)
- activity:   able_to_move_about(bool)
- symptom:    symptom(e.g. "abdominal pain","nausea","dizziness","fever"), severity(1-5)

Rules: emit one entry per distinct event (two bathroom trips = two bowel entries).
Only include fields you have evidence for. If a time isn't stated, use NOW.
Never invent events. Output [] if nothing is loggable.
"""

_FEW_SHOT = (
    'Example — NOW=2026-07-18T20:00:00, message="big spicy curry at lunch, then '
    'rushed to the loo twice around 1 and 2pm, both watery" →\n'
    '[{"type":"food","timestamp":"2026-07-18T12:30:00","description":"spicy curry",'
    '"spice":"high","large_portion":true},'
    '{"type":"bowel","timestamp":"2026-07-18T13:00:00","consistency":"watery","urgency":true},'
    '{"type":"bowel","timestamp":"2026-07-18T14:00:00","consistency":"watery","urgency":true}]'
)


def _build_prompt(text: str, now: datetime) -> str:
    return (f"NOW = {now.isoformat()}\n\nSchema:{_SCHEMA}\n{_FEW_SHOT}\n\n"
            f'Message: "{text.strip()}"\n\nJSON array:')


def _extract_json_array(raw: str) -> list:
    """Pull a JSON array out of the model output (tolerates code fences / stray text)."""
    s = raw.strip()
    s = re.sub(r"^```(?:json)?|```$", "", s, flags=re.MULTILINE).strip()
    try:
        val = json.loads(s)
        return val if isinstance(val, list) else [val]
    except json.JSONDecodeError:
        pass
    m = re.search(r"\[.*\]", s, flags=re.DOTALL)   # first [...] block
    if m:
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            return []
    return []


async def parse_logs(text: str, now: datetime, llm: Optional[LLMService] = None
                     ) -> tuple[list[LogEntry], list[str]]:
    """Parse free text into (entries, unparsed_errors).

    `llm` can be injected for testing; otherwise a default LLMService is built
    from the environment.
    """
    llm = llm or LLMService()
    raw = await llm.generate(_build_prompt(text, now), system_prompt=SYSTEM_PROMPT,
                             temperature=0.0, max_tokens=1200)
    entries: list[LogEntry] = []
    errors: list[str] = []
    for d in _extract_json_array(raw):
        try:
            entries.append(from_dict(d))
        except Exception as e:  # noqa: BLE001 — one bad entry shouldn't sink the batch
            errors.append(f"{d}: {e}")
    return entries, errors


def entry_to_dict(e: LogEntry) -> dict:
    """Serialise a typed entry back to a clean wire dict (for review/confirm in the UI)."""
    from dataclasses import asdict
    from enum import Enum
    d = {k: (v.value if isinstance(v, Enum) else v) for k, v in asdict(e).items()}
    d["timestamp"] = e.timestamp.isoformat()
    d["type"] = TYPE_NAME[type(e)]
    return d
