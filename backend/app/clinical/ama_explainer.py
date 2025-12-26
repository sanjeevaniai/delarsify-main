"""AMA (Ask Me Anything) Explainability Layer.

The AMA layer provides patient education and explanation,
transforming clinical knowledge into accessible understanding.

Core Purpose:
    Build confidence. Reduce panic. Teach pattern recognition.

Design Principle:
    DeLARSify does not replace doctors.
    It replaces fear with physiology.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum
import json
from pathlib import Path

from .case_doctrine import CaseDoctrineService, CaseDoctrine


class ExplanationTone(str, Enum):
    """Tone for explanations."""
    REASSURING = "reassuring"
    EDUCATIONAL = "educational"
    URGENT = "urgent"
    EMPOWERING = "empowering"


class AudienceLevel(str, Enum):
    """Audience knowledge level."""
    PATIENT = "patient"  # Simple, accessible language
    CAREGIVER = "caregiver"  # Practical focus
    CLINICIAN = "clinician"  # Technical detail
    RESEARCHER = "researcher"  # Full physiological detail


@dataclass
class Explanation:
    """An explanation for a patient question or situation."""
    topic: str
    summary: str
    detailed_explanation: str
    physiology: str
    what_to_do: list[str]
    what_to_avoid: list[str]
    when_to_worry: list[str]
    confidence_message: str
    sources: list[str]
    tone: ExplanationTone


@dataclass
class PatternEducation:
    """Education about a symptom pattern."""
    pattern_name: str
    why_it_happens: str
    why_it_feels_scary: str
    why_its_usually_okay: str
    the_key_insight: str
    what_helps: list[str]
    what_doesnt_help: list[str]
    how_to_recognize_next_time: str


class AMAExplainer:
    """AMA Explainability service for patient education."""

    # Core messaging philosophy
    PHILOSOPHY = {
        "primary": "Replace fear with physiology",
        "secondary": "Reduce unnecessary escalation without increasing risk",
        "approach": "Education first, escalation when truly needed",
    }

    # Standard disclaimers
    DISCLAIMERS = {
        "not_medical_advice": """
            This information is educational and does not replace professional
            medical advice. Always consult your healthcare provider for
            medical decisions.
        """,
        "individual_variation": """
            Every person's body responds differently. What works for others
            may not work for you, and vice versa. Pay attention to your
            own patterns.
        """,
        "when_in_doubt": """
            If something feels seriously wrong, trust your instincts and
            seek medical attention. It's always okay to get checked out.
        """,
    }

    def __init__(self):
        """Initialize AMA Explainer."""
        self.doctrine_service = CaseDoctrineService()

        # Pre-built explanations for common LARS topics
        self.common_explanations = self._build_common_explanations()

    def explain_symptoms(
        self,
        symptoms: list[str],
        context: dict,
        audience: AudienceLevel = AudienceLevel.PATIENT
    ) -> dict:
        """Generate explanation for a symptom cluster.

        Args:
            symptoms: List of symptoms reported
            context: Patient context (intake, illness, etc.)
            audience: Who the explanation is for

        Returns:
            Comprehensive explanation with education
        """
        # Match to known patterns
        matches = self.doctrine_service.match_symptoms(symptoms, context)

        if matches:
            primary = matches[0]
            doctrine = self.doctrine_service.get_doctrine(primary["case_id"])
            ama_content = doctrine.ama_explainability if doctrine else {}

            return {
                "pattern_recognized": True,
                "pattern_name": primary["title"],
                "key_insight": primary["missing_variable"],
                "explanation": self._format_explanation(ama_content, audience),
                "confidence_level": min(primary["relevance_score"] / 5, 1.0),
                "educational_content": ama_content.get("key_messages", []),
                "when_to_seek_help": ama_content.get("when_to_seek_help", ""),
                "tone": ExplanationTone.REASSURING.value,
            }

        else:
            return {
                "pattern_recognized": False,
                "pattern_name": None,
                "key_insight": "Your symptoms don't match a known pattern in our database",
                "explanation": self._get_general_explanation(audience),
                "confidence_level": 0.3,
                "educational_content": [],
                "when_to_seek_help": self.DISCLAIMERS["when_in_doubt"],
                "tone": ExplanationTone.EDUCATIONAL.value,
            }

    def explain_physiology(
        self,
        topic: str,
        audience: AudienceLevel = AudienceLevel.PATIENT
    ) -> dict:
        """Explain the physiology behind a LARS phenomenon.

        Args:
            topic: What to explain (dehydration, gut_restart, etc.)
            audience: Target audience level

        Returns:
            Physiological explanation
        """
        explanations = {
            "dehydration_amplification": {
                "title": "Why Dehydration Makes Everything Worse",
                "simple": """
                    When you're dehydrated, especially without enough salt,
                    your nerves become hypersensitive. Pain signals get
                    amplified. Your gut slows down. Everything feels worse
                    than it actually is.

                    After LAR surgery, you feel this more intensely because
                    your gut's signaling is already heightened.
                """,
                "detailed": """
                    Electrolyte imbalance affects nerve conduction velocity
                    and threshold. Sodium depletion in particular leads to
                    nervous system hypersensitization. Combined with reduced
                    intravascular volume, this creates a pro-inflammatory
                    state that amplifies pain perception.

                    Post-LAR physiology includes altered visceral afferent
                    signaling, reduced rectal compliance, and heightened
                    awareness of luminal contents. This makes normal
                    dehydration effects feel pathological.
                """,
                "action": "Replace electrolytes, not just water"
            },
            "gut_restart": {
                "title": "The Gut Restart Sequence",
                "simple": """
                    When your gut slows down (from illness, dehydration, etc.),
                    it doesn't just magically start again. There's a sequence:

                    1. First, gas gets trapped (uncomfortable)
                    2. Then, as hydration improves, peristalsis resumes
                    3. Gas starts moving (lots of flatulence - good sign!)
                    4. Finally, a bowel movement occurs

                    This sequence can take several hours. The flatulence is
                    actually a sign things are working again.
                """,
                "detailed": """
                    Coordinated peristalsis requires adequate hydration and
                    electrolyte balance. Dehydration causes ileus-like
                    symptoms without true mechanical obstruction.

                    The restart sequence follows proximal-to-distal
                    coordination: small bowel activity resumes first,
                    then colonic, then rectal. Gas passage before stool
                    is expected and indicates restoration of motility.
                """,
                "action": "Wait for the sequence; don't force it"
            },
            "lars_sensitivity": {
                "title": "Why Everything Feels More Intense After Surgery",
                "simple": """
                    Your surgery changed how your gut communicates with your
                    brain. The normal 'buffer' of your rectum is reduced,
                    so signals arrive faster and feel stronger.

                    This isn't damage - it's adaptation. Your body is
                    learning a new normal. Things that others barely notice
                    can feel significant to you.

                    This sensitivity is real, not imagined. But it also
                    means that when you learn your patterns, you can
                    respond more effectively.
                """,
                "detailed": """
                    Low anterior resection removes the rectal ampulla,
                    reducing compliance and storage capacity. Neorectal
                    adaptation occurs over months to years but rarely
                    returns to baseline.

                    Visceral hypersensitivity post-surgery involves both
                    peripheral sensitization (altered nerve endings) and
                    central sensitization (spinal and brain processing).
                    This creates a lower threshold for urgency and
                    heightened awareness of rectal contents.
                """,
                "action": "Learn your patterns; respond with knowledge, not fear"
            },
        }

        if topic in explanations:
            exp = explanations[topic]
            content = exp["simple"] if audience == AudienceLevel.PATIENT else exp["detailed"]

            return {
                "topic": topic,
                "title": exp["title"],
                "explanation": content.strip(),
                "action": exp["action"],
                "audience_level": audience.value,
            }

        return {
            "topic": topic,
            "title": "Topic not found",
            "explanation": "We don't have specific information on this topic yet.",
            "action": "Ask your healthcare provider",
            "audience_level": audience.value,
        }

    def get_confidence_builders(self, situation: str) -> list[str]:
        """Get confidence-building messages for a situation.

        These messages help patients feel empowered rather than panicked.
        """
        builders = {
            "symptom_flare": [
                "This pattern has been seen before and typically resolves",
                "You can safely try self-management while monitoring for red flags",
                "Your body is doing exactly what it should - it just needs support",
                "Knowing this pattern makes future episodes less frightening",
            ],
            "uncertainty": [
                "It's okay not to have all the answers right away",
                "Monitoring and observation are valid medical strategies",
                "You know your body - trust your instincts about when to seek help",
                "Asking questions is always the right thing to do",
            ],
            "post_episode": [
                "You handled this well by staying informed",
                "Each episode you navigate teaches you more about your body",
                "This experience adds to your personal pattern library",
                "You've demonstrated that education empowers better decisions",
            ],
            "chronic_management": [
                "Living with LARS is challenging, and you're doing it",
                "Small improvements add up over time",
                "Your experience and knowledge are valuable",
                "You're part of a community facing similar challenges",
            ],
        }

        return builders.get(situation, builders["uncertainty"])

    def format_for_chat(
        self,
        content: dict,
        include_disclaimer: bool = True
    ) -> str:
        """Format explanation content for chat interface.

        Args:
            content: Explanation content dict
            include_disclaimer: Whether to include medical disclaimer

        Returns:
            Formatted string for chat display
        """
        parts = []

        if content.get("pattern_recognized"):
            parts.append(f"**Pattern Recognized:** {content['pattern_name']}")
            parts.append(f"\n**Key Insight:** {content['key_insight']}")

        if content.get("explanation"):
            parts.append(f"\n\n{content['explanation']}")

        if content.get("educational_content"):
            parts.append("\n\n**Understanding What's Happening:**")
            for item in content["educational_content"]:
                if isinstance(item, dict):
                    parts.append(f"\n*{item.get('topic', '')}*")
                    parts.append(item.get('message', '').strip())

        if content.get("when_to_seek_help"):
            parts.append(f"\n\n**When to Seek Help:**\n{content['when_to_seek_help'].strip()}")

        if include_disclaimer:
            parts.append(f"\n\n---\n*{self.DISCLAIMERS['not_medical_advice'].strip()}*")

        return "\n".join(parts)

    def _format_explanation(self, ama_content: dict, audience: AudienceLevel) -> str:
        """Format AMA content for specific audience."""
        messages = ama_content.get("key_messages", [])

        if not messages:
            return ""

        # For patients, use simpler language and focus on actionable info
        if audience == AudienceLevel.PATIENT:
            formatted = []
            for msg in messages[:3]:  # Limit for readability
                if isinstance(msg, dict):
                    formatted.append(msg.get("message", "").strip())
            return "\n\n".join(formatted)

        # For clinicians, include all content
        elif audience == AudienceLevel.CLINICIAN:
            return json.dumps(ama_content, indent=2)

        return str(ama_content)

    def _get_general_explanation(self, audience: AudienceLevel) -> str:
        """Get general explanation when no pattern matches."""
        if audience == AudienceLevel.PATIENT:
            return """
            Your symptoms don't match a pattern we've documented yet.
            This doesn't mean something is wrong - it means we need more
            information or your situation is unique.

            General advice for LARS patients:
            - Stay hydrated with electrolytes, not just water
            - Monitor symptoms and note any changes
            - Rest when your body tells you to
            - Seek help if symptoms worsen or red flags appear
            """
        return "No matching pattern found. Recommend clinical evaluation if symptoms persist."

    def _build_common_explanations(self) -> dict:
        """Build dictionary of common LARS explanations."""
        return {
            "urgency": Explanation(
                topic="Why do I have such sudden urgency?",
                summary="Reduced rectal capacity after surgery means less warning time",
                detailed_explanation="""
                    After LAR surgery, your rectum has less storage capacity.
                    Where you once had time between 'I need to go' and 'I need
                    to go NOW', that buffer is reduced. This is called reduced
                    rectal compliance.

                    This isn't a failure - it's your new normal. Over time,
                    your body may adapt somewhat, but learning to respond
                    quickly becomes a life skill for LARS patients.
                """,
                physiology="Reduced rectal compliance and heightened visceral sensitivity",
                what_to_do=[
                    "Know where bathrooms are in advance",
                    "Respond to early signals promptly",
                    "Consider dietary timing around activities",
                ],
                what_to_avoid=[
                    "Ignoring early warning signals",
                    "Eating trigger foods before important events",
                ],
                when_to_worry=[
                    "Blood in stool",
                    "Severe pain with urgency",
                    "Complete loss of control despite trying",
                ],
                confidence_message="Urgency is manageable with preparation and pattern recognition",
                sources=["LARS Score validation studies", "DeLARSify case doctrines"],
                tone=ExplanationTone.EMPOWERING,
            ),
            "clustering": Explanation(
                topic="Why do I have multiple bowel movements in a short time?",
                summary="Clustering is common in LARS - your body empties in stages",
                detailed_explanation="""
                    Clustering - having multiple bowel movements close together -
                    is one of the most common LARS symptoms. Your colon may not
                    empty completely in one go, leading to 2-3 (or more) trips
                    to the bathroom within a short period.

                    This often happens in the morning or after eating. It can
                    be frustrating, but it's a recognized pattern, not a sign
                    of worsening.
                """,
                physiology="Altered colonic motility and reduced reservoir function",
                what_to_do=[
                    "Allow time for clustering to complete before leaving home",
                    "Build extra bathroom time into morning routine",
                    "Use the bathroom even for 'maybe' signals during clusters",
                ],
                what_to_avoid=[
                    "Rushing through clusters",
                    "Fighting the urge to have subsequent movements",
                ],
                when_to_worry=[
                    "Clustering that never ends (>10 movements)",
                    "Associated with severe pain",
                    "Blood present in multiple movements",
                ],
                confidence_message="Clustering is annoying but manageable with routine adjustments",
                sources=["LARS symptom literature", "Patient experience data"],
                tone=ExplanationTone.REASSURING,
            ),
        }

    def get_common_explanation(self, topic: str) -> Optional[Explanation]:
        """Get a pre-built explanation for common topics."""
        return self.common_explanations.get(topic)
