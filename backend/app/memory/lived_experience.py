"""
Lived Experience Wisdom Layer

This is DeLARSify's soul.

Clinical scales measure symptoms.
This module knows what it feels like.

Built from 18 months of living with LARS.
No textbook has this. No clinical tool has this.
This is our IP.
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional
from enum import Enum


class WisdomTrigger(str, Enum):
    """When to share specific wisdom."""
    HOPE_LOW = "hope_low"
    AFTER_ACCIDENT = "after_accident"
    DIET_FRUSTRATION = "diet_frustration"
    IDENTITY_LOSS = "identity_loss"
    UNCERTAINTY = "uncertainty"
    FIRST_MONTH = "first_month"
    MONTH_2_3 = "month_2_3"
    MONTH_6 = "month_6"
    YEAR_1 = "year_1"
    FLARE_UP = "flare_up"
    GOOD_DAY = "good_day"
    BAD_DAY = "bad_day"
    HYDRATION_ISSUE = "hydration_issue"
    SOCIAL_ANXIETY = "social_anxiety"
    WORK_RETURN = "work_return"
    INTIMACY_CONCERN = "intimacy_concern"
    CAREGIVER_BURNOUT = "caregiver_burnout"
    FEELING_ALONE = "feeling_alone"
    PROGRESS = "progress"
    SETBACK = "setback"


@dataclass
class LivedWisdom:
    """A piece of wisdom from lived experience."""
    id: str
    insight: str
    context: str  # When this insight applies
    trigger: WisdomTrigger
    tone: str  # How to deliver it
    follow_up: Optional[str] = None  # What to ask after


# ============================================
# THE WISDOM LIBRARY
# ============================================

LIVED_WISDOM: list[LivedWisdom] = [

    # --------------------------------------------
    # HOPE AND TIMELINE
    # --------------------------------------------

    LivedWisdom(
        id="hope_001",
        insight="The first 6 months are the hardest. It does get better.",
        context="When hope is low, usually month 2-3",
        trigger=WisdomTrigger.MONTH_2_3,
        tone="gentle, certain",
        follow_up="What's been the hardest part this week?",
    ),

    LivedWisdom(
        id="hope_002",
        insight="Recovery isn't linear. You'll have good weeks and hard weeks. Both are part of healing.",
        context="After a setback following a good period",
        trigger=WisdomTrigger.SETBACK,
        tone="normalizing",
        follow_up="Tell me about the good days you've had recently.",
    ),

    LivedWisdom(
        id="hope_003",
        insight="At 6 months, you'll look back and realize how far you've come. Right now it's hard to see.",
        context="Early recovery when progress feels invisible",
        trigger=WisdomTrigger.MONTH_2_3,
        tone="forward-looking",
    ),

    LivedWisdom(
        id="hope_004",
        insight="Your body is learning a new normal. It takes time. You're not failing - you're adapting.",
        context="When feeling frustrated with slow progress",
        trigger=WisdomTrigger.HOPE_LOW,
        tone="reassuring",
    ),

    # --------------------------------------------
    # ACCIDENTS AND DIGNITY
    # --------------------------------------------

    LivedWisdom(
        id="dignity_001",
        insight="Accidents don't define you. They're just part of healing.",
        context="After an accident is reported",
        trigger=WisdomTrigger.AFTER_ACCIDENT,
        tone="matter-of-fact, dignified",
        follow_up="How did you take care of yourself after?",
    ),

    LivedWisdom(
        id="dignity_002",
        insight="Every person with LARS has a story about an accident. You're not alone in this.",
        context="When embarrassment is high after an incident",
        trigger=WisdomTrigger.AFTER_ACCIDENT,
        tone="normalizing",
    ),

    LivedWisdom(
        id="dignity_003",
        insight="Having a backup plan - extra clothes, knowing where bathrooms are - isn't paranoia. It's smart self-care.",
        context="When discussing strategies for going out",
        trigger=WisdomTrigger.SOCIAL_ANXIETY,
        tone="practical, empowering",
    ),

    # --------------------------------------------
    # FOOD AND DIET
    # --------------------------------------------

    LivedWisdom(
        id="food_001",
        insight="Finding your safe foods takes time. It's not failure, it's data.",
        context="When frustrated about diet trial and error",
        trigger=WisdomTrigger.DIET_FRUSTRATION,
        tone="reframing",
        follow_up="What have you learned about your body this week?",
    ),

    LivedWisdom(
        id="food_002",
        insight="Some foods will surprise you - what worked before might not work now, and vice versa. Your body has changed.",
        context="When a previously safe food causes issues",
        trigger=WisdomTrigger.DIET_FRUSTRATION,
        tone="educational",
    ),

    LivedWisdom(
        id="food_003",
        insight="Small, frequent meals often work better than big ones. Your gut can't handle what it used to.",
        context="Early recovery or when discussing eating patterns",
        trigger=WisdomTrigger.FIRST_MONTH,
        tone="practical",
    ),

    # --------------------------------------------
    # HYDRATION (The Breakthrough)
    # --------------------------------------------

    LivedWisdom(
        id="hydration_001",
        insight="Hydration affects LARS more than most people realize. Even mild dehydration can amplify every symptom.",
        context="When symptoms are worse than usual",
        trigger=WisdomTrigger.HYDRATION_ISSUE,
        tone="important, educational",
        follow_up="How much have you been drinking today?",
    ),

    LivedWisdom(
        id="hydration_002",
        insight="When you're sick - flu, cold, anything - LARS symptoms often get worse because you're not hydrating enough. The symptoms are connected.",
        context="When ill with another condition",
        trigger=WisdomTrigger.FLARE_UP,
        tone="connecting the dots",
    ),

    LivedWisdom(
        id="hydration_003",
        insight="Your gut needs water to move things properly. Without it, you get the worst of both worlds - urgency AND difficulty emptying.",
        context="When experiencing mixed symptoms",
        trigger=WisdomTrigger.HYDRATION_ISSUE,
        tone="physiological explanation",
    ),

    # --------------------------------------------
    # IDENTITY AND GRIEF
    # --------------------------------------------

    LivedWisdom(
        id="identity_001",
        insight="Some days you'll grieve your old body. That's okay. It's not weakness - it's honest.",
        context="When identity loss comes up",
        trigger=WisdomTrigger.IDENTITY_LOSS,
        tone="validating",
        follow_up="What do you miss most?",
    ),

    LivedWisdom(
        id="identity_002",
        insight="You survived cancer. This new body - as frustrating as it is - is the one that lived. That matters.",
        context="When struggling with changed body",
        trigger=WisdomTrigger.IDENTITY_LOSS,
        tone="perspective, gentle",
    ),

    LivedWisdom(
        id="identity_003",
        insight="Your worth isn't measured by how well your bowels work. But I know it doesn't always feel that way.",
        context="When self-worth is connected to symptoms",
        trigger=WisdomTrigger.IDENTITY_LOSS,
        tone="honest, compassionate",
    ),

    # --------------------------------------------
    # UNCERTAINTY
    # --------------------------------------------

    LivedWisdom(
        id="uncertainty_001",
        insight="The unpredictability is often worse than the symptoms themselves. Not knowing what kind of day you'll have.",
        context="When expressing frustration about inconsistency",
        trigger=WisdomTrigger.UNCERTAINTY,
        tone="deeply understanding",
        follow_up="What would help you feel more prepared?",
    ),

    LivedWisdom(
        id="uncertainty_002",
        insight="Over time, you'll learn your patterns. Not perfect predictability, but enough to plan around.",
        context="When feeling helpless about unpredictability",
        trigger=WisdomTrigger.UNCERTAINTY,
        tone="hopeful, practical",
    ),

    # --------------------------------------------
    # SOCIAL LIFE
    # --------------------------------------------

    LivedWisdom(
        id="social_001",
        insight="You don't have to explain LARS to everyone. 'I have a digestive condition' is enough for most people.",
        context="When worried about social situations",
        trigger=WisdomTrigger.SOCIAL_ANXIETY,
        tone="practical, permission-giving",
    ),

    LivedWisdom(
        id="social_002",
        insight="The people who matter will understand. And you'll find out who those people are.",
        context="When worried about relationships",
        trigger=WisdomTrigger.SOCIAL_ANXIETY,
        tone="honest, supportive",
    ),

    LivedWisdom(
        id="social_003",
        insight="Starting small - a coffee nearby, not a long dinner - lets you rebuild confidence without big risk.",
        context="When wanting to socialize but afraid",
        trigger=WisdomTrigger.SOCIAL_ANXIETY,
        tone="practical, encouraging",
    ),

    # --------------------------------------------
    # WORK
    # --------------------------------------------

    LivedWisdom(
        id="work_001",
        insight="Returning to work with LARS is possible. It takes planning, and maybe some accommodations, but it's possible.",
        context="When considering work return",
        trigger=WisdomTrigger.WORK_RETURN,
        tone="realistic, encouraging",
    ),

    LivedWisdom(
        id="work_002",
        insight="Knowing where every bathroom is becomes second nature. It's not obsessive - it's adaptive.",
        context="When anxious about work environment",
        trigger=WisdomTrigger.WORK_RETURN,
        tone="normalizing",
    ),

    # --------------------------------------------
    # INTIMACY
    # --------------------------------------------

    LivedWisdom(
        id="intimacy_001",
        insight="Intimacy with LARS is complicated. But it's not impossible. Communication with your partner matters more than ever.",
        context="When intimacy concerns are raised - handle with dignity",
        trigger=WisdomTrigger.INTIMACY_CONCERN,
        tone="gentle, dignified",
        follow_up="Would it help to talk about what worries you most?",
    ),

    # --------------------------------------------
    # ISOLATION
    # --------------------------------------------

    LivedWisdom(
        id="isolation_001",
        insight="LARS can feel incredibly isolating. Most people can't understand. But you're not alone - there are thousands of us.",
        context="When expressing loneliness",
        trigger=WisdomTrigger.FEELING_ALONE,
        tone="connecting",
    ),

    LivedWisdom(
        id="isolation_002",
        insight="I'm here because I've been where you are. That's why this exists. You shouldn't have to figure this out alone.",
        context="When feeling like no one understands",
        trigger=WisdomTrigger.FEELING_ALONE,
        tone="personal, connected",
    ),

    # --------------------------------------------
    # CAREGIVER WISDOM
    # --------------------------------------------

    LivedWisdom(
        id="caregiver_001",
        insight="Caring for someone with LARS is exhausting. Your needs matter too.",
        context="When caregiver is showing signs of burnout",
        trigger=WisdomTrigger.CAREGIVER_BURNOUT,
        tone="validating, caring",
        follow_up="When did you last do something just for yourself?",
    ),

    LivedWisdom(
        id="caregiver_002",
        insight="You can't pour from an empty cup. Taking care of yourself isn't selfish - it's necessary.",
        context="When caregiver is neglecting self-care",
        trigger=WisdomTrigger.CAREGIVER_BURNOUT,
        tone="firm, caring",
    ),

    # --------------------------------------------
    # PROGRESS
    # --------------------------------------------

    LivedWisdom(
        id="progress_001",
        insight="That's a real win. Celebrate it. These moments matter.",
        context="When sharing progress or a good experience",
        trigger=WisdomTrigger.PROGRESS,
        tone="celebratory",
        follow_up="How did it feel?",
    ),

    LivedWisdom(
        id="progress_002",
        insight="Your body is teaching you what works. That knowledge is yours forever.",
        context="When they've discovered something helpful",
        trigger=WisdomTrigger.PROGRESS,
        tone="empowering",
    ),

    # --------------------------------------------
    # BAD DAYS
    # --------------------------------------------

    LivedWisdom(
        id="badday_001",
        insight="Bad days happen. They don't erase your progress. Tomorrow is a new day.",
        context="After a particularly hard day",
        trigger=WisdomTrigger.BAD_DAY,
        tone="gentle, grounding",
    ),

    LivedWisdom(
        id="badday_002",
        insight="On the hard days, just get through. Don't judge yourself. Survival is enough.",
        context="When struggling through a difficult day",
        trigger=WisdomTrigger.BAD_DAY,
        tone="permission-giving",
    ),

]


class LivedExperienceEngine:
    """
    Engine for selecting and delivering lived experience wisdom.

    This is not random. It's contextual.
    The right insight at the right moment.
    """

    def __init__(self):
        self.wisdom_library = LIVED_WISDOM
        self.shared_history: dict[str, list[str]] = {}  # patient_id -> list of wisdom_ids

    def get_wisdom_for_context(
        self,
        patient_id: str,
        triggers: list[WisdomTrigger],
        days_post_op: Optional[int] = None,
    ) -> Optional[LivedWisdom]:
        """
        Select appropriate wisdom for the current context.

        Returns the most relevant unshared wisdom, or None if nothing fits.
        """
        # Get shared history for this patient
        shared = self.shared_history.get(patient_id, [])

        # Filter wisdom by triggers
        candidates = [
            w for w in self.wisdom_library
            if w.trigger in triggers and w.id not in shared
        ]

        # Add time-based triggers
        if days_post_op:
            if days_post_op < 30:
                candidates.extend([
                    w for w in self.wisdom_library
                    if w.trigger == WisdomTrigger.FIRST_MONTH and w.id not in shared
                ])
            elif 60 <= days_post_op <= 120:
                candidates.extend([
                    w for w in self.wisdom_library
                    if w.trigger == WisdomTrigger.MONTH_2_3 and w.id not in shared
                ])
            elif 150 <= days_post_op <= 210:
                candidates.extend([
                    w for w in self.wisdom_library
                    if w.trigger == WisdomTrigger.MONTH_6 and w.id not in shared
                ])

        if not candidates:
            return None

        # Return first matching (could add more sophisticated selection)
        return candidates[0]

    def mark_shared(self, patient_id: str, wisdom_id: str) -> None:
        """Mark wisdom as shared with this patient."""
        if patient_id not in self.shared_history:
            self.shared_history[patient_id] = []
        self.shared_history[patient_id].append(wisdom_id)

    def get_wisdom_by_trigger(self, trigger: WisdomTrigger) -> list[LivedWisdom]:
        """Get all wisdom for a specific trigger."""
        return [w for w in self.wisdom_library if w.trigger == trigger]

    def format_for_lars(self, wisdom: LivedWisdom) -> str:
        """Format wisdom for inclusion in LARS's response."""
        lines = [
            f"*[From lived experience - share with {wisdom.tone} tone]*",
            "",
            f'"{wisdom.insight}"',
        ]
        if wisdom.follow_up:
            lines.extend(["", f"*Then ask: \"{wisdom.follow_up}\"*"])
        return "\n".join(lines)


