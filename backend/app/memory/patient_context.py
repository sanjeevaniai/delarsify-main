"""
DeLARSify Patient Context - LARS's Memory of Each Patient

This is LARS's memory. Updated after every conversation.
Read before every interaction. This is how LARS knows you.

Built with lived experience. Treated with dignity.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum
from typing import Optional
import json


class SeverityTier(str, Enum):
    """LARS severity classification."""
    MINIMAL = "Minimal"
    MINOR = "Minor"
    MODERATE = "Moderate"
    SEVERE = "Severe"
    CRITICAL = "Critical"


class Trend(str, Enum):
    """Trend direction."""
    IMPROVING = "improving"
    STABLE = "stable"
    DECLINING = "declining"


class Frequency(str, Enum):
    """Symptom frequency."""
    DAILY = "daily"
    WEEKLY = "weekly"
    RARE = "rare"
    NEVER = "never"


class EmotionalState(str, Enum):
    """Current emotional coping level."""
    COPING = "coping"
    STRUGGLING = "struggling"
    CRISIS = "crisis"


class CaregiverStatus(str, Enum):
    """Caregiver wellbeing status."""
    COPING = "coping"
    TIRED = "tired"
    BURNED_OUT = "burned_out"
    NEEDS_SUPPORT = "needs_support"


# ============================================
# CORE IDENTITY
# ============================================

@dataclass
class PatientIdentity:
    """Who you are."""
    patient_id: str
    name: str
    preferred_name: str  # What they want to be called
    age: Optional[int] = None
    location: Optional[str] = None  # City, country
    language: str = "English"
    timezone: str = "UTC"


# ============================================
# MEDICAL CONTEXT
# ============================================

@dataclass
class MedicalContext:
    """Medical history relevant to LARS."""
    surgery_type: str  # LAR/Ultra-LAR/Colectomy/other
    surgery_date: date
    surgeon_hospital: Optional[str] = None
    ostomy_status: str = "none"  # none/temporary/permanent/reversed
    ostomy_reversal_date: Optional[date] = None
    radiation: bool = False
    radiation_completed: Optional[date] = None
    chemo: bool = False
    chemo_status: str = "none"  # none/ongoing/completed
    chemo_completed: Optional[date] = None

    @property
    def days_post_op(self) -> int:
        """Calculate days since surgery."""
        return (date.today() - self.surgery_date).days

    @property
    def months_post_op(self) -> float:
        """Calculate months since surgery."""
        return self.days_post_op / 30.44


# ============================================
# SYMPTOM TRACKING
# ============================================

@dataclass
class SymptomProfile:
    """Individual symptom tracking."""
    symptom_name: str
    frequency: Frequency
    severity: int  # 0-10
    pattern: Optional[str] = None  # Triggers, timing
    notes: Optional[str] = None


@dataclass
class ValidatedScaleScore:
    """Validated clinical scale scores."""
    scale_name: str  # LARS Score, MSKCC BFI, FACT-C, SF-36
    score: float
    date_administered: date
    administered_by: Optional[str] = None  # self/clinician


@dataclass
class LARSAssessment:
    """Current LARS assessment and symptom profile."""
    current_score: int  # 0-1000 internal score
    confidence_interval: tuple[int, int]  # Lower, upper
    severity_tier: SeverityTier
    trend: Trend

    # Symptom profiles
    symptoms: list[SymptomProfile] = field(default_factory=list)

    # Validated scales if administered
    validated_scores: list[ValidatedScaleScore] = field(default_factory=list)


# ============================================
# RECOVERY PREDICTION
# ============================================

@dataclass
class RecoveryPrediction:
    """Recovery trajectory prediction."""
    timeframe: str  # "3 months", "6 months", etc.
    predicted_improvement_percent: float
    confidence: str  # low/medium/high


@dataclass
class RecoveryProbability:
    """Overall recovery probability assessment."""
    current_score: int  # 0-1000
    confidence_interval: tuple[int, int]
    predicted_trajectory: str  # What to expect

    predictions: list[RecoveryPrediction] = field(default_factory=list)
    factors_helping: list[str] = field(default_factory=list)
    factors_slowing: list[str] = field(default_factory=list)


# ============================================
# WHAT WORKS FOR YOU
# ============================================

@dataclass
class FoodEntry:
    """Food tracking."""
    food: str
    reaction: Optional[str] = None  # For trigger foods
    date_learned: Optional[date] = None


@dataclass
class MedicationEntry:
    """Medication/supplement tracking."""
    name: str
    dose: Optional[str] = None
    helps_with: Optional[str] = None
    effectiveness: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class StrategyEntry:
    """Strategy that helps or doesn't."""
    strategy: str
    in_their_words: str  # Their exact description
    date_learned: date
    works: bool = True  # True = helps, False = doesn't work


