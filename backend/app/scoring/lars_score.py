"""
LARS Recovery Score - A patient-facing metric for tracking recovery trajectory.

This scoring system helps patients understand their recovery progress over time.
It is NOT a diagnostic tool. It's a personal tracking metric to:
1. See trends in your recovery journey
2. Prepare for conversations with your healthcare team
3. Build confidence through measurable progress

The score considers multiple dimensions based on observations from lived experience.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional
import statistics


class ScoreDimension(str, Enum):
    """The five dimensions of LARS recovery tracking."""
    SYMPTOM_CONTROL = "symptom_control"
    HYDRATION_STATUS = "hydration_status"
    SYSTEM_STABILITY = "system_stability"
    DAILY_FUNCTION = "daily_function"
    CONFIDENCE = "confidence"


@dataclass
class DimensionScore:
    """Score for a single dimension (0-100)."""
    dimension: ScoreDimension
    score: int  # 0-100
    trend: str  # "improving", "stable", "declining"
    insight: str  # What this means for the patient

    def __post_init__(self):
        self.score = max(0, min(100, self.score))


@dataclass
class DailyCheckIn:
    """Patient's daily check-in data."""
    date: datetime

    # Symptom tracking (1-5 scale, 1=severe, 5=minimal)
    urgency_level: int
    clustering_episodes: int  # Count of clustering events
    incontinence_events: int
    pain_level: int  # 1-5

    # Hydration (simple tracking)
    fluid_intake_glasses: int  # Glasses of water/fluids
    hydration_feeling: int  # 1-5 (1=very dehydrated, 5=well hydrated)

    # Function
    hours_away_from_bathroom: float  # Confidence to be away
    activities_completed: int  # Things you could do today

    # Stability
    unexpected_symptoms: bool  # Any surprises today?
    pattern_consistent: bool  # Did today follow your usual pattern?

    # Confidence
    anxiety_level: int  # 1-5 (1=high anxiety, 5=calm)
    confidence_leaving_home: int  # 1-5


@dataclass
class LARSRecoveryScore:
    """
    The LARS Recovery Score - your personal recovery metric.

    This is NOT a medical score. It's a personal tracking tool to help you:
    - See your progress over time
    - Notice patterns in your recovery
    - Have better conversations with your care team

    Score ranges:
    - 80-100: Strong recovery trajectory
    - 60-79: Progressing well, some challenging days
    - 40-59: Working through it, support helpful
    - 20-39: Difficult period, consider reaching out to care team
    - 0-19: Please contact your healthcare provider
    """

    overall_score: int  # 0-100
    dimension_scores: dict[ScoreDimension, DimensionScore]
    calculated_at: datetime
    trend_7_day: str  # "improving", "stable", "declining"
    trend_30_day: str

    # Patient-friendly insights
    highlight: str  # "Your hydration consistency is paying off"
    focus_area: str  # "Consider tracking fluid intake more closely"
    questions_for_doctor: list[str]

    # Disclaimer always present
    disclaimer: str = field(default=(
        "This score is a personal tracking tool, not a medical assessment. "
        "It helps you understand patterns in your recovery. "
        "Always consult your healthcare provider for medical guidance."
    ))


