"""
Standalone FastAPI app for the LARS Likelihood Predictor (LLP) v0.

Deliberately independent of the legacy `app.main` (which is entangled and does not
import cleanly). Run it on its own:

    uvicorn app.llp.llp_app:app --reload --port 8100

Endpoints:
    GET  /llp/health      -> liveness + model version
    GET  /llp/model-card  -> the model card (JSON)
    POST /llp/predict     -> {clinician_view, patient_view}
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional

from .predictor import LLPModel, RiskFactors
from .model_card import MODEL_CARD

app = FastAPI(title="DeLARSify — LARS Likelihood Predictor (LLP) v0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)
_model = LLPModel()


class PredictRequest(BaseModel):
    anastomosis_height_cm: float = Field(..., ge=0, le=25)
    neoadjuvant_radiotherapy: bool
    total_mesorectal_excision: bool
    defunctioning_stoma: bool
    age: Optional[float] = Field(None, ge=0, le=120)
    sex: Optional[str] = None
    bmi: Optional[float] = Field(None, ge=10, le=70)
    smoker: Optional[bool] = None
    diabetes: Optional[bool] = None


@app.get("/llp/health")
def health():
    return {"status": "ok", "model_version": _model.version}


@app.get("/llp/model-card")
def model_card():
    return MODEL_CARD


@app.post("/llp/predict")
def predict(req: PredictRequest):
    rf = RiskFactors(**req.model_dump())
    p = _model.predict(rf)
    return {
        "model_version": _model.version,
        "clinician_view": p.clinician_view(),
        "patient_view": p.patient_view(),
        "disclaimer": p.caveat,
    }
