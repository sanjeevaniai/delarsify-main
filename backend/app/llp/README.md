# LLP — LARS Likelihood Predictor (v0)

Pre-operative estimate of the probability of **major LARS** (LARS score ≥ 30)
after sphincter-preserving rectal cancer surgery. Replaces the old hard-coded
mock calculator with a real, auditable engine.

> **v0 is illustrative, not validated.** Coefficients are literature-informed
> *priors*, not fitted to data. Do not use for clinical decisions. See
> `MODEL_CARD.md` and the `path_to_v1` section for how this becomes real
> (institutional outcome data → re-fit → calibrate → independent trust evaluation).

## Files
- `predictor.py` — the engine (`RiskFactors`, `LLPModel`, calibration hook, explainability, clinician + patient views)
- `model_card.py` — model card (`MODEL_CARD` dict + `to_markdown()`)
- `MODEL_CARD.md` — rendered model card
- `llp_app.py` — standalone FastAPI (independent of the legacy `app.main`)
- `demo.py` — runs three representative profiles
- `demo_output.txt` — sample output

## Run it
`backend/` is at the repo root — i.e. `delarsify-main/backend`
(full local path: `/Users/suneetamodekurty2o/Downloads/DeLARSify/delarsify-main/backend`).

```bash
# from the repo root (delarsify-main/)
cd backend
python -m venv venv && source venv/bin/activate
pip install fastapi "uvicorn[standard]" pydantic numpy

# quick check — three profiles, both audiences
python -m app.llp.demo

# serve the API
uvicorn app.llp.llp_app:app --reload --port 8100
# POST /llp/predict   GET /llp/model-card   GET /llp/health
```

## Example request
```bash
curl -X POST http://localhost:8100/llp/predict -H "Content-Type: application/json" -d '{
  "anastomosis_height_cm": 3,
  "neoadjuvant_radiotherapy": true,
  "total_mesorectal_excision": true,
  "defunctioning_stoma": true,
  "age": 55, "sex": "female", "bmi": 27
}'
```
Returns a `clinician_view` (probability, risk band, contributing factors, confidence)
and a `patient_view` (natural-frequency plain language), plus the disclaimer.

## Why this is the spine
1. It's the concrete artifact for a Mayo Clinic Platform application — a working
   model with an honest v0→v1 data ask.
2. It's built to be trust-evaluated independently: the calibration hook, the
   per-factor explainability, and the flagged (disputed) sex effect are
   first-class surfaces, so an arm's-length evaluator can assess it without any
   special access or inside knowledge.
