"""DeLARSify Case Doctrine System.

Clinical patterns derived from lived experience, not retrospective theory.
These cases form the core intelligence for LARS Manager triage
and AMA explainability.

Design Principle:
    DeLARSify does not replace doctors.
    It replaces fear with physiology.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum
import json
import uuid
from pathlib import Path


class CaseCategory(str, Enum):
    """Categories of case doctrines."""
    AMPLIFICATION = "amplification"  # Symptom amplifiers (not new pathology)
    PATTERN = "pattern"  # Recognized symptom patterns
    TRIGGER = "trigger"  # Known triggers for LARS flares
    RESOLUTION = "resolution"  # Proven resolution pathways
    RED_FLAG = "red_flag"  # True emergencies vs false alarms


class EscalationLevel(str, Enum):
    """Escalation recommendation levels."""
    SELF_MANAGE = "self_manage"  # Safe to manage at home
    MONITOR = "monitor"  # Watch with timed reassessment
    CONSULT = "consult"  # Non-urgent medical consultation
    URGENT = "urgent"  # Same-day medical attention
    EMERGENCY = "emergency"  # Immediate ER


class SymptomDomain(str, Enum):
    """Symptom domains for LARS patients."""
    GI = "gastrointestinal"
    SYSTEMIC = "systemic"
    NEUROLOGICAL = "neurological"
    PSYCHOLOGICAL = "psychological"
    UROLOGICAL = "urological"


@dataclass
class ClinicalPattern:
    """A clinical pattern within a case doctrine."""
    symptom: str
    domain: SymptomDomain
    description: str
    physiology: str  # Why this happens
    typically_mistaken_for: list[str]
    actual_cause: str


@dataclass
class InterventionStep:
    """A step in an intervention protocol."""
    order: int
    action: str
    rationale: str
    timing: str
    avoid: list[str] = field(default_factory=list)
    expected_response: str = ""


@dataclass
class EscalationThreshold:
    """When to escalate despite intervention."""
    condition: str
    timeframe: str
    action: EscalationLevel
    rationale: str


@dataclass
class CaseDoctrine:
    """A case doctrine - clinical knowledge from lived experience."""
    case_id: str
    title: str
    category: CaseCategory

    # Context
    summary: str
    why_exists: str

    # Patient context
    patient_context: dict  # History, baseline, etc.
    trigger_event: dict  # What triggered this episode

    # Clinical patterns
    symptom_cluster: list[ClinicalPattern]
    why_looks_dangerous: list[str]
    why_not_dangerous: list[str]

    # Root cause
    root_cause_analysis: list[dict]
    missing_variable: str  # The key insight

    # Intervention
    intervention_steps: list[InterventionStep]
    expected_outcome: dict

    # Escalation rules
    escalation_thresholds: list[EscalationThreshold]

    # Product integration
    lars_manager_rule: dict  # Rule module for LARS Manager
    ama_explainability: dict  # Education layer for AMA

    # Metadata
    tags: list[str]
    created_at: str
    source: str = "lived_experience"
    validated: bool = True


# ============================================================
# CASE 001: Hydration Failure as LARS Symptom Amplifier
# ============================================================

CASE_001_HYDRATION_AMPLIFIER = CaseDoctrine(
    case_id="CASE_001",
    title="Hydration Failure as a LARS Symptom Amplifier",
    category=CaseCategory.AMPLIFICATION,

    summary="""
    Dehydration + systemic inflammation can mimic severe LARS complications.
    Targeted education + self-triage can safely reverse symptoms at home.
    This case documents how to reduce unnecessary escalation without increasing risk.
    """,

    why_exists="""
    LARS patients are frequently escalated to emergency or specialist care
    for symptom clusters that are not primary pathology, but amplified physiology.
    This is core to DeLARSify's philosophy: Reduce unnecessary escalation
    without increasing risk.
    """,

    patient_context={
        "history": "Low Anterior Resection (LAR)",
        "baseline": [
            "Sensitive gut",
            "Reduced rectal reservoir",
            "Heightened visceral awareness"
        ],
        "exclusions": [
            "No active infection diagnosed at onset",
            "No recent NSAID use",
            "No known liver disease"
        ]
    },

    trigger_event={
        "primary": "Acute viral illness (flu-like)",
        "contributing_factors": [
            "Markedly reduced oral intake for ~48 hours",
            "Only plain water sips, no electrolytes",
            "Minimal food intake"
        ]
    },

    symptom_cluster=[
        ClinicalPattern(
            symptom="Severe diffuse body pain ('bone ache')",
            domain=SymptomDomain.SYSTEMIC,
            description="Intense pain throughout body including jaw, temples, joints, spine",
            physiology="Electrolyte depletion causes nervous system hypersensitization",
            typically_mistaken_for=["Infection", "Surgical complication", "Obstruction"],
            actual_cause="Functional dehydration with electrolyte imbalance"
        ),
        ClinicalPattern(
            symptom="Severe nausea after minimal food",
            domain=SymptomDomain.GI,
            description="Unable to tolerate even small amounts of food",
            physiology="Gut motility suppression from dehydration",
            typically_mistaken_for=["Obstruction", "Ileus", "Medication intolerance"],
            actual_cause="Slowed motility from electrolyte depletion"
        ),
        ClinicalPattern(
            symptom="Gas accumulation with continuous flatulence",
            domain=SymptomDomain.GI,
            description="Trapped gas causing discomfort and distension",
            physiology="Reduced peristalsis = gas trapping; LARS amplifies awareness",
            typically_mistaken_for=["Partial obstruction", "Ileus"],
            actual_cause="Functional slowdown, not mechanical blockage"
        ),
        ClinicalPattern(
            symptom="Extreme weakness",
            domain=SymptomDomain.SYSTEMIC,
            description="Profound fatigue and inability to function",
            physiology="Electrolyte imbalance + viral illness + poor intake",
            typically_mistaken_for=["Severe infection", "Sepsis"],
            actual_cause="Compound effect of dehydration and inflammation"
        ),
        ClinicalPattern(
            symptom="High distress and perceived loss of control",
            domain=SymptomDomain.PSYCHOLOGICAL,
            description="Anxiety and fear due to symptom intensity",
            physiology="LARS patients have heightened visceral awareness post-surgery",
            typically_mistaken_for=["Panic attack", "Anxiety disorder"],
            actual_cause="Appropriate response to amplified signals; needs education not dismissal"
        )
    ],

    why_looks_dangerous=[
        "Severe pain + nausea typically triggers 'see a doctor / ER' advice",
        "Gas + minimal output suggests obstruction in clinical protocols",
        "Diffuse pain pattern raises concern for systemic infection",
        "LARS history makes every GI symptom feel potentially surgical"
    ],

    why_not_dangerous=[
        "No fever indicating active infection",
        "No absolute constipation (some output present)",
        "No abdominal rigidity or rebound tenderness",
        "Symptoms respond to simple intervention",
        "Pattern matches dehydration physiology exactly"
    ],

    root_cause_analysis=[
        {
            "factor": "Functional dehydration",
            "explanation": """
            Plain water without sodium = poor intravascular retention.
            Viral illness increased insensible losses (fever, respiration).
            Reduced intake compounded electrolyte depletion.
            Result: Nervous system hypersensitization, gut motility suppression,
            pain amplification across cranial and spinal nerves.
            """
        },
        {
            "factor": "LARS amplification",
            "explanation": """
            Post-LAR physiology includes:
            - Reduced rectal buffering capacity
            - Heightened awareness of gas and stool movement
            - Faster transition from gas → urgency → distress
            This made normal dehydration effects feel pathological.
            """
        },
        {
            "factor": "Gut restart sequence",
            "explanation": """
            Observed sequence:
            1. Dehydration → slowed motility → gas trapping
            2. Electrolyte repletion → coordinated peristalsis resumes
            3. Gas resolves → small bowel movement occurs
            This sequence RULES OUT obstruction and confirms functional slowdown.
            """
        }
    ],

    missing_variable="Hydration QUALITY, not hydration quantity",

    intervention_steps=[
        InterventionStep(
            order=1,
            action="Pain + inflammation control with Acetaminophen (Tylenol)",
            rationale="Reduces prostaglandin-mediated pain amplification",
            timing="Standard therapeutic dose",
            avoid=["NSAIDs (can worsen gut issues)", "Opioids (slow motility further)"],
            expected_response="Pain reduction within 30-60 minutes"
        ),
        InterventionStep(
            order=2,
            action="Oral rehydration solution (ORS)",
            rationale="Correct electrolyte balance, not just fluid volume",
            timing="Small, frequent sips over 2-4 hours",
            avoid=[
                "Plain water only (poor retention)",
                "Large volumes at once (nausea)",
                "Sugary drinks without salt",
                "Forced food intake"
            ],
            expected_response="Reduced systemic symptoms, improved clarity"
        ),
        InterventionStep(
            order=3,
            action="Wait for gut restart signs",
            rationale="Peristalsis will resume as hydration improves",
            timing="2-6 hours after intervention",
            avoid=["Laxatives", "Enemas", "Forcing bowel movement"],
            expected_response="Gas passage followed by small bowel movement"
        ),
        InterventionStep(
            order=4,
            action="Gradual food reintroduction",
            rationale="Start with easily digestible foods",
            timing="After nausea resolves and some output occurs",
            avoid=["Heavy meals", "High-fiber foods initially", "Dairy if sensitive"],
            expected_response="Tolerated intake without nausea return"
        )
    ],

    expected_outcome={
        "timeline": "Within hours (2-6 hours)",
        "signs_of_success": [
            "Pain significantly reduced",
            "Nausea resolved",
            "Gas stopped → bowel movement occurred",
            "System stabilized without escalation",
            "No red flags emerged"
        ]
    },

    escalation_thresholds=[
        EscalationThreshold(
            condition="No improvement after 6 hours of proper hydration",
            timeframe="6 hours",
            action=EscalationLevel.CONSULT,
            rationale="If hydration doesn't help, other causes need evaluation"
        ),
        EscalationThreshold(
            condition="Fever develops (>38.5°C / 101.3°F)",
            timeframe="Immediate",
            action=EscalationLevel.URGENT,
            rationale="Indicates possible infection requiring assessment"
        ),
        EscalationThreshold(
            condition="Absolute constipation (no gas or stool >24h)",
            timeframe="24 hours",
            action=EscalationLevel.URGENT,
            rationale="May indicate true obstruction"
        ),
        EscalationThreshold(
            condition="Severe abdominal distension with rigidity",
            timeframe="Immediate",
            action=EscalationLevel.EMERGENCY,
            rationale="Signs of peritonitis or perforation"
        ),
        EscalationThreshold(
            condition="Blood in stool or vomit",
            timeframe="Immediate",
            action=EscalationLevel.EMERGENCY,
            rationale="GI bleeding requires immediate evaluation"
        ),
        EscalationThreshold(
            condition="Unable to keep any fluids down >6 hours",
            timeframe="6 hours",
            action=EscalationLevel.URGENT,
            rationale="IV hydration may be needed"
        )
    ],

    lars_manager_rule={
        "rule_name": "Systemic Flare Amplifier Check",
        "description": "Identifies when symptoms are amplification, not new pathology",
        "triggers": [
            "Low intake >= 24-48 hours",
            "Viral or inflammatory symptoms present",
            "Gas + nausea + diffuse pain pattern",
            "No red-flag features present"
        ],
        "actions": [
            {
                "step": 1,
                "action": "screen_red_flags",
                "check": ["fever", "blood", "rigidity", "absolute_constipation"],
                "if_positive": "escalate_immediately"
            },
            {
                "step": 2,
                "action": "assess_hydration_quality",
                "questions": [
                    "What have you been drinking?",
                    "Plain water only or with electrolytes?",
                    "How much intake in last 24 hours?"
                ]
            },
            {
                "step": 3,
                "action": "recommend_intervention",
                "protocol": "ors_first_approach",
                "educate": True
            },
            {
                "step": 4,
                "action": "schedule_reassessment",
                "timing": "4-6 hours",
                "escalation_criteria": "defined_thresholds"
            }
        ],
        "outcome_tracking": {
            "success": "Symptoms resolved without escalation",
            "partial": "Symptoms improved, monitoring continues",
            "escalation": "Thresholds crossed, medical attention sought"
        }
    },

    ama_explainability={
        "purpose": "Build confidence, reduce panic, teach pattern recognition",
        "tone": "This looks intense, but here's why it may not be dangerous — and what to try first.",
        "key_messages": [
            {
                "topic": "Why you feel so bad",
                "message": """
                When you're fighting a virus and not eating much, your body loses
                more than just water — it loses essential salts (electrolytes).

                Plain water doesn't replace these. Without proper electrolytes,
                your nerves become hypersensitive (hence the body aches) and
                your gut slows down (hence the gas and nausea).

                This is especially noticeable for LARS patients because your
                gut is already more sensitive after surgery.
                """
            },
            {
                "topic": "Why this probably isn't an emergency",
                "message": """
                The pattern you're experiencing — diffuse pain, nausea, gas,
                weakness during illness — matches dehydration physiology exactly.

                True emergencies have different signs: fever, blood, inability
                to pass ANY gas, severe localized pain, rigid abdomen.

                If you don't have these, there's a good chance proper hydration
                will help within hours.
                """
            },
            {
                "topic": "What to do right now",
                "message": """
                1. Make an oral rehydration drink: water + pinch of salt +
                   small amount of sugar (or use commercial ORS)
                2. Take small sips every few minutes — don't gulp
                3. Acetaminophen can help with pain (avoid ibuprofen for now)
                4. Wait for your gut to 'restart' — gas will pass, then stool

                This typically takes 2-6 hours. If no improvement by then,
                or if you develop warning signs, then seek medical attention.
                """
            },
            {
                "topic": "Why LARS makes this feel worse",
                "message": """
                After your surgery, your gut's signaling changed. You feel
                things more intensely than before. Gas that others might
                barely notice can feel alarming to you.

                This isn't weakness or anxiety — it's real physiology.
                But it also means that when your body recovers, the relief
                will be dramatic.

                Learning to recognize amplification patterns helps you
                respond with the right intervention instead of panic.
                """
            }
        ],
        "confidence_builders": [
            "This pattern has been seen before and resolves with proper hydration",
            "You can safely try this at home while monitoring for red flags",
            "Your body is doing exactly what it should — it just needs the right support",
            "Knowing this pattern makes future episodes less frightening"
        ],
        "when_to_seek_help": """
        Seek medical attention if:
        - No improvement after 6 hours of proper hydration
        - You develop a fever
        - You see blood in your stool or vomit
        - You can't pass any gas at all for 24+ hours
        - Your abdomen becomes rigid and extremely tender
        - You can't keep any fluids down for 6+ hours

        These are true warning signs that need professional evaluation.
        """
    },

    tags=[
        "Case_001",
        "Hydration_Amplification",
        "Prevented_Escalation",
        "Lived_Experience_Core",
        "Symptom_Amplifier",
        "Self_Triage",
        "Education_First"
    ],

    created_at=datetime.now().isoformat(),
    source="lived_experience",
    validated=True
)


class CaseDoctrineService:
    """Service for managing and applying case doctrines."""

    def __init__(self, data_dir: str = "./data/case_doctrines"):
        """Initialize case doctrine service."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # Load core doctrines
        self.doctrines: dict[str, CaseDoctrine] = {
            "CASE_001": CASE_001_HYDRATION_AMPLIFIER,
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
                "tags": d.tags,
            }
            for d in self.doctrines.values()
        ]

    def match_symptoms(self, symptoms: list[str], context: dict) -> list[dict]:
        """Match reported symptoms to case doctrines.

        Args:
            symptoms: List of reported symptoms
            context: Patient context (recent_intake, illness, etc.)

        Returns:
            Matching doctrines with relevance scores
        """
        matches = []

        for doctrine in self.doctrines.values():
            score = 0
            matched_patterns = []

            # Check symptom patterns
            for pattern in doctrine.symptom_cluster:
                symptom_lower = pattern.symptom.lower()
                for reported in symptoms:
                    if any(word in symptom_lower for word in reported.lower().split()):
                        score += 1
                        matched_patterns.append(pattern.symptom)

            # Check context triggers
            trigger = doctrine.trigger_event
            if context.get("reduced_intake") and "reduced" in str(trigger).lower():
                score += 2
            if context.get("viral_illness") and "viral" in str(trigger).lower():
                score += 2
            if context.get("plain_water_only"):
                score += 3  # Key insight

            if score > 0:
                matches.append({
                    "case_id": doctrine.case_id,
                    "title": doctrine.title,
                    "relevance_score": score,
                    "matched_patterns": matched_patterns,
                    "missing_variable": doctrine.missing_variable,
                    "category": doctrine.category.value,
                })

        return sorted(matches, key=lambda x: x["relevance_score"], reverse=True)

    def get_lars_manager_rules(self) -> list[dict]:
        """Get all LARS Manager rules from doctrines."""
        return [
            {
                "case_id": d.case_id,
                "rule": d.lars_manager_rule,
            }
            for d in self.doctrines.values()
            if d.lars_manager_rule
        ]

    def get_ama_content(self, case_id: str) -> Optional[dict]:
        """Get AMA explainability content for a case."""
        doctrine = self.doctrines.get(case_id)
        if doctrine:
            return doctrine.ama_explainability
        return None

    def get_escalation_thresholds(self, case_id: str) -> list[dict]:
        """Get escalation thresholds for a case."""
        doctrine = self.doctrines.get(case_id)
        if doctrine:
            return [
                {
                    "condition": t.condition,
                    "timeframe": t.timeframe,
                    "action": t.action.value,
                    "rationale": t.rationale,
                }
                for t in doctrine.escalation_thresholds
            ]
        return []

    def get_intervention_protocol(self, case_id: str) -> list[dict]:
        """Get intervention steps for a case."""
        doctrine = self.doctrines.get(case_id)
        if doctrine:
            return [
                {
                    "step": s.order,
                    "action": s.action,
                    "rationale": s.rationale,
                    "timing": s.timing,
                    "avoid": s.avoid,
                    "expected_response": s.expected_response,
                }
                for s in doctrine.intervention_steps
            ]
        return []

    def check_red_flags(self, symptoms: list[str]) -> dict:
        """Check if any red flags are present.

        Red flags always override self-management recommendations.
        """
        red_flags = {
            "fever": ["fever", "temperature", "38", "101", "hot"],
            "blood": ["blood", "bleeding", "bloody", "red stool", "hematemesis"],
            "rigidity": ["rigid", "hard abdomen", "board-like", "guarding"],
            "absolute_constipation": ["no gas", "no stool", "nothing passing", "complete block"],
            "severe_localized_pain": ["worst pain", "10/10", "unbearable", "sharp localized"],
            "altered_consciousness": ["confused", "drowsy", "can't stay awake", "disoriented"],
        }

        detected = []
        for flag, keywords in red_flags.items():
            for symptom in symptoms:
                if any(kw in symptom.lower() for kw in keywords):
                    detected.append(flag)
                    break

        if detected:
            return {
                "red_flags_present": True,
                "detected": detected,
                "recommendation": EscalationLevel.EMERGENCY.value if len(detected) > 1 else EscalationLevel.URGENT.value,
                "message": "Red flag symptoms detected. Please seek medical attention.",
            }

        return {
            "red_flags_present": False,
            "detected": [],
            "recommendation": None,
            "message": "No immediate red flags detected. Safe to proceed with assessment.",
        }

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
            "why_exists": doctrine.why_exists.strip(),
            "missing_variable": doctrine.missing_variable,
            "intervention_steps": [
                {"step": s.order, "action": s.action, "rationale": s.rationale}
                for s in doctrine.intervention_steps
            ],
            "escalation_thresholds": [
                {"condition": t.condition, "action": t.action.value}
                for t in doctrine.escalation_thresholds
            ],
            "tags": doctrine.tags,
        }, indent=2)
