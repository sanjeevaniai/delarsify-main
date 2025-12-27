"""
LARS API Endpoints

The conversational interface to LARS.
Every conversation updates patient context.
Every response is informed by patient history.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

from ..agents.lars_agent import LARSAgent
from ..memory import ContextManager

router = APIRouter(prefix="/api/lars", tags=["lars"])

# Initialize LARS
context_manager = ContextManager()
lars_agent = LARSAgent(context_manager=context_manager)


# ============================================
# REQUEST/RESPONSE MODELS
# ============================================

class NewPatientRequest(BaseModel):
    """Request to register a new patient."""
    patient_id: str
    name: str
    preferred_name: str
    surgery_type: str = Field(..., description="LAR/Ultra-LAR/Colectomy/other")
    surgery_date: date
    age: Optional[int] = None
    location: Optional[str] = None
    language: str = "English"


class MessageRequest(BaseModel):
    """Request to send a message to LARS."""
    message: str
    who: str = "patient"  # patient/caregiver


class LARSResponse(BaseModel):
    """Response from LARS."""
    response: str
    patient_name: Optional[str] = None
    days_post_op: Optional[int] = None
    session_active: bool = True


class PatientContextResponse(BaseModel):
    """Patient context summary."""
    name: str
    days_post_op: int
    lars_score: int
    severity: str
    trend: str
    total_conversations: int
    last_conversation: Optional[str] = None


# ============================================
# ENDPOINTS
# ============================================

@router.post("/register", response_model=LARSResponse)
async def register_patient(request: NewPatientRequest):
    """
    Register a new patient with LARS.

    This creates their initial context and returns a welcome message.
    """
    # Create the patient context
    context = context_manager.create_context(
        patient_id=request.patient_id,
        name=request.name,
        preferred_name=request.preferred_name,
        surgery_type=request.surgery_type,
        surgery_date=request.surgery_date,
        age=request.age,
        location=request.location,
        language=request.language,
    )

    # Start conversation
    greeting = lars_agent.start_conversation(request.patient_id)

    return LARSResponse(
        response=greeting,
        patient_name=request.preferred_name,
        days_post_op=context.medical.days_post_op if context.medical else None,
    )


@router.post("/chat/{patient_id}", response_model=LARSResponse)
async def chat_with_lars(patient_id: str, request: MessageRequest):
    """
    Send a message to LARS.

    LARS will:
    1. Load your context
    2. Understand your message
    3. Respond with dignity
    4. Update your context

    Every conversation makes LARS know you better.
    """
    # Check if patient exists
    context = context_manager.load_context(patient_id)
    if not context:
        raise HTTPException(
            status_code=404,
            detail="Patient not found. Please register first."
        )

    # Get LARS response
    response = lars_agent.respond(
        patient_id=patient_id,
        message=request.message,
        who=request.who,
    )

    return LARSResponse(
        response=response,
        patient_name=context.name,
        days_post_op=context.days_post_op,
    )


@router.get("/context/{patient_id}", response_model=PatientContextResponse)
async def get_patient_context(patient_id: str):
    """
    Get patient context summary.

    Returns what LARS knows about this patient.
    """
    context = context_manager.load_context(patient_id)
    if not context:
        raise HTTPException(status_code=404, detail="Patient not found.")

    return PatientContextResponse(
        name=context.name,
        days_post_op=context.days_post_op or 0,
        lars_score=context.lars_assessment.current_score if context.lars_assessment else 500,
        severity=context.lars_assessment.severity_tier.value if context.lars_assessment else "Unknown",
        trend=context.lars_assessment.trend.value if context.lars_assessment else "stable",
        total_conversations=context.total_conversations,
        last_conversation=context.last_conversation.isoformat() if context.last_conversation else None,
    )


@router.post("/start/{patient_id}", response_model=LARSResponse)
async def start_conversation(patient_id: str):
    """
    Start a new conversation with LARS.

    Returns a personalized greeting based on patient history.
    """
    context = context_manager.load_context(patient_id)
    if not context:
        raise HTTPException(status_code=404, detail="Patient not found.")

    greeting = lars_agent.start_conversation(patient_id)

    return LARSResponse(
        response=greeting,
        patient_name=context.name,
        days_post_op=context.days_post_op,
    )


@router.post("/end/{patient_id}")
async def end_conversation(patient_id: str):
    """
    End the current conversation.

    Saves any pending context updates.
    """
    lars_agent.end_conversation(patient_id)
    return {"status": "conversation ended", "context_saved": True}


# ============================================
# SYMPTOM & PROGRESS TRACKING
# ============================================

class SymptomUpdate(BaseModel):
    """Symptom update request."""
    symptom_name: str
    frequency: str  # daily/weekly/rare/never
    severity: int = Field(..., ge=0, le=10)
    pattern: Optional[str] = None


class StrategyUpdate(BaseModel):
    """Strategy update request."""
    strategy: str
    in_their_words: str
    works: bool = True


class WinRecord(BaseModel):
    """Win/milestone record request."""
    win: str
    in_their_words: str


@router.post("/symptom/{patient_id}")
async def update_symptom(patient_id: str, symptom: SymptomUpdate):
    """
    Update a symptom profile.

    This updates the patient's context and recalculates their LARS score.
    """
    success = context_manager.update_symptom(
        patient_id=patient_id,
        symptom_name=symptom.symptom_name,
        frequency=symptom.frequency,
        severity=symptom.severity,
        pattern=symptom.pattern,
    )

    if not success:
        raise HTTPException(status_code=404, detail="Patient not found.")

    return {"status": "symptom updated", "symptom": symptom.symptom_name}


@router.post("/strategy/{patient_id}")
async def add_strategy(patient_id: str, strategy: StrategyUpdate):
    """
    Add a strategy that helps (or doesn't help).

    Captured in the patient's own words.
    """
    success = context_manager.add_strategy(
        patient_id=patient_id,
        strategy=strategy.strategy,
        in_their_words=strategy.in_their_words,
        works=strategy.works,
    )

    if not success:
        raise HTTPException(status_code=404, detail="Patient not found.")

    return {"status": "strategy recorded", "works": strategy.works}


@router.post("/win/{patient_id}")
async def record_win(patient_id: str, win: WinRecord):
    """
    Record a win - progress worth celebrating.

    Every win matters. LARS remembers.
    """
    success = context_manager.record_win(
        patient_id=patient_id,
        win=win.win,
        in_their_words=win.in_their_words,
    )

    if not success:
        raise HTTPException(status_code=404, detail="Patient not found.")

    return {"status": "win recorded", "win": win.win}


@router.post("/milestone/{patient_id}")
async def add_milestone(patient_id: str, milestone: str, how_they_felt: Optional[str] = None):
    """
    Add a recovery milestone.

    These are the moments that mark progress.
    """
    success = context_manager.add_milestone(
        patient_id=patient_id,
        milestone=milestone,
        how_they_felt=how_they_felt,
    )

    if not success:
        raise HTTPException(status_code=404, detail="Patient not found.")

    return {"status": "milestone recorded", "milestone": milestone}
