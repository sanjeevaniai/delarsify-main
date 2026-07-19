# LARS Manager — engine (v0)

Pillar two. Takes timestamped daily-life logs (entered by a survivor or caregiver
via chat or voice) and returns **day-tuned, educational** guidance — reasoning
across food, fluid, bowel, medication, sleep, activity, and symptoms *together*,
per the core doctrine (symptoms are coupled signals from one system).

## Principles baked in
- **Non-clinical.** Educational / self-management support. No diagnosis.
- **Never doses medication.** It can *notice* a Miralax/Imodium pattern and route
  it to the care team; it never says to start, stop, or change a dose.
- **Red flags first.** Escalation signals ("when to reach out") surface at the top.
- **Deterministic.** Pass `now` explicitly; the engine never reads the clock.

## Files
- `models.py` — the log schema (`FoodLog`, `FluidLog`, `BowelLog`, `MedicationLog`, `SleepLog`, `ActivityLog`, `SymptomLog` + enums)
- `engine.py` — feature derivation + multi-modal rules + red-flag detection → `recommend(logs, now)`
- `demo.py` — two illustrative days
- `README.md` — this file

## Run
```bash
cd backend && source venv/bin/activate
python -m app.manager.demo
```

## Shape of the output
`recommend(logs, now)` returns:
```
{
  "daily_summary":     {...aggregates...},
  "when_to_reach_out": [ {concern, action, urgency} ],   # RED FLAGS, shown first
  "recommendations":   [ {title, guidance, rationale, category, discuss_with_care_team} ],
  "disclaimer":        "...educational, not medical advice..."
}
```

## Not in this module (by design)
- **Voice/chat → structured logs.** A parsing layer turns free text or speech into
  the `models.py` entries; that lives in front of this engine (front end / LLM),
  not inside it.
- **A REST endpoint.** Add a thin FastAPI route (like `llp/llp_app.py`) when wiring
  the front end; the request body is a list of typed log entries.
- **Persistence.** Logs should live in the unified patient record (Supabase),
  replacing the current `localStorage`-only symptom tracker.
