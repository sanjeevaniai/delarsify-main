"""LARS Manager - Intelligent Triage and Symptom Management.

The LARS Manager applies case doctrines to patient symptoms,
providing intelligent triage that reduces unnecessary escalation
while maintaining safety.

Core Philosophy:
    Reduce unnecessary escalation without increasing risk.
    Replace fear with physiology.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
from enum import Enum
import json
import uuid
from pathlib import Path

from .case_doctrine import (
    CaseDoctrineService,
    EscalationLevel,
    SymptomDomain,
)


class AssessmentStatus(str, Enum):
    """Status of a LARS assessment."""
    IN_PROGRESS = "in_progress"
    AWAITING_REASSESSMENT = "awaiting_reassessment"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class InterventionStatus(str, Enum):
    """Status of an intervention."""
    RECOMMENDED = "recommended"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SymptomReport:
    """A reported symptom with metadata."""
    symptom: str
    severity: int  # 1-10
    duration_hours: float
    domain: Optional[SymptomDomain] = None
    notes: Optional[str] = None


@dataclass
class PatientContext:
    """Context about the patient's current situation."""
    user_id: str
    lars_history: bool = True

    # Recent history
    intake_last_24h: str = "normal"  # normal, reduced, minimal, none
    hydration_type: str = "unknown"  # water_only, ors, mixed, unknown
    recent_illness: bool = False
    illness_type: Optional[str] = None  # viral, bacterial, unknown

    # Current state
    last_bowel_movement_hours: Optional[float] = None
    passing_gas: bool = True
    fever: bool = False
    temperature: Optional[float] = None

    # Medications
    recent_medications: list[str] = field(default_factory=list)
    avoided_nsaids: bool = True


@dataclass
class TriageResult:
    """Result of LARS Manager triage."""
    assessment_id: str
    timestamp: str

    # Red flag check
    red_flags_present: bool
    red_flags_detected: list[str]

    # Doctrine matching
    matched_doctrines: list[dict]
    primary_doctrine: Optional[str]

    # Recommendation
    escalation_level: EscalationLevel
    recommendation: str
    rationale: str

    # Intervention
    intervention_protocol: list[dict]
    reassessment_time: Optional[str]

    # Education
    education_content: dict

    # Tracking
    status: AssessmentStatus


@dataclass
class ReassessmentResult:
    """Result of a scheduled reassessment."""
    original_assessment_id: str
    reassessment_id: str
    timestamp: str

    symptoms_improved: bool
    new_symptoms: list[str]
    red_flags_emerged: bool

    updated_recommendation: str
    next_action: str