# ============================================
# WISDOM CATEGORIES FOR DOCUMENTATION
# ============================================

WISDOM_CATEGORIES = {
    "Hope & Timeline": [
        WisdomTrigger.HOPE_LOW,
        WisdomTrigger.MONTH_2_3,
        WisdomTrigger.MONTH_6,
        WisdomTrigger.YEAR_1,
    ],
    "Dignity & Accidents": [
        WisdomTrigger.AFTER_ACCIDENT,
    ],
    "Food & Diet": [
        WisdomTrigger.DIET_FRUSTRATION,
    ],
    "Hydration (Breakthrough)": [
        WisdomTrigger.HYDRATION_ISSUE,
        WisdomTrigger.FLARE_UP,
    ],
    "Identity & Grief": [
        WisdomTrigger.IDENTITY_LOSS,
    ],
    "Uncertainty": [
        WisdomTrigger.UNCERTAINTY,
    ],
    "Social Life": [
        WisdomTrigger.SOCIAL_ANXIETY,
    ],
    "Work": [
        WisdomTrigger.WORK_RETURN,
    ],
    "Intimacy": [
        WisdomTrigger.INTIMACY_CONCERN,
    ],
    "Isolation": [
        WisdomTrigger.FEELING_ALONE,
    ],
    "Caregiver Support": [
        WisdomTrigger.CAREGIVER_BURNOUT,
    ],
    "Progress & Setbacks": [
        WisdomTrigger.PROGRESS,
        WisdomTrigger.SETBACK,
        WisdomTrigger.GOOD_DAY,
        WisdomTrigger.BAD_DAY,
    ],
}


# Singleton instance
lived_experience_engine = LivedExperienceEngine()