@dataclass
class WhatWorksForYou:
    """Personalized what works/doesn't work."""
    safe_foods: list[FoodEntry] = field(default_factory=list)
    trigger_foods: list[FoodEntry] = field(default_factory=list)
    medications: list[MedicationEntry] = field(default_factory=list)
    strategies_that_help: list[StrategyEntry] = field(default_factory=list)
    what_doesnt_work: list[StrategyEntry] = field(default_factory=list)


# ============================================
# EMOTIONAL LANDSCAPE
# ============================================

@dataclass
class EmotionEntry:
    """Individual emotion tracking."""
    emotion: str  # Frustration, Embarrassment, Grief, Hope, Isolation
    frequency: str  # often/sometimes/rare
    triggers: Optional[str] = None


@dataclass
class WinEntry:
    """Wins and progress."""
    win: str
    in_their_words: str
    date: date


@dataclass
class EmotionalLandscape:
    """Emotional state and concerns."""
    current_state: EmotionalState
    primary_concern: Optional[str] = None  # physical/social/intimacy/work/identity

    emotions: list[EmotionEntry] = field(default_factory=list)
    dignity_concerns: list[str] = field(default_factory=list)
    wins: list[WinEntry] = field(default_factory=list)


# ============================================
# LIFE IMPACT
# ============================================

@dataclass
class LifeImpact:
    """Impact on daily life."""
    work_status: str  # working/modified/leave/retired/unable
    work_impact: Optional[str] = None

    social_life: str  # active/limited/withdrawn
    social_concerns: Optional[str] = None

    relationships: str  # supportive/strained/isolated
    intimacy_concerns: Optional[str] = None  # Handled with dignity

    activities_stopped: list[str] = field(default_factory=list)
    activities_adapted: list[str] = field(default_factory=list)
    activities_maintained: list[str] = field(default_factory=list)


# ============================================
# CAREGIVER CONTEXT
# ============================================

@dataclass
class CaregiverCheckIn:
    """Caregiver check-in record."""
    date: date
    mood: str
    key_quote: Optional[str] = None


@dataclass
class CaregiverContext:
    """Caregiver information and status."""
    name: Optional[str] = None
    relationship: Optional[str] = None
    status: CaregiverStatus = CaregiverStatus.COPING
    involvement: str = "medium"  # high/medium/low

    concerns: list[str] = field(default_factory=list)
    needs: list[str] = field(default_factory=list)
    check_ins: list[CaregiverCheckIn] = field(default_factory=list)

    @property
    def last_check_in(self) -> Optional[CaregiverCheckIn]:
        return self.check_ins[-1] if self.check_ins else None


# ============================================
# CONVERSATION HISTORY
# ============================================

@dataclass
class ConversationRecord:
    """Single conversation record."""
    date: datetime
    who: str  # patient/caregiver
    duration_minutes: Optional[int] = None
    mood: Optional[str] = None
    physical_status: Optional[str] = None
    topics: list[str] = field(default_factory=list)
    key_quote: Optional[str] = None
    pattern_detected: Optional[str] = None
    lars_note: Optional[str] = None  # What LARS should remember


# ============================================
# PATTERNS OVER TIME
# ============================================

@dataclass
class WeeklyTrend:
    """Weekly trend data."""
    week_number: int
    lars_score: int
    trend_direction: str  # ↑↓→
    notable_event: Optional[str] = None
    avg_mood: Optional[float] = None
    mood_context: Optional[str] = None


@dataclass
class IdentifiedPattern:
    """Pattern detected over time."""
    pattern: str
    description: str
    confidence_percent: int


@dataclass
class PatternsOverTime:
    """Longitudinal patterns."""
    weekly_trends: list[WeeklyTrend] = field(default_factory=list)
    identified_patterns: list[IdentifiedPattern] = field(default_factory=list)


# ============================================
# MILESTONES
# ============================================

@dataclass
class Milestone:
    """Recovery milestone."""
    date: date
    milestone: str
    how_they_felt: Optional[str] = None


# ============================================
# CLINICAL NOTES (Provider View Only)
# ============================================