class LARSScoreCalculator:
    """
    Calculates the LARS Recovery Score from patient check-ins.

    The algorithm weights recent days more heavily and looks for
    patterns of stability, which matter more than single good/bad days.
    """

    DIMENSION_WEIGHTS = {
        ScoreDimension.SYMPTOM_CONTROL: 0.30,
        ScoreDimension.HYDRATION_STATUS: 0.15,
        ScoreDimension.SYSTEM_STABILITY: 0.20,
        ScoreDimension.DAILY_FUNCTION: 0.20,
        ScoreDimension.CONFIDENCE: 0.15,
    }

    def __init__(self):
        self.check_ins: list[DailyCheckIn] = []

    def add_check_in(self, check_in: DailyCheckIn) -> None:
        """Add a daily check-in."""
        self.check_ins.append(check_in)
        self.check_ins.sort(key=lambda x: x.date, reverse=True)

    def calculate_score(self) -> Optional[LARSRecoveryScore]:
        """Calculate the current LARS Recovery Score."""
        if len(self.check_ins) < 3:
            return None  # Need at least 3 days of data

        recent = self.check_ins[:7]  # Last 7 days

        dimensions = {
            ScoreDimension.SYMPTOM_CONTROL: self._calc_symptom_score(recent),
            ScoreDimension.HYDRATION_STATUS: self._calc_hydration_score(recent),
            ScoreDimension.SYSTEM_STABILITY: self._calc_stability_score(recent),
            ScoreDimension.DAILY_FUNCTION: self._calc_function_score(recent),
            ScoreDimension.CONFIDENCE: self._calc_confidence_score(recent),
        }

        # Weighted overall score
        overall = sum(
            dimensions[dim].score * self.DIMENSION_WEIGHTS[dim]
            for dim in ScoreDimension
        )

        # Calculate trends
        trend_7 = self._calculate_trend(7)
        trend_30 = self._calculate_trend(30)

        # Generate insights
        highlight, focus = self._generate_insights(dimensions)
        questions = self._generate_questions(dimensions)

        return LARSRecoveryScore(
            overall_score=int(overall),
            dimension_scores=dimensions,
            calculated_at=datetime.now(),
            trend_7_day=trend_7,
            trend_30_day=trend_30,
            highlight=highlight,
            focus_area=focus,
            questions_for_doctor=questions,
        )

    def _calc_symptom_score(self, check_ins: list[DailyCheckIn]) -> DimensionScore:
        """Calculate symptom control dimension."""
        if not check_ins:
            return DimensionScore(
                dimension=ScoreDimension.SYMPTOM_CONTROL,
                score=50,
                trend="stable",
                insight="Not enough data yet"
            )

        # Average of symptom indicators (normalized to 0-100)
        urgency_scores = [(5 - c.urgency_level) * 25 for c in check_ins]
        clustering_scores = [max(0, 100 - c.clustering_episodes * 20) for c in check_ins]
        incontinence_scores = [max(0, 100 - c.incontinence_events * 25) for c in check_ins]
        pain_scores = [(5 - c.pain_level) * 25 for c in check_ins]

        avg_urgency = statistics.mean(urgency_scores)
        avg_clustering = statistics.mean(clustering_scores)
        avg_incontinence = statistics.mean(incontinence_scores)
        avg_pain = statistics.mean(pain_scores)

        score = int((avg_urgency * 0.3 + avg_clustering * 0.25 +
                    avg_incontinence * 0.25 + avg_pain * 0.2))

        trend = self._dimension_trend(check_ins, lambda c: c.urgency_level + c.pain_level)

        if score >= 70:
            insight = "Your symptoms are well-managed recently"
        elif score >= 50:
            insight = "Some symptom variability - tracking patterns may help"
        else:
            insight = "Symptoms have been challenging - consider discussing with your care team"

        return DimensionScore(
            dimension=ScoreDimension.SYMPTOM_CONTROL,
            score=score,
            trend=trend,
            insight=insight
        )

    def _calc_hydration_score(self, check_ins: list[DailyCheckIn]) -> DimensionScore:
        """Calculate hydration status dimension."""
        if not check_ins:
            return DimensionScore(
                dimension=ScoreDimension.HYDRATION_STATUS,
                score=50,
                trend="stable",
                insight="Not enough data yet"
            )

        intake_scores = [min(100, c.fluid_intake_glasses * 12.5) for c in check_ins]
        feeling_scores = [c.hydration_feeling * 20 for c in check_ins]

        score = int((statistics.mean(intake_scores) * 0.4 +
                    statistics.mean(feeling_scores) * 0.6))

        trend = self._dimension_trend(check_ins, lambda c: c.hydration_feeling)

        if score >= 70:
            insight = "Hydration looks consistent - this supports LARS stability"
        elif score >= 50:
            insight = "Some hydration variability - even small dips can amplify symptoms"
        else:
            insight = "Hydration may be affecting your symptoms - a key area to focus on"

        return DimensionScore(
            dimension=ScoreDimension.HYDRATION_STATUS,
            score=score,
            trend=trend,
            insight=insight
        )

    def _calc_stability_score(self, check_ins: list[DailyCheckIn]) -> DimensionScore:
        """Calculate system stability dimension - consistency matters."""
        if not check_ins:
            return DimensionScore(
                dimension=ScoreDimension.SYSTEM_STABILITY,
                score=50,
                trend="stable",
                insight="Not enough data yet"
            )

        # Stability is about consistency, not just good days
        unexpected_count = sum(1 for c in check_ins if c.unexpected_symptoms)
        consistent_count = sum(1 for c in check_ins if c.pattern_consistent)

        unexpected_score = max(0, 100 - unexpected_count * 15)
        consistent_score = (consistent_count / len(check_ins)) * 100

        # Also look at variance in symptom scores
        urgency_values = [c.urgency_level for c in check_ins]
        variance_penalty = 0
        if len(urgency_values) >= 3:
            variance = statistics.stdev(urgency_values)
            variance_penalty = min(20, variance * 10)

        score = int((unexpected_score * 0.3 + consistent_score * 0.5) - variance_penalty)
        score = max(0, min(100, score))

        trend = "stable" if consistent_count >= len(check_ins) * 0.7 else "variable"

        if score >= 70:
            insight = "Your system is showing good consistency - this is recovery progress"
        elif score >= 50:
            insight = "Some variability in patterns - this is normal during recovery"
        else:
            insight = "Patterns are unpredictable right now - focus on basics (hydration, rest)"

        return DimensionScore(
            dimension=ScoreDimension.SYSTEM_STABILITY,
            score=score,
            trend=trend,
            insight=insight
        )

    def _calc_function_score(self, check_ins: list[DailyCheckIn]) -> DimensionScore:
        """Calculate daily function dimension."""
        if not check_ins:
            return DimensionScore(
                dimension=ScoreDimension.DAILY_FUNCTION,
                score=50,
                trend="stable",
                insight="Not enough data yet"
            )

        bathroom_scores = [min(100, c.hours_away_from_bathroom * 12.5) for c in check_ins]
        activity_scores = [min(100, c.activities_completed * 20) for c in check_ins]

        score = int((statistics.mean(bathroom_scores) * 0.5 +
                    statistics.mean(activity_scores) * 0.5))

        trend = self._dimension_trend(check_ins, lambda c: c.hours_away_from_bathroom)

        if score >= 70:
            insight = "You're able to do most of what matters to you"
        elif score >= 50:
            insight = "Some limitations but managing - progress takes time"
        else:
            insight = "Daily activities are challenging - this is worth discussing with your team"

        return DimensionScore(
            dimension=ScoreDimension.DAILY_FUNCTION,
            score=score,
            trend=trend,
            insight=insight
        )

    def _calc_confidence_score(self, check_ins: list[DailyCheckIn]) -> DimensionScore:
        """Calculate confidence dimension."""
        if not check_ins:
            return DimensionScore(
                dimension=ScoreDimension.CONFIDENCE,
                score=50,
                trend="stable",
                insight="Not enough data yet"
            )

        anxiety_scores = [c.anxiety_level * 20 for c in check_ins]
        leaving_scores = [c.confidence_leaving_home * 20 for c in check_ins]

        score = int((statistics.mean(anxiety_scores) * 0.4 +
                    statistics.mean(leaving_scores) * 0.6))

        trend = self._dimension_trend(check_ins, lambda c: c.confidence_leaving_home)

        if score >= 70:
            insight = "Building confidence in managing your LARS"
        elif score >= 50:
            insight = "Confidence varies - this is completely normal"
        else:
            insight = "Anxiety is high - understanding your patterns can help build confidence"

        return DimensionScore(
            dimension=ScoreDimension.CONFIDENCE,
            score=score,
            trend=trend,
            insight=insight
        )

    def _dimension_trend(self, check_ins: list[DailyCheckIn], extractor) -> str:
        """Calculate trend for a dimension."""
        if len(check_ins) < 3:
            return "stable"

        values = [extractor(c) for c in check_ins]
        first_half = statistics.mean(values[len(values)//2:])
        second_half = statistics.mean(values[:len(values)//2])

        diff = second_half - first_half
        if diff > 0.5:
            return "improving"
        elif diff < -0.5:
            return "declining"
        return "stable"

    def _calculate_trend(self, days: int) -> str:
        """Calculate overall trend over specified days."""
        if len(self.check_ins) < days:
            return "stable"

        recent = self.check_ins[:min(days, len(self.check_ins))]

        # Simple trend based on symptom and confidence
        early = recent[len(recent)//2:]
        late = recent[:len(recent)//2]

        early_avg = statistics.mean([c.urgency_level + c.confidence_leaving_home for c in early])
        late_avg = statistics.mean([c.urgency_level + c.confidence_leaving_home for c in late])

        diff = late_avg - early_avg
        if diff > 1:
            return "improving"
        elif diff < -1:
            return "declining"
        return "stable"

    def _generate_insights(self, dimensions: dict) -> tuple[str, str]:
        """Generate highlight and focus area."""
        # Find best and worst dimensions
        sorted_dims = sorted(dimensions.items(), key=lambda x: x[1].score, reverse=True)
        best = sorted_dims[0]
        worst = sorted_dims[-1]

        highlights = {
            ScoreDimension.SYMPTOM_CONTROL: "Your symptom management is your strongest area right now",
            ScoreDimension.HYDRATION_STATUS: "Your hydration consistency is supporting your recovery",
            ScoreDimension.SYSTEM_STABILITY: "Your body is showing good day-to-day consistency",
            ScoreDimension.DAILY_FUNCTION: "You're maintaining good daily function",
            ScoreDimension.CONFIDENCE: "Your confidence in managing LARS is growing",
        }

        focus_areas = {
            ScoreDimension.SYMPTOM_CONTROL: "Consider tracking which foods or activities affect symptoms",
            ScoreDimension.HYDRATION_STATUS: "Consistent hydration can significantly improve LARS symptoms",
            ScoreDimension.SYSTEM_STABILITY: "Focus on consistency in meals, hydration, and rest",
            ScoreDimension.DAILY_FUNCTION: "Small, predictable activities can rebuild confidence",
            ScoreDimension.CONFIDENCE: "Understanding your patterns helps build confidence over time",
        }

        return highlights[best[0]], focus_areas[worst[0]]

    def _generate_questions(self, dimensions: dict) -> list[str]:
        """Generate questions for doctor based on scores."""
        questions = []

        symptom_score = dimensions[ScoreDimension.SYMPTOM_CONTROL].score
        if symptom_score < 50:
            questions.append("My symptoms have been challenging lately - are there additional management options we could discuss?")

        stability_score = dimensions[ScoreDimension.SYSTEM_STABILITY].score
        if stability_score < 50:
            questions.append("My symptoms are unpredictable - is this expected at my stage of recovery?")

        hydration_score = dimensions[ScoreDimension.HYDRATION_STATUS].score
        if hydration_score < 60:
            questions.append("Could hydration be affecting my LARS symptoms? What's the recommended intake?")

        function_score = dimensions[ScoreDimension.DAILY_FUNCTION].score
        if function_score < 50:
            questions.append("I'm having trouble with daily activities - are there strategies that could help?")

        if not questions:
            questions.append("My recovery seems to be progressing - is this trajectory what you'd expect?")

        return questions


# API-friendly functions
def create_check_in(
    urgency: int,
    clustering: int,
    incontinence: int,
    pain: int,
    fluids: int,
    hydration_feel: int,
    hours_out: float,
    activities: int,
    unexpected: bool,
    consistent: bool,
    anxiety: int,
    confidence: int,
) -> DailyCheckIn:
    """Create a daily check-in from simple inputs."""
    return DailyCheckIn(
        date=datetime.now(),
        urgency_level=urgency,
        clustering_episodes=clustering,
        incontinence_events=incontinence,
        pain_level=pain,
        fluid_intake_glasses=fluids,
        hydration_feeling=hydration_feel,
        hours_away_from_bathroom=hours_out,
        activities_completed=activities,
        unexpected_symptoms=unexpected,
        pattern_consistent=consistent,
        anxiety_level=anxiety,
        confidence_leaving_home=confidence,
    )


def score_to_dict(score: LARSRecoveryScore) -> dict:
    """Convert score to API-friendly dictionary."""
    return {
        "overall_score": score.overall_score,
        "trend_7_day": score.trend_7_day,
        "trend_30_day": score.trend_30_day,
        "dimensions": {
            dim.value: {
                "score": ds.score,
                "trend": ds.trend,
                "insight": ds.insight,
            }
            for dim, ds in score.dimension_scores.items()
        },
        "highlight": score.highlight,
        "focus_area": score.focus_area,
        "questions_for_doctor": score.questions_for_doctor,
        "calculated_at": score.calculated_at.isoformat(),
        "disclaimer": score.disclaimer,
    }
