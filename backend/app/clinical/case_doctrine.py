"""DeLARSify Case Doctrine System.

Educational patterns derived from patient experience to support
informed conversations with healthcare providers.

IMPORTANT DISCLAIMER:
    This system provides EDUCATION, not medical advice.
    Always consult your healthcare provider before making
    any decisions about your health.

Design Principle:
    DeLARSify does not replace doctors.
    It helps patients understand their bodies better
    to have more informed conversations with their care team.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum
import json
import uuid
from pathlib import Path


class CaseCategory(str, Enum):
    """Categories of educational case patterns."""
    AMPLIFICATION = "amplification"  # When symptoms feel worse than the cause
    PATTERN = "pattern"  # Recognized symptom patterns
    TRIGGER = "trigger"  # Known triggers for symptom flares
    EDUCATION = "education"  # Educational content
    RED_FLAG = "red_flag"  # When to definitely seek care


class GuidanceLevel(str, Enum):
    """Guidance levels - NOT treatment recommendations."""
    EDUCATIONAL = "educational"  # Information to understand what's happening
    DISCUSS_WITH_DOCTOR = "discuss_with_doctor"  # Topics to raise with provider
    SEEK_GUIDANCE = "seek_guidance"  # Recommend contacting healthcare provider
    SEEK_CARE_SOON = "seek_care_soon"  # Recommend same-day medical contact
    SEEK_CARE_NOW = "seek_care_now"  # Recommend immediate medical attention


class SymptomDomain(str, Enum):
    """Symptom domains for LARS patients."""
    GI = "gastrointestinal"
    SYSTEMIC = "systemic"
    NEUROLOGICAL = "neurological"
    PSYCHOLOGICAL = "psychological"
    UROLOGICAL = "urological"


@dataclass
class ClinicalPattern:
    """An educational pattern within a case doctrine."""
    symptom: str
    domain: SymptomDomain
    description: str
    physiology: str  # Why this happens - educational
    commonly_confused_with: list[str]
    understanding: str  # What patients should understand


@dataclass
class EducationalInsight:
    """An educational insight to discuss with healthcare provider."""
    order: int
    insight: str
    why_it_matters: str
    questions_for_doctor: list[str] = field(default_factory=list)
    what_to_monitor: str = ""


@dataclass
class SeekCareIndicator:
    """Indicators for when to contact healthcare provider."""
    condition: str
    timeframe: str
    guidance: GuidanceLevel
    why_important: str


@dataclass
class CaseDoctrine:
    """A case doctrine - educational knowledge from patient experience.

    DISCLAIMER: This is educational content only, not medical advice.
    Always consult your healthcare provider for medical decisions.
    """
    case_id: str
    title: str
    category: CaseCategory

    # Context
    summary: str
    educational_purpose: str

    # Disclaimer (always included)
    disclaimer: str = """
        This information is for educational purposes only and does not
        constitute medical advice. Every person's situation is different.
        Always consult your healthcare provider before making any decisions
        about your health or changing your care plan.
    """

    # Patient context - for pattern recognition
    typical_context: dict = field(default_factory=dict)
    trigger_context: dict = field(default_factory=dict)

    # Educational patterns
    symptom_patterns: list[ClinicalPattern] = field(default_factory=list)
    why_this_can_feel_alarming: list[str] = field(default_factory=list)
    understanding_the_physiology: list[str] = field(default_factory=list)

    # Root cause education
    physiological_explanation: list[dict] = field(default_factory=list)
    key_insight: str = ""  # The educational takeaway

    # Educational content (NOT treatment recommendations)
    educational_insights: list[EducationalInsight] = field(default_factory=list)
    questions_for_your_doctor: list[str] = field(default_factory=list)

    # When to seek care (always conservative)
    seek_care_indicators: list[SeekCareIndicator] = field(default_factory=list)

    # For patient education
    patient_education: dict = field(default_factory=dict)

    # Metadata
    tags: list[str] = field(default_factory=list)
    created_at: str = ""
    source: str = "patient_experience"
    clinically_reviewed: bool = False  # Requires clinical review before use


# ============================================================
# CASE 001: Understanding Hydration and LARS Symptom Intensity
# ============================================================

CASE_001_HYDRATION_EDUCATION = CaseDoctrine(
    case_id="CASE_001",
    title="Understanding How Hydration Quality Affects LARS Symptoms",
    category=CaseCategory.EDUCATION,

    summary="""
    This educational case helps patients understand how dehydration
    during illness can amplify LARS symptoms, making them feel more
    severe than the underlying cause. Understanding this pattern can
    help patients have better conversations with their healthcare providers.
    """,

    educational_purpose="""
    Many LARS patients experience intense symptom flares during illness
    that can feel alarming. Understanding the role of electrolyte balance
    (not just fluid intake) can help patients:
    1. Recognize this pattern when it occurs
    2. Have informed discussions with their healthcare provider
    3. Know when to seek medical attention

    This is NOT guidance on self-treatment. Always consult your doctor.
    """,

    typical_context={
        "patient_background": "History of Low Anterior Resection (LAR)",
        "baseline_characteristics": [
            "Sensitive gut response",
            "Reduced rectal reservoir capacity",
            "Heightened awareness of bowel sensations"
        ],
        "note": "Every patient is different. Discuss your specific situation with your doctor."
    },

    trigger_context={
        "common_scenario": "Acute illness with reduced oral intake",
        "contributing_factors": [
            "Reduced eating and drinking during illness",
            "Drinking only plain water without electrolytes",
            "Fever or sweating increasing fluid losses"
        ],
        "important": "If you're ill and unable to maintain intake, contact your healthcare provider."
    },

    symptom_patterns=[
        ClinicalPattern(
            symptom="Widespread body discomfort",
            domain=SymptomDomain.SYSTEMIC,
            description="Diffuse aching that can affect multiple areas",
            physiology="Electrolyte changes can affect nerve sensitivity",
            commonly_confused_with=["Infection symptoms", "Worsening condition"],
            understanding="This pattern is recognized in dehydration; discuss with your doctor"
        ),
        ClinicalPattern(
            symptom="Increased nausea",
            domain=SymptomDomain.GI,
            description="Difficulty tolerating food or fluids",
            physiology="Gut motility can slow when dehydrated",
            commonly_confused_with=["Bowel obstruction", "Medication side effects"],
            understanding="Your doctor can help determine the cause"
        ),
        ClinicalPattern(
            symptom="Increased gas and bloating",
            domain=SymptomDomain.GI,
            description="Trapped gas causing discomfort",
            physiology="Slowed gut movement can cause gas accumulation",
            commonly_confused_with=["Partial blockage", "Worsening LARS"],
            understanding="Gas that eventually passes is different from complete obstruction"
        ),
        ClinicalPattern(
            symptom="Fatigue and weakness",
            domain=SymptomDomain.SYSTEMIC,
            description="Feeling unusually weak or tired",
            physiology="Multiple factors during illness contribute to fatigue",
            commonly_confused_with=["Severe infection", "Serious complication"],
            understanding="Fatigue during illness is common; persistent or severe fatigue needs evaluation"
        ),
        ClinicalPattern(
            symptom="Anxiety about symptoms",
            domain=SymptomDomain.PSYCHOLOGICAL,
            description="Worry or fear about what symptoms mean",
            physiology="LARS patients often have heightened body awareness",
            commonly_confused_with=["'Just anxiety'", "Overreaction"],
            understanding="Your concerns are valid. Discuss them with your healthcare provider."
        )
    ],

    why_this_can_feel_alarming=[
        "The combination of symptoms can feel overwhelming",
        "Past experiences may create worry about complications",
        "It can be hard to know what's 'normal' during illness",
        "LARS makes GI symptoms feel more significant"
    ],

    understanding_the_physiology=[
        "Electrolyte balance affects how nerves function",
        "Dehydration can slow gut motility temporarily",
        "LARS patients may feel these effects more intensely",
        "Understanding this can reduce fear, but doesn't replace medical evaluation"
    ],

    physiological_explanation=[
        {
            "concept": "Electrolyte balance",
            "educational_content": """
            When we're ill and not eating/drinking normally, we lose not just
            water but also important salts (electrolytes). Plain water alone
            doesn't replace these. This is why oral rehydration solutions
            exist - they contain the right balance of water, salt, and sugar.

            Ask your doctor: "What's the best way for me to stay hydrated
            when I'm ill, given my LARS?"
            """
        },
        {
            "concept": "LARS and symptom perception",
            "educational_content": """
            After LAR surgery, many patients have heightened awareness of
            gut sensations. This isn't imaginary - it's a real physiological
            change. It means that symptoms which might be mild for others
            can feel more intense for LARS patients.

            Ask your doctor: "How does my LARS affect how I experience
            symptoms during illness?"
            """
        },
        {
            "concept": "When the gut 'restarts'",
            "educational_content": """
            When dehydrated, the gut can slow down. As hydration improves,
            normal movement typically resumes. Patients often notice
            increased gas passage, then a bowel movement. This sequence
            suggests the slowdown was functional, not a blockage.

            Ask your doctor: "What signs should I look for that suggest
            my gut function is returning to normal?"
            """
        }
    ],

    key_insight="""
    The quality of hydration (electrolytes, not just water) may matter
    as much as quantity. This is an important topic to discuss with
    your healthcare provider, especially for managing illness with LARS.
    """,

    educational_insights=[
        EducationalInsight(
            order=1,
            insight="Electrolyte-containing fluids may help more than plain water",
            why_it_matters="Your body needs both water AND salts to function properly",
            questions_for_doctor=[
                "What type of fluids do you recommend when I'm ill?",
                "Should I keep oral rehydration solution at home?",
                "Are there any fluids I should avoid with my LARS?"
            ],
            what_to_monitor="How you feel after different types of fluids"
        ),
        EducationalInsight(
            order=2,
            insight="Small, frequent sips may be better tolerated than large amounts",
            why_it_matters="Nausea can make it hard to drink; pacing may help",
            questions_for_doctor=[
                "How much fluid should I aim for when I'm struggling to drink?",
                "At what point should I call you if I can't keep fluids down?"
            ],
            what_to_monitor="Whether small sips are staying down"
        ),
        EducationalInsight(
            order=3,
            insight="Symptoms may improve as hydration improves",
            why_it_matters="This can help you understand what you're experiencing",
            questions_for_doctor=[
                "How long should I try hydration before calling you?",
                "What symptoms should prompt me to seek care regardless?"
            ],
            what_to_monitor="Any change in symptoms over time"
        ),
        EducationalInsight(
            order=4,
            insight="Complete lack of gas or stool is different from reduced output",
            why_it_matters="True obstruction is a medical emergency; reduced output during illness is common",
            questions_for_doctor=[
                "What's the difference between reduced output and obstruction?",
                "How long without output should I wait before calling?"
            ],
            what_to_monitor="Whether any gas or stool is passing at all"
        )
    ],

    questions_for_your_doctor=[
        "What should I do when I get sick and can't eat/drink normally?",
        "What type of fluids are best for me with my LARS?",
        "What symptoms during illness should prompt me to call you?",
        "Should I have any supplies at home for managing illness with LARS?",
        "How can I tell the difference between 'normal sick' and 'something wrong'?",
        "Is there a LARS-specific sick day plan we should create together?"
    ],

    seek_care_indicators=[
        SeekCareIndicator(
            condition="Fever above 38.5°C (101.3°F)",
            timeframe="Contact provider promptly",
            guidance=GuidanceLevel.SEEK_GUIDANCE,
            why_important="Fever may indicate infection requiring evaluation"
        ),
        SeekCareIndicator(
            condition="No gas or stool passing for over 24 hours",
            timeframe="Contact provider same day",
            guidance=GuidanceLevel.SEEK_CARE_SOON,
            why_important="Complete obstruction needs prompt evaluation"
        ),
        SeekCareIndicator(
            condition="Blood in stool or vomit",
            timeframe="Seek care immediately",
            guidance=GuidanceLevel.SEEK_CARE_NOW,
            why_important="Bleeding requires immediate medical evaluation"
        ),
        SeekCareIndicator(
            condition="Severe abdominal pain, especially if abdomen is rigid",
            timeframe="Seek care immediately",
            guidance=GuidanceLevel.SEEK_CARE_NOW,
            why_important="May indicate serious condition requiring emergency care"
        ),
        SeekCareIndicator(
            condition="Unable to keep any fluids down for 6+ hours",
            timeframe="Contact provider same day",
            guidance=GuidanceLevel.SEEK_CARE_SOON,
            why_important="May need IV hydration; dehydration can become serious"
        ),
        SeekCareIndicator(
            condition="Feeling that something is seriously wrong",
            timeframe="Trust your instincts",
            guidance=GuidanceLevel.SEEK_GUIDANCE,
            why_important="You know your body. It's always okay to seek evaluation."
        )
    ],

    patient_education={
        "purpose": "Help patients understand their bodies and have better conversations with their care team",
        "key_messages": [
            {
                "topic": "Why this information matters",
                "message": """
                Understanding how your body responds to illness and dehydration
                can help you recognize patterns. This doesn't replace medical
                care - it helps you communicate better with your healthcare team
                and know when to reach out.
                """
            },
            {
                "topic": "The importance of electrolytes",
                "message": """
                When you're ill, your body loses more than water. Electrolytes
                (like sodium and potassium) are essential for nerve and muscle
                function. Plain water doesn't replace these.

                Ask your doctor what they recommend for hydration during illness.
                Oral rehydration solutions are available at pharmacies.
                """
            },
            {
                "topic": "LARS makes things feel more intense",
                "message": """
                After your surgery, your body processes gut sensations differently.
                This means symptoms during illness may feel more intense than they
                would for someone without LARS.

                This is real, not imagined. But it also means that as the
                underlying issue (like dehydration) improves, relief can be
                significant. Discuss this with your care team.
                """
            },
            {
                "topic": "When to seek care",
                "message": """
                Always contact your healthcare provider if you're concerned.
                Specific reasons to seek prompt care include:
                - Fever
                - Blood in stool or vomit
                - Complete inability to pass gas or stool
                - Severe pain
                - Unable to keep fluids down
                - Feeling that something is seriously wrong

                It's never wrong to ask for help.
                """
            }
        ],
        "empowerment_message": """
        Understanding your body helps you partner with your healthcare team.
        This information is designed to help you ask better questions and
        recognize patterns - not to replace medical care.

        You are the expert on how your body feels. Your healthcare provider
        is the expert on what to do about it. Together, you make the best team.
        """
    },

    tags=[
        "Case_001",
        "Hydration_Education",
        "Patient_Education",
        "Doctor_Discussion",
        "LARS_Patterns",
        "When_To_Seek_Care"
    ],

    created_at=datetime.now().isoformat(),
    source="patient_experience",
    clinically_reviewed=False  # Flag for clinical review before deployment
)


class CaseDoctrineService:
    """Service for managing and applying educational case doctrines."""

    # Service disclaimer
    DISCLAIMER = """
    IMPORTANT: This service provides educational information only.
    It does not provide medical advice, diagnosis, or treatment.
    Always consult your healthcare provider for medical decisions.
    """

    def __init__(self, data_dir: str = "./data/case_doctrines"):
        """Initialize case doctrine service."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # Load educational doctrines
        self.doctrines: dict[str, CaseDoctrine] = {
            "CASE_001": CASE_001_HYDRATION_EDUCATION,
        }

    def get_doctrine(self, case_id: str) -> Optional[CaseDoctrine]:
        """Get a specific case doctrine."""
        return self.doctrines.get(case_id)

    def get_all_doctrines(self) -> list[dict]:
        """Get summary of all case doctrines."""
        return [
            {
                "case_id": d.case_id,
                "title": d.title,
                "category": d.category.value,
                "summary": d.summary.strip(),
                "educational_purpose": d.educational_purpose.strip(),
                "clinically_reviewed": d.clinically_reviewed,
                "disclaimer": d.disclaimer.strip(),
            }
            for d in self.doctrines.values()
        ]

    def match_for_education(self, symptoms: list[str], context: dict) -> list[dict]:
        """Find relevant educational content for symptoms.

        This is for EDUCATION only, not diagnosis or treatment.

        Args:
            symptoms: List of reported symptoms
            context: Patient context (illness, intake, etc.)

        Returns:
            Relevant educational doctrines
        """
        matches = []

        for doctrine in self.doctrines.values():
            relevance = 0
            matched_topics = []

            # Check symptom patterns for educational relevance
            for pattern in doctrine.symptom_patterns:
                symptom_lower = pattern.symptom.lower()
                for reported in symptoms:
                    if any(word in symptom_lower for word in reported.lower().split()):
                        relevance += 1
                        matched_topics.append(pattern.symptom)

            # Check context for educational relevance
            trigger = doctrine.trigger_context
            if context.get("illness") and "illness" in str(trigger).lower():
                relevance += 1
            if context.get("reduced_intake"):
                relevance += 1

            if relevance > 0:
                matches.append({
                    "case_id": doctrine.case_id,
                    "title": doctrine.title,
                    "educational_relevance": relevance,
                    "related_topics": matched_topics,
                    "key_insight": doctrine.key_insight.strip(),
                    "disclaimer": doctrine.disclaimer.strip(),
                    "questions_for_doctor": doctrine.questions_for_your_doctor,
                })

        return sorted(matches, key=lambda x: x["educational_relevance"], reverse=True)

    def get_seek_care_indicators(self) -> list[dict]:
        """Get all seek-care indicators across doctrines.

        These are NOT exhaustive. Always contact your provider if concerned.
        """
        indicators = []
        for doctrine in self.doctrines.values():
            for indicator in doctrine.seek_care_indicators:
                indicators.append({
                    "condition": indicator.condition,
                    "timeframe": indicator.timeframe,
                    "guidance": indicator.guidance.value,
                    "why_important": indicator.why_important,
                    "source_case": doctrine.case_id,
                })
        return indicators

    def check_for_seek_care_conditions(self, symptoms: list[str]) -> dict:
        """Check if any seek-care conditions are mentioned.

        IMPORTANT: This is a supplement to, not replacement for, medical judgment.
        When in doubt, always contact your healthcare provider.
        """
        seek_care_keywords = {
            "fever": ["fever", "temperature", "hot", "38", "101"],
            "blood": ["blood", "bleeding", "bloody", "red"],
            "obstruction_signs": ["can't pass gas", "no stool", "nothing passing", "blocked"],
            "severe_pain": ["severe pain", "worst pain", "unbearable", "10/10"],
            "unable_to_drink": ["can't drink", "can't keep down", "vomiting everything"],
        }

        concerns = []
        for concern, keywords in seek_care_keywords.items():
            for symptom in symptoms:
                if any(kw in symptom.lower() for kw in keywords):
                    concerns.append(concern)
                    break

        if concerns:
            return {
                "seek_care_recommended": True,
                "concerns_identified": concerns,
                "guidance": "Please contact your healthcare provider about these symptoms.",
                "message": "The symptoms you described may need medical evaluation. "
                          "Please contact your healthcare provider or seek care as appropriate.",
                "disclaimer": "This is not a diagnosis. Only a healthcare provider can "
                             "properly evaluate your symptoms."
            }

        return {
            "seek_care_recommended": False,
            "concerns_identified": [],
            "guidance": "No immediate concerns identified, but always contact your "
                       "provider if you're worried.",
            "message": "Based on what you've shared, no immediate red flags were identified. "
                      "However, you know your body best. If something feels wrong, "
                      "please contact your healthcare provider.",
            "disclaimer": "This is not a diagnosis. The absence of identified concerns "
                         "does not mean everything is fine. When in doubt, seek care."
        }

    def get_educational_content(self, case_id: str) -> Optional[dict]:
        """Get patient education content for a case."""
        doctrine = self.doctrines.get(case_id)
        if doctrine:
            return {
                "education": doctrine.patient_education,
                "questions_for_doctor": doctrine.questions_for_your_doctor,
                "key_insight": doctrine.key_insight.strip(),
                "disclaimer": doctrine.disclaimer.strip(),
            }
        return None

    def get_questions_for_doctor(self, case_id: str) -> list[str]:
        """Get suggested questions to discuss with healthcare provider."""
        doctrine = self.doctrines.get(case_id)
        if doctrine:
            return doctrine.questions_for_your_doctor
        return []

    def to_json(self, case_id: str) -> str:
        """Export a case doctrine as JSON."""
        doctrine = self.doctrines.get(case_id)
        if not doctrine:
            return json.dumps({"error": "Case not found"})

        return json.dumps({
            "case_id": doctrine.case_id,
            "title": doctrine.title,
            "category": doctrine.category.value,
            "summary": doctrine.summary.strip(),
            "educational_purpose": doctrine.educational_purpose.strip(),
            "key_insight": doctrine.key_insight.strip(),
            "questions_for_doctor": doctrine.questions_for_your_doctor,
            "seek_care_indicators": [
                {"condition": s.condition, "guidance": s.guidance.value}
                for s in doctrine.seek_care_indicators
            ],
            "clinically_reviewed": doctrine.clinically_reviewed,
            "disclaimer": doctrine.disclaimer.strip(),
        }, indent=2)