@dataclass
class ClinicalNotes:
    """Clinical notes for provider view."""
    red_flags: list[str] = field(default_factory=list)
    discuss_with_doctor: list[str] = field(default_factory=list)
    referral_suggestions: list[str] = field(default_factory=list)  # PT, dietitian, etc.


# ============================================
# LARS'S APPROACH FOR THIS PATIENT
# ============================================

@dataclass
class LARSApproach:
    """How LARS should interact with this patient."""
    tone: str = "gentle"  # direct/gentle/warm/humor okay
    pacing: str = "slow"  # how much info at once
    what_helps: list[str] = field(default_factory=list)
    what_to_avoid: list[str] = field(default_factory=list)

    opening_that_works: Optional[str] = None
    when_struggling_approach: Optional[str] = None

    do_not: list[str] = field(default_factory=list)


# ============================================
# LIVED EXPERIENCE WISDOM
# ============================================

@dataclass
class LivedExperienceInsight:
    """Wisdom from Suneeta's journey."""
    insight: str
    when_to_share: str
    shared_on: Optional[date] = None  # Track if already shared


# ============================================
# THE COMPLETE PATIENT CONTEXT
# ============================================

@dataclass
class PatientContext:
    """
    Complete patient context - LARS's memory of this patient.

    Updated after every conversation.
    Read before every interaction.
    Treated with dignity. Always.
    """

    # Meta
    generated: datetime
    last_conversation: Optional[datetime] = None
    total_conversations: int = 0

    # Core sections
    identity: PatientIdentity = None
    medical: MedicalContext = None
    lars_assessment: LARSAssessment = None
    recovery: RecoveryProbability = None
    what_works: WhatWorksForYou = None
    emotional: EmotionalLandscape = None
    life_impact: LifeImpact = None
    caregiver: CaregiverContext = None

    # History
    conversations: list[ConversationRecord] = field(default_factory=list)
    patterns: PatternsOverTime = None
    milestones: list[Milestone] = field(default_factory=list)

    # Clinical
    clinical_notes: ClinicalNotes = None

    # LARS approach
    approach: LARSApproach = None

    # Lived experience
    lived_experience_insights: list[LivedExperienceInsight] = field(default_factory=list)

    @property
    def recent_conversations(self) -> list[ConversationRecord]:
        """Get conversations from last 7 days."""
        cutoff = datetime.now().replace(hour=0, minute=0, second=0) - timedelta(days=7)
        return [c for c in self.conversations if c.date >= cutoff]

    @property
    def name(self) -> str:
        """Get preferred name or name."""
        if self.identity:
            return self.identity.preferred_name or self.identity.name
        return "Friend"

    @property
    def days_post_op(self) -> Optional[int]:
        """Days since surgery."""
        if self.medical:
            return self.medical.days_post_op
        return None

    def to_prompt_context(self) -> str:
        """Generate context string for LARS's prompt."""
        lines = []

        if self.identity:
            lines.append(f"Patient: {self.name}")
            if self.identity.age:
                lines.append(f"Age: {self.identity.age}")

        if self.medical:
            lines.append(f"Surgery: {self.medical.surgery_type} on {self.medical.surgery_date}")
            lines.append(f"Days post-op: {self.medical.days_post_op}")

        if self.lars_assessment:
            lines.append(f"LARS Score: {self.lars_assessment.current_score} ({self.lars_assessment.severity_tier.value})")
            lines.append(f"Trend: {self.lars_assessment.trend.value}")

            if self.lars_assessment.symptoms:
                top_symptoms = [s.symptom_name for s in self.lars_assessment.symptoms[:3]]
                lines.append(f"Primary symptoms: {', '.join(top_symptoms)}")

        if self.emotional:
            lines.append(f"Emotional state: {self.emotional.current_state.value}")
            if self.emotional.primary_concern:
                lines.append(f"Primary concern: {self.emotional.primary_concern}")

        if self.what_works and self.what_works.strategies_that_help:
            strategies = [s.strategy for s in self.what_works.strategies_that_help[:2]]
            lines.append(f"What helps them: {', '.join(strategies)}")

        if self.approach:
            lines.append(f"Tone preference: {self.approach.tone}")
            if self.approach.what_to_avoid:
                lines.append(f"Avoid: {', '.join(self.approach.what_to_avoid)}")

        if self.last_conversation:
            lines.append(f"Last conversation: {self.last_conversation.strftime('%Y-%m-%d')}")

        return "\n".join(lines)


# Need timedelta for recent_conversations
from datetime import timedelta