class LARSManager:
    """LARS Manager service for intelligent symptom triage."""

    def __init__(self, data_dir: str = "./data/lars_manager"):
        """Initialize LARS Manager."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        (self.data_dir / "assessments").mkdir(exist_ok=True)
        (self.data_dir / "outcomes").mkdir(exist_ok=True)

        # Initialize case doctrine service
        self.doctrine_service = CaseDoctrineService()

        # Active assessments (in production, use database)
        self.active_assessments: dict[str, TriageResult] = {}

    async def assess(
        self,
        symptoms: list[SymptomReport],
        context: PatientContext
    ) -> TriageResult:
        """Perform initial LARS assessment.

        This is the main entry point for symptom triage.

        Args:
            symptoms: List of reported symptoms
            context: Patient context information

        Returns:
            Complete triage result with recommendations
        """
        assessment_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()

        # Step 1: Check red flags FIRST
        symptom_strings = [s.symptom for s in symptoms]
        red_flag_check = self.doctrine_service.check_red_flags(symptom_strings)

        if red_flag_check["red_flags_present"]:
            # Immediate escalation - don't process further
            result = TriageResult(
                assessment_id=assessment_id,
                timestamp=timestamp,
                red_flags_present=True,
                red_flags_detected=red_flag_check["detected"],
                matched_doctrines=[],
                primary_doctrine=None,
                escalation_level=EscalationLevel(red_flag_check["recommendation"]),
                recommendation="Seek medical attention immediately",
                rationale="Red flag symptoms detected that require professional evaluation",
                intervention_protocol=[],
                reassessment_time=None,
                education_content=self._get_red_flag_education(red_flag_check["detected"]),
                status=AssessmentStatus.ESCALATED,
            )
            await self._save_assessment(result)
            return result

        # Step 2: Match symptoms to case doctrines
        context_dict = {
            "reduced_intake": context.intake_last_24h in ["reduced", "minimal", "none"],
            "viral_illness": context.recent_illness and context.illness_type == "viral",
            "plain_water_only": context.hydration_type == "water_only",
            "passing_gas": context.passing_gas,
        }

        matches = self.doctrine_service.match_symptoms(symptom_strings, context_dict)

        # Step 3: Determine recommendation based on matches
        if matches:
            primary = matches[0]
            doctrine = self.doctrine_service.get_doctrine(primary["case_id"])

            # Get intervention protocol
            protocol = self.doctrine_service.get_intervention_protocol(primary["case_id"])

            # Get education content
            education = self.doctrine_service.get_ama_content(primary["case_id"]) or {}

            # Calculate reassessment time
            reassess_time = (datetime.now() + timedelta(hours=4)).isoformat()

            result = TriageResult(
                assessment_id=assessment_id,
                timestamp=timestamp,
                red_flags_present=False,
                red_flags_detected=[],
                matched_doctrines=matches,
                primary_doctrine=primary["case_id"],
                escalation_level=EscalationLevel.SELF_MANAGE,
                recommendation=self._build_recommendation(primary, context),
                rationale=f"Symptoms match known pattern: {primary['title']}. "
                         f"Key insight: {primary['missing_variable']}",
                intervention_protocol=protocol,
                reassessment_time=reassess_time,
                education_content=education,
                status=AssessmentStatus.AWAITING_REASSESSMENT,
            )

        else:
            # No doctrine match - general guidance
            result = TriageResult(
                assessment_id=assessment_id,
                timestamp=timestamp,
                red_flags_present=False,
                red_flags_detected=[],
                matched_doctrines=[],
                primary_doctrine=None,
                escalation_level=EscalationLevel.MONITOR,
                recommendation="Monitor symptoms and maintain hydration",
                rationale="Symptoms don't match a known pattern. "
                         "Continue monitoring and seek help if worsening.",
                intervention_protocol=self._get_general_protocol(),
                reassessment_time=(datetime.now() + timedelta(hours=6)).isoformat(),
                education_content=self._get_general_education(),
                status=AssessmentStatus.AWAITING_REASSESSMENT,
            )

        # Store assessment
        self.active_assessments[assessment_id] = result
        await self._save_assessment(result)

        return result

    async def reassess(
        self,
        assessment_id: str,
        current_symptoms: list[SymptomReport],
        improvement: bool,
        notes: Optional[str] = None
    ) -> ReassessmentResult:
        """Perform scheduled reassessment.

        Args:
            assessment_id: Original assessment ID
            current_symptoms: Current symptom status
            improvement: Whether symptoms have improved
            notes: Additional notes

        Returns:
            Reassessment result with updated recommendations
        """
        reassessment_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()

        original = self.active_assessments.get(assessment_id)

        # Check for new red flags
        symptom_strings = [s.symptom for s in current_symptoms]
        red_flag_check = self.doctrine_service.check_red_flags(symptom_strings)

        if red_flag_check["red_flags_present"]:
            result = ReassessmentResult(
                original_assessment_id=assessment_id,
                reassessment_id=reassessment_id,
                timestamp=timestamp,
                symptoms_improved=False,
                new_symptoms=symptom_strings,
                red_flags_emerged=True,
                updated_recommendation="Red flags detected. Seek medical attention now.",
                next_action="escalate_immediately",
            )

            if original:
                original.status = AssessmentStatus.ESCALATED
                await self._save_assessment(original)

            return result

        if improvement:
            result = ReassessmentResult(
                original_assessment_id=assessment_id,
                reassessment_id=reassessment_id,
                timestamp=timestamp,
                symptoms_improved=True,
                new_symptoms=[],
                red_flags_emerged=False,
                updated_recommendation="Symptoms improving. Continue current approach.",
                next_action="continue_protocol",
            )

            if original:
                # Check if resolved
                max_severity = max((s.severity for s in current_symptoms), default=0)
                if max_severity <= 2:
                    original.status = AssessmentStatus.RESOLVED
                    result.next_action = "resolved"
                    result.updated_recommendation = "Symptoms resolved. Episode documented for learning."

                await self._save_assessment(original)

        else:
            # No improvement - escalate to next level
            result = ReassessmentResult(
                original_assessment_id=assessment_id,
                reassessment_id=reassessment_id,
                timestamp=timestamp,
                symptoms_improved=False,
                new_symptoms=symptom_strings,
                red_flags_emerged=False,
                updated_recommendation="No improvement after intervention. Consider medical consultation.",
                next_action="escalate_to_consult",
            )

            if original:
                original.escalation_level = EscalationLevel.CONSULT
                original.status = AssessmentStatus.ESCALATED
                await self._save_assessment(original)

        return result

    def _build_recommendation(self, match: dict, context: PatientContext) -> str:
        """Build personalized recommendation based on doctrine match."""
        recommendations = []

        # Key insight
        recommendations.append(f"Key insight: {match['missing_variable']}")

        # Context-specific advice
        if context.hydration_type == "water_only":
            recommendations.append(
                "Switch from plain water to oral rehydration solution "
                "(water + salt + small amount of sugar)."
            )

        if context.intake_last_24h in ["minimal", "none"]:
            recommendations.append(
                "Your reduced intake is contributing to symptoms. "
                "Small, frequent sips are better than forcing large amounts."
            )

        if context.recent_illness:
            recommendations.append(
                "Your body is fighting infection and needs electrolytes, "
                "not just water."
            )

        recommendations.append(
            "Follow the intervention protocol below. "
            "Reassessment scheduled to monitor progress."
        )

        return " ".join(recommendations)

    def _get_general_protocol(self) -> list[dict]:
        """Get general intervention protocol when no doctrine matches."""
        return [
            {
                "step": 1,
                "action": "Ensure adequate hydration with electrolytes",
                "rationale": "Hydration is foundational for LARS management",
                "timing": "Ongoing",
            },
            {
                "step": 2,
                "action": "Monitor symptoms and note any changes",
                "rationale": "Tracking helps identify patterns",
                "timing": "Every 2-4 hours",
            },
            {
                "step": 3,
                "action": "Rest and avoid triggers",
                "rationale": "Give your body time to recover",
                "timing": "As needed",
            },
        ]

    def _get_general_education(self) -> dict:
        """Get general education content."""
        return {
            "purpose": "General LARS guidance",
            "key_messages": [
                {
                    "topic": "LARS basics",
                    "message": """
                    After your surgery, your gut works differently. Symptoms that
                    might seem alarming are often your body's new normal signaling.
                    Learning your patterns helps you respond appropriately.
                    """
                }
            ],
            "when_to_seek_help": """
            Seek medical attention if:
            - Symptoms are severe and worsening
            - You develop fever
            - You see blood
            - You can't pass any gas or stool
            - You feel something is seriously wrong
            """
        }

    def _get_red_flag_education(self, red_flags: list[str]) -> dict:
        """Get education content for red flag situations."""
        return {
            "purpose": "Red flag guidance",
            "urgency": "high",
            "key_messages": [
                {
                    "topic": "Why this needs attention",
                    "message": f"""
                    The symptoms you reported ({', '.join(red_flags)}) are
                    warning signs that require professional evaluation.

                    This doesn't mean something is definitely wrong, but
                    these symptoms need to be assessed by a healthcare provider
                    to rule out conditions that need treatment.
                    """
                }
            ],
            "next_steps": [
                "Contact your healthcare provider or go to urgent care/ER",
                "Bring a list of your current symptoms and medications",
                "Mention your LARS/LAR surgery history",
            ]
        }

    async def _save_assessment(self, result: TriageResult) -> None:
        """Save assessment to storage."""
        filepath = self.data_dir / "assessments" / f"{result.assessment_id}.json"

        with open(filepath, 'w') as f:
            json.dump({
                "assessment_id": result.assessment_id,
                "timestamp": result.timestamp,
                "red_flags_present": result.red_flags_present,
                "red_flags_detected": result.red_flags_detected,
                "primary_doctrine": result.primary_doctrine,
                "escalation_level": result.escalation_level.value,
                "recommendation": result.recommendation,
                "rationale": result.rationale,
                "reassessment_time": result.reassessment_time,
                "status": result.status.value,
            }, f, indent=2)

    async def get_assessment(self, assessment_id: str) -> Optional[dict]:
        """Retrieve an assessment by ID."""
        filepath = self.data_dir / "assessments" / f"{assessment_id}.json"

        if filepath.exists():
            with open(filepath, 'r') as f:
                return json.load(f)

        return self.active_assessments.get(assessment_id)

    async def record_outcome(
        self,
        assessment_id: str,
        outcome: str,
        notes: Optional[str] = None
    ) -> dict:
        """Record the final outcome of an assessment.

        This data feeds back into improving case doctrines.

        Args:
            assessment_id: Assessment ID
            outcome: Final outcome (resolved_at_home, escalated_unnecessary,
                     escalated_necessary, hospitalized)
            notes: Additional notes

        Returns:
            Confirmation of outcome recording
        """
        filepath = self.data_dir / "outcomes" / f"{assessment_id}.json"

        outcome_data = {
            "assessment_id": assessment_id,
            "outcome": outcome,
            "recorded_at": datetime.now().isoformat(),
            "notes": notes,
        }

        with open(filepath, 'w') as f:
            json.dump(outcome_data, f, indent=2)

        return {
            "recorded": True,
            "assessment_id": assessment_id,
            "outcome": outcome,
            "message": "Outcome recorded. Thank you for helping improve DeLARSify.",
        }

    def get_statistics(self) -> dict:
        """Get statistics on assessments and outcomes."""
        assessments_dir = self.data_dir / "assessments"
        outcomes_dir = self.data_dir / "outcomes"

        total_assessments = len(list(assessments_dir.glob("*.json")))
        total_outcomes = len(list(outcomes_dir.glob("*.json")))

        # Count by status (simplified)
        return {
            "total_assessments": total_assessments,
            "outcomes_recorded": total_outcomes,
            "active_doctrines": len(self.doctrine_service.doctrines),
            "philosophy": "Reduce unnecessary escalation without increasing risk",
        }
