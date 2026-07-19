"""
DeLARSify unified backend API
=============================

One clean FastAPI app serving all three engines, independent of the legacy
(entangled) `app.main`:

    uvicorn app.service:app --reload --port 8100

    GET  /health
    # LLP — LARS Likelihood Predictor
    POST /llp/predict            GET /llp/model-card
    # Validated LARS score (Emmertsen & Laurberg 2012)
    GET  /lars-score/questionnaire   POST /lars-score/score
    # LARS Manager — educational recommendations from logs
    POST /manager/recommend
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

# Load backend/.env into the environment so LLM_PROVIDER / GROQ_API_KEY etc. are
# picked up (FastAPI does not read .env on its own).
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .llp.predictor import LLPModel, RiskFactors
from .llp.model_card import MODEL_CARD
from .lars_score.validated import score as lars_score, QUESTIONNAIRE
from .manager.engine import recommend as manager_recommend
from .manager.models import (
    FoodLog, FluidLog, BowelLog, MedicationLog, SleepLog, ActivityLog, SymptomLog,
    Texture, FiberLevel, SpiceLevel, Consistency,
)
from .manager.parser import parse_logs, entry_to_dict
from .services.llm_service import LLMConfigError

app = FastAPI(title="DeLARSify API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://localhost:5173",
                   "http://localhost:3000"],
    allow_methods=["*"], allow_headers=["*"],
)
_llp = LLPModel()


@app.get("/health")
def health():
    return {"status": "ok", "service": "delarsify", "engines": ["llp", "lars_score", "manager"]}


# --------------------------------------------------------------------------- #
# LLP
# --------------------------------------------------------------------------- #
class LLPRequest(BaseModel):
    anastomosis_height_cm: float = Field(..., ge=0, le=25)
    neoadjuvant_radiotherapy: bool
    total_mesorectal_excision: bool
    defunctioning_stoma: bool
    age: Optional[float] = Field(None, ge=0, le=120)
    sex: Optional[str] = None
    bmi: Optional[float] = Field(None, ge=10, le=70)
    smoker: Optional[bool] = None
    diabetes: Optional[bool] = None


@app.post("/llp/predict")
def llp_predict(req: LLPRequest):
    p = _llp.predict(RiskFactors(**req.model_dump()))
    return {"model_version": _llp.version, "clinician_view": p.clinician_view(),
            "patient_view": p.patient_view(), "disclaimer": p.caveat}


@app.get("/llp/model-card")
def llp_model_card():
    return MODEL_CARD


# --------------------------------------------------------------------------- #
# Validated LARS score
# --------------------------------------------------------------------------- #
class LARSScoreRequest(BaseModel):
    answers: dict[str, str]   # {item_id: option_key}


@app.get("/lars-score/questionnaire")
def lars_questionnaire():
    return {"instrument": "Emmertsen & Laurberg 2012", "items": QUESTIONNAIRE}


@app.post("/lars-score/score")
def lars_score_endpoint(req: LARSScoreRequest):
    try:
        return lars_score(req.answers).as_dict()
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


# --------------------------------------------------------------------------- #
# Manager
# --------------------------------------------------------------------------- #
class LogIn(BaseModel):
    """A single timestamped log. `type` selects which fields apply."""
    type: str                     # food|fluid|bowel|medication|sleep|activity|symptom
    timestamp: datetime
    # food
    description: Optional[str] = ""
    texture: Optional[str] = None
    fiber: Optional[str] = None
    spice: Optional[str] = None
    fat_heavy: Optional[bool] = False
    large_portion: Optional[bool] = False
    caffeine: Optional[bool] = False
    dairy: Optional[bool] = False
    # fluid
    amount_ml: Optional[float] = None
    kind: Optional[str] = "water"
    electrolyte: Optional[bool] = False
    # bowel
    consistency: Optional[str] = None
    minutes_on_toilet: Optional[float] = None
    urgency: Optional[bool] = False
    clustering: Optional[bool] = False
    incontinence: Optional[bool] = False
    blood: Optional[bool] = False
    pain: Optional[bool] = False
    # medication
    name: Optional[str] = None
    took: Optional[bool] = True
    # sleep
    slept_well: Optional[bool] = True
    hours: Optional[float] = None
    woke_for_bowels: Optional[bool] = False
    # activity
    able_to_move_about: Optional[bool] = True
    # symptom
    symptom: Optional[str] = None
    severity: Optional[int] = 1
    note: Optional[str] = ""


class ManagerRequest(BaseModel):
    logs: list[LogIn]
    now: Optional[datetime] = None    # defaults to latest log timestamp


def _to_entry(l: LogIn):
    t = l.type.strip().lower()
    ts = l.timestamp
    if t == "food":
        return FoodLog(ts, l.description or "", Texture(l.texture or "solid"),
                       FiberLevel(l.fiber or "medium"), SpiceLevel(l.spice or "none"),
                       bool(l.fat_heavy), bool(l.large_portion), bool(l.caffeine), bool(l.dairy))
    if t == "fluid":
        return FluidLog(ts, l.amount_ml or 0.0, l.kind or "water", bool(l.electrolyte))
    if t == "bowel":
        return BowelLog(ts, Consistency(l.consistency or "formed"), l.minutes_on_toilet,
                        bool(l.urgency), bool(l.clustering), bool(l.incontinence),
                        bool(l.blood), bool(l.pain))
    if t == "medication":
        return MedicationLog(ts, l.name or "", bool(l.took), l.note or "")
    if t == "sleep":
        return SleepLog(ts, bool(l.slept_well), l.hours, bool(l.woke_for_bowels))
    if t == "activity":
        return ActivityLog(ts, bool(l.able_to_move_about), l.note or "")
    if t == "symptom":
        return SymptomLog(ts, l.symptom or "", int(l.severity or 1))
    raise HTTPException(status_code=422, detail=f"Unknown log type '{l.type}'")


@app.post("/manager/recommend")
def manager_recommend_endpoint(req: ManagerRequest):
    if not req.logs:
        raise HTTPException(status_code=422, detail="No logs provided")
    try:
        entries = [_to_entry(l) for l in req.logs]
    except ValueError as e:
        raise HTTPException(status_code=422, detail=f"Invalid log value: {e}")
    now = req.now or max(l.timestamp for l in req.logs)
    return manager_recommend(entries, now)


# --------------------------------------------------------------------------- #
# Manager — chat/voice → structured logs (+ optional recommend in one call)
# --------------------------------------------------------------------------- #
class ParseRequest(BaseModel):
    text: str
    now: Optional[datetime] = None


@app.post("/manager/parse")
async def manager_parse(req: ParseRequest):
    """Free text (chat, or voice already transcribed to text) -> structured logs."""
    now = req.now or datetime.now()
    try:
        entries, unparsed = await parse_logs(req.text, now)
    except LLMConfigError as e:
        raise HTTPException(status_code=503, detail=f"Log parsing needs an LLM provider: {e}")
    return {"now": now.isoformat(),
            "logs": [entry_to_dict(e) for e in entries],
            "unparsed": unparsed}


@app.post("/manager/log-and-recommend")
async def manager_log_and_recommend(req: ParseRequest):
    """One-shot: parse a message into logs, then return recommendations."""
    now = req.now or datetime.now()
    try:
        entries, unparsed = await parse_logs(req.text, now)
    except LLMConfigError as e:
        raise HTTPException(status_code=503, detail=f"Log parsing needs an LLM provider: {e}")
    if not entries:
        raise HTTPException(status_code=422,
                            detail="Couldn't find anything loggable in that message.")
    result = manager_recommend(entries, now)
    result["parsed_logs"] = [entry_to_dict(e) for e in entries]
    result["unparsed"] = unparsed
    return result
