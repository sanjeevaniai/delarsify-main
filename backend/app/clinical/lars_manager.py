"""LARS Manager - Educational Support and Care Navigation.

Helps patients understand their symptoms and know when to
contact their healthcare provider.

IMPORTANT DISCLAIMER:
    This system provides EDUCATION and CARE NAVIGATION, not medical advice.
    It does not diagnose, treat, or provide treatment recommendations.
    Always consult your healthcare provider for medical decisions.

Core Philosophy:
    Help patients understand their bodies to have better
    conversations with their healthcare team.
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
    GuidanceLevel,
    SymptomDomain,
)


class AssessmentType(str, Enum):
    """Type of assessment provided."""
    EDUCATIONAL = "educational"  # Information only
    CARE_NAVIGATION = "care_navigation"  # Guidance on when to seek care


@dataclass
class SymptomDescription:
    """A described symptom for educational matching."""
    description: str
    severity: int  # 1-10 (self-reported)
    duration_description: str
    domain: Optional[SymptomDomain] = None
    notes: Optional[str] = None


@dataclass
class PatientContext:
    """Context for educational matching - NOT for diagnosis."""
    user_id: str
    has_lars_history: bool = True

    # Context for pattern matching
    currently_ill: bool = False
    reduced_intake: bool = False
    hydration_type: str = "unknown"

    # For care navigation
    passing_gas: bool = True
    has_fever: bool = False

    # Important disclaimer
    disclaimer_acknowledged: bool = False


@dataclass
class EducationalResult:
    """Result of educational assessment.

    DISCLAIMER: This is educational information only, not medical advice.
    """
    assessment_id: str
    timestamp: str
    assessment_type: AssessmentType

    # Disclaimer (always present)
    disclaimer: str

    # Care navigation
    seek_care_recommended: bool
    seek_care_reasons: list[str]
    care_guidance: str

    # Educational content (only if no immediate care needed)
    educational_matches: list[dict]
    key_insights: list[str]
    questions_for_doctor: list[str]

    # Patient education
    understanding_content: dict

    # Always included
    important_note: str = """
        This information is for educational purposes only.
        It does not replace professional medical advice.
        Always consult your healthcare provider with concerns.
    """


class LARSEducationalSupport:
    """LARS Educational Support - helps patients understand and navigate care.

    IMPORTANT: This is NOT a triage system. It provides:
    1. Educational content to help patients understand symptoms
    2. Guidance on when to contact healthcare providers
    3. Questions to discuss with their care team

    It does NOT:
    - Diagnose conditions
    - Recommend treatments
    - Replace medical advice
    """

    # Service disclaimer
    DISCLAIMER = """
    IMPORTANT DISCLAIMER:
    This service provides educational information only.
    It does not provide medical advice, diagnosis, or treatment recommendations.
    Always consult your healthcare provider for medical decisions.
    If you're experiencing a medical emergency, call emergency services immediately.
    """

    def __init__(self, data_dir: str = "./data/lars_support"):
        """Initialize educational support service."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        (self.data_dir / "sessions").mkdir(exist_ok=True)

        # Initialize case doctrine service for education
        self.doctrine_service = CaseDoctrineService()

    async def provide_educational_support(
        self,
        symptoms: list[SymptomDescription],
        context: PatientContext
    ) -> EducationalResult:
        """Provide educational support based on described symptoms.

        This is for EDUCATION only, not diagnosis or treatment.

        Args:
            symptoms: List of described symptoms
            context: Patient context

        Returns:
            Educational result with guidance
        """
        assessment_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()

        # ALWAYS check for seek-care indicators first
        symptom_strings = [s.description for s in symptoms]
        care_check = self.doctrine_service.check_for_seek_care_conditions(symptom_strings)

        # Add context-based care recommendations
        additional_care_reasons = []
        if context.has_fever:
            additional_care_reasons.append("fever reported")
            care_check["seek_care_recommended"] = True
        if not context.passing_gas and any(s.duration_description for s in symptoms if "hours" in s.duration_description.lower()):
            additional_care_reasons.append("prolonged inability to pass gas")
            care_check["seek_care_recommended"] = True

        all_care_reasons = care_check.get("concerns_identified", []) + additional_care_reasons

        # If care is recommended, prioritize that message
        if care_check["seek_care_recommended"]:
            return EducationalResult(
                assessment_id=assessment_id,
                timestamp=timestamp,
                assessment_type=AssessmentType.CARE_NAVIGATION,
                disclaimer=self.DISCLAIMER,
                seek_care_recommended=True,
                seek_care_reasons=all_care_reasons,
                care_guidance="""
                Based on what you've shared, we recommend contacting your
                healthcare provider. They can properly evaluate your symptoms
                and provide appropriate care.

                If you're experiencing severe symptoms or feel this is an
                emergency, please call emergency services or go to the
                nearest emergency room.
                """,
                educational_matches=[],
                key_insights=[],
                questions_for_doctor=[
                    "I'm experiencing these symptoms: " + ", ".join(symptom_strings),
                    "How should I manage these symptoms?",
                    "What warning signs should I watch for?",
                ],
                understanding_content={
                    "message": "Please prioritize contacting your healthcare provider.",
                    "next_steps": [
                        "Contact your healthcare provider or clinic",
                        "If severe or emergency, call emergency services",
                        "Have your symptom list ready to share",
                    ]
                },
            )

        # No immediate care concerns - provide educational content
        context_dict = {
            "illness": context.currently_ill,
            "reduced_intake": context.reduced_intake,
        }

        educational_matches = self.doctrine_service.match_for_education(
            symptom_strings, context_dict
        )

        # Gather educational content
        key_insights = []
        questions = []

        for match in educational_matches[:2]:  # Top 2 matches
            key_insights.append(match.get("key_insight", ""))
            questions.extend(match.get("questions_for_doctor", []))

        # Add general questions if none found
        if not questions:
            questions = [
                "What might be causing these symptoms?",
                "What should I watch for?",
                "When should I contact you about these symptoms?",
            ]

        return EducationalResult(
            assessment_id=assessment_id,
            timestamp=timestamp,
            assessment_type=AssessmentType.EDUCATIONAL,
            disclaimer=self.DISCLAIMER,
            seek_care_recommended=False,
            seek_care_reasons=[],
            care_guidance="""
            No immediate concerns were identified based on what you shared.
            However, this is not a diagnosis. You know your body best.

            If you're worried or symptoms change, please contact your
            healthcare provider. It's always okay to seek evaluation.
            """,
            educational_matches=educational_matches,
            key_insights=key_insights,
            questions_for_doctor=list(set(questions))[:6],  # Unique, max 6
            understanding_content=self._build_educational_content(educational_matches),
        )

    def _build_educational_content(self, matches: list[dict]) -> dict:
        """Build educational content from matches."""
        if not matches:
            return {
                "message": "We don't have specific educational content for this pattern.",
                "general_guidance": """
                    For LARS patients, it's helpful to:
                    - Track your symptoms and patterns
                    - Note what seems to help or worsen symptoms
                    - Discuss these observations with your healthcare provider
                    - Know when to seek care (fever, blood, severe pain, complete obstruction)
                """,
                "reminder": "Always contact your provider if you're concerned.",
            }

        primary = matches[0]
        return {
            "related_pattern": primary.get("title", ""),
            "key_insight": primary.get("key_insight", ""),
            "questions_to_discuss": primary.get("questions_for_doctor", []),
            "important_reminder": """
                This educational information is meant to help you understand
                possible patterns and have informed discussions with your
                healthcare provider. It is not a diagnosis or treatment plan.
            """,
            "next_step": "Consider discussing these insights with your healthcare provider.",
        }

    async def get_seek_care_guidance(self) -> dict:
        """Get general guidance on when to seek care.

        This is ALWAYS valid - when in doubt, seek care.
        """
        return {
            "title": "When to Contact Your Healthcare Provider",
            "disclaimer": self.DISCLAIMER,
            "always_seek_care_for": [
                "Fever (temperature above 38.5°C / 101.3°F)",
                "Blood in stool or vomit",
                "Severe abdominal pain",
                "Rigid or very tender abdomen",
                "Unable to pass any gas or stool for extended periods",
                "Unable to keep any fluids down",
                "Signs of dehydration (dizziness, very dark urine, confusion)",
                "Any symptom that feels like an emergency to you",
            ],
            "consider_contacting_for": [
                "Symptoms that are new or different from usual",
                "Symptoms that are worsening",
                "Symptoms that concern you",
                "Questions about managing your LARS",
            ],
            "important_note": """
                You know your body best. If something feels wrong,
                it's always appropriate to seek medical evaluation.
                These guidelines are meant to help, not restrict.

                Never hesitate to seek care if you're worried.
            """,
            "emergency_guidance": """
                If you believe you're having a medical emergency,
                call emergency services (911 in US, 999 in UK, 112 in EU)
                or go to the nearest emergency room immediately.
            """,
        }

    async def get_questions_for_doctor(self, topic: str = "general") -> dict:
        """Get suggested questions to discuss with healthcare provider."""
        questions = {
            "general": [
                "What should I expect with my LARS going forward?",
                "What symptoms should prompt me to contact you?",
                "Are there resources or support groups you recommend?",
                "How often should I follow up with you?",
            ],
            "illness": [
                "What should I do when I get sick and can't eat/drink normally?",
                "What type of fluids are best for me with my LARS?",
                "Should I have supplies at home for managing illness?",
                "How can I tell the difference between 'normal sick' and 'something wrong'?",
            ],
            "symptoms": [
                "Is this symptom typical for LARS or should I be concerned?",
                "What might be causing this pattern?",
                "What can I do to manage these symptoms?",
                "When should I contact you about these symptoms?",
            ],
            "management": [
                "What dietary changes might help my symptoms?",
                "Are there medications that might help?",
                "Would pelvic floor therapy be helpful for me?",
                "What lifestyle modifications do you recommend?",
            ],
        }

        return {
            "topic": topic,
            "questions": questions.get(topic, questions["general"]),
            "note": """
                These are suggested conversation starters. Your healthcare
                provider knows your specific situation and can provide
                personalized guidance.
            """,
            "disclaimer": "This is educational content, not medical advice.",
        }

    async def log_session(self, result: EducationalResult) -> None:
        """Log educational session for quality improvement."""
        filepath = self.data_dir / "sessions" / f"{result.assessment_id}.json"

        # Only log metadata, not symptoms (privacy)
        with open(filepath, 'w') as f:
            json.dump({
                "assessment_id": result.assessment_id,
                "timestamp": result.timestamp,
                "assessment_type": result.assessment_type.value,
                "seek_care_recommended": result.seek_care_recommended,
                "had_educational_matches": len(result.educational_matches) > 0,
            }, f, indent=2)

    def get_service_info(self) -> dict:
        """Get information about this service."""
        return {
            "service_name": "LARS Educational Support",
            "purpose": """
                This service provides educational information to help LARS
                patients understand their symptoms and know when to contact
                their healthcare provider.
            """,
            "what_this_service_does": [
                "Provides educational content about LARS patterns",
                "Helps identify when to contact healthcare providers",
                "Suggests questions to discuss with your care team",
                "Offers general guidance on symptom management",
            ],
            "what_this_service_does_not_do": [
                "Provide medical advice",
                "Diagnose conditions",
                "Recommend specific treatments",
                "Replace consultation with healthcare providers",
            ],
            "disclaimer": self.DISCLAIMER,
            "important": """
                Always consult your healthcare provider for medical decisions.
                This service is a supplement to, not replacement for,
                professional medical care.
            """,
        }
