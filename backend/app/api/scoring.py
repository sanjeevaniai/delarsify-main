"""
API endpoints for LARS Recovery Score.

These endpoints allow patients to:
1. Submit daily check-ins
2. Get their current recovery score
3. View score history and trends
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from ..scoring import (
    LARSScoreCalculator,
    create_check_in,
    score_to_dict,
)

router = APIRouter(prefix="/api/score", tags=["scoring"])

# In-memory storage for demo (replace with database in production)
user_calculators: dict[str, LARSScoreCalculator] = {}


class CheckInRequest(BaseModel):
    """Daily check-in submission."""

    # Symptoms (1-5 scale, 1=severe, 5=minimal)
    urgency_level: int = Field(..., ge=1, le=5, description="Urgency today (1=severe, 5=minimal)")
    clustering_episodes: int = Field(..., ge=0, description="Number of clustering episodes")
    incontinence_events: int = Field(..., ge=0, description="Number of incontinence events")
    pain_level: int = Field(..., ge=1, le=5, description="Pain level (1=severe, 5=minimal)")

    # Hydration
    fluid_intake_glasses: int = Field(..., ge=0, description="Glasses of fluids today")
    hydration_feeling: int = Field(..., ge=1, le=5, description="How hydrated you feel (1=very dehydrated, 5=well hydrated)")

    # Function
    hours_away_from_bathroom: float = Field(..., ge=0, description="Hours confident being away from bathroom")
    activities_completed: int = Field(..., ge=0, description="Activities you could do today")

    # Stability
    unexpected_symptoms: bool = Field(..., description="Any unexpected symptoms today?")
    pattern_consistent: bool = Field(..., description="Did today follow your usual pattern?")

    # Confidence
    anxiety_level: int = Field(..., ge=1, le=5, description="Anxiety level (1=high anxiety, 5=calm)")
    confidence_leaving_home: int = Field(..., ge=1, le=5, description="Confidence leaving home (1=low, 5=high)")


class ScoreResponse(BaseModel):
    """The LARS Recovery Score response."""
    overall_score: int
    trend_7_day: str
    trend_30_day: str
    dimensions: dict
    highlight: str
    focus_area: str
    questions_for_doctor: list[str]
    calculated_at: str
    disclaimer: str


class CheckInResponse(BaseModel):
    """Response after submitting a check-in."""
    success: bool
    message: str
    check_ins_count: int
    score_available: bool


@router.post("/checkin/{user_id}", response_model=CheckInResponse)
async def submit_check_in(user_id: str, check_in: CheckInRequest):
    """
    Submit a daily check-in.

    Track your daily LARS experience to build your recovery score.
    Consistent check-ins (even brief ones) give you the best insights.
    """
    if user_id not in user_calculators:
        user_calculators[user_id] = LARSScoreCalculator()

    calculator = user_calculators[user_id]

    daily_check_in = create_check_in(
        urgency=check_in.urgency_level,
        clustering=check_in.clustering_episodes,
        incontinence=check_in.incontinence_events,
        pain=check_in.pain_level,
        fluids=check_in.fluid_intake_glasses,
        hydration_feel=check_in.hydration_feeling,
        hours_out=check_in.hours_away_from_bathroom,
        activities=check_in.activities_completed,
        unexpected=check_in.unexpected_symptoms,
        consistent=check_in.pattern_consistent,
        anxiety=check_in.anxiety_level,
        confidence=check_in.confidence_leaving_home,
    )

    calculator.add_check_in(daily_check_in)

    count = len(calculator.check_ins)
    score_available = count >= 3

    if count < 3:
        message = f"Check-in recorded. {3 - count} more days until your score is ready."
    else:
        message = "Check-in recorded. Your score has been updated."

    return CheckInResponse(
        success=True,
        message=message,
        check_ins_count=count,
        score_available=score_available,
    )


@router.get("/current/{user_id}", response_model=ScoreResponse)
async def get_current_score(user_id: str):
    """
    Get your current LARS Recovery Score.

    The score reflects your recent check-ins and shows:
    - Overall recovery trajectory (0-100)
    - Five dimension scores (symptoms, hydration, stability, function, confidence)
    - Trends over 7 and 30 days
    - Personalized insights and questions for your doctor

    Note: This is a personal tracking tool, not a medical assessment.
    """
    if user_id not in user_calculators:
        raise HTTPException(
            status_code=404,
            detail="No check-ins found. Start by submitting your first daily check-in."
        )

    calculator = user_calculators[user_id]
    score = calculator.calculate_score()

    if score is None:
        raise HTTPException(
            status_code=400,
            detail=f"Need at least 3 check-ins to calculate score. You have {len(calculator.check_ins)}."
        )

    return ScoreResponse(**score_to_dict(score))


@router.get("/history/{user_id}")
async def get_score_history(user_id: str, days: int = 30):
    """
    Get score history over time.

    See how your recovery score has evolved. Useful for:
    - Spotting long-term trends
    - Preparing for doctor appointments
    - Understanding what affects your recovery
    """
    if user_id not in user_calculators:
        raise HTTPException(status_code=404, detail="No check-ins found.")

    calculator = user_calculators[user_id]

    # Return check-in summary (not full scores for each day in demo)
    check_ins = calculator.check_ins[:days]

    return {
        "user_id": user_id,
        "total_check_ins": len(calculator.check_ins),
        "period_days": days,
        "check_ins": [
            {
                "date": c.date.isoformat(),
                "urgency": c.urgency_level,
                "hydration": c.hydration_feeling,
                "confidence": c.confidence_leaving_home,
            }
            for c in check_ins
        ],
        "disclaimer": "This history helps you track patterns. Discuss significant changes with your healthcare provider.",
    }


@router.get("/explain")
async def explain_score():
    """
    Understand what the LARS Recovery Score means.

    Returns explanation of the scoring system for patient education.
    """
    return {
        "title": "Understanding Your LARS Recovery Score",
        "overview": (
            "The LARS Recovery Score is a personal tracking tool that helps you "
            "understand your recovery trajectory. It's based on your daily check-ins "
            "and reflects patterns across five dimensions of your experience."
        ),
        "score_ranges": {
            "80-100": "Strong recovery trajectory - your patterns are stable and symptoms well-managed",
            "60-79": "Progressing well - some challenging days but overall positive trend",
            "40-59": "Working through it - support from your care team may be helpful",
            "20-39": "Difficult period - consider reaching out to your healthcare provider",
            "0-19": "Please contact your healthcare provider to discuss your symptoms",
        },
        "dimensions": {
            "symptom_control": "How well your core LARS symptoms (urgency, clustering, incontinence) are managed",
            "hydration_status": "Your fluid intake and hydration consistency - key for LARS stability",
            "system_stability": "Day-to-day consistency - stable patterns indicate recovery progress",
            "daily_function": "Your ability to do daily activities and be away from home",
            "confidence": "Your mental comfort and confidence in managing LARS",
        },
        "how_to_improve": [
            "Check in consistently - daily data gives the best insights",
            "Focus on hydration - even small changes can affect LARS symptoms",
            "Notice patterns - the score helps you see what affects your recovery",
            "Share with your doctor - bring your score trends to appointments",
        ],
        "important_note": (
            "This score is a personal tracking tool, not a medical assessment. "
            "It helps you understand patterns and prepare for conversations with your healthcare team. "
            "Always consult your healthcare provider for medical guidance."
        ),
    }
