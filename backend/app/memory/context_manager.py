"""
Context Manager - Loads, saves, and updates patient context.

LARS reads this before every interaction.
LARS updates this after every conversation.

This is how LARS remembers you.
"""

import json
import os
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Optional
import hashlib

from .patient_context import (
    PatientContext,
    PatientIdentity,
    MedicalContext,
    LARSAssessment,
    RecoveryProbability,
    WhatWorksForYou,
    EmotionalLandscape,
    LifeImpact,
    CaregiverContext,
    ConversationRecord,
    PatternsOverTime,
    ClinicalNotes,
    LARSApproach,
    SymptomProfile,
    FoodEntry,
    StrategyEntry,
    WinEntry,
    Milestone,
    SeverityTier,
    Trend,
    Frequency,
    EmotionalState,
)


class ContextManager:
    """
    Manages patient context - LARS's memory system.

    Responsibilities:
    1. Load context before every conversation
    2. Update context after every conversation
    3. Persist context securely
    4. Generate prompt-ready context for LARS
    """

    def __init__(self, storage_path: str = "./data/patient_contexts"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._context_cache: dict[str, PatientContext] = {}

    def _get_context_path(self, patient_id: str) -> Path:
        """Get path to patient's context file."""
        # Hash patient_id for privacy in filenames
        hashed = hashlib.sha256(patient_id.encode()).hexdigest()[:16]
        return self.storage_path / f"context_{hashed}.json"

    # ============================================
    # CORE OPERATIONS
    # ============================================

    def load_context(self, patient_id: str) -> Optional[PatientContext]:
        """
        Load patient context before a conversation.

        LARS calls this at the start of every interaction.
        """
        # Check cache first
        if patient_id in self._context_cache:
            return self._context_cache[patient_id]

        path = self._get_context_path(patient_id)
        if not path.exists():
            return None

        try:
            with open(path, 'r') as f:
                data = json.load(f)
            context = self._deserialize_context(data)
            self._context_cache[patient_id] = context
            return context
        except Exception as e:
            print(f"Error loading context for {patient_id}: {e}")
            return None

    def save_context(self, patient_id: str, context: PatientContext) -> bool:
        """
        Save patient context after updates.

        Called after every conversation.
        """
        path = self._get_context_path(patient_id)

        try:
            data = self._serialize_context(context)
            with open(path, 'w') as f:
                json.dump(data, f, indent=2, default=str)

            # Update cache
            self._context_cache[patient_id] = context
            return True
        except Exception as e:
            print(f"Error saving context for {patient_id}: {e}")
            return False

    def create_context(
        self,
        patient_id: str,
        name: str,
        preferred_name: str,
        surgery_type: str,
        surgery_date: date,
        **kwargs
    ) -> PatientContext:
        """
        Create a new patient context.

        Called when a patient first joins DeLARSify.
        """
        context = PatientContext(
            generated=datetime.now(),
            identity=PatientIdentity(
                patient_id=patient_id,
                name=name,
                preferred_name=preferred_name,
                age=kwargs.get('age'),
                location=kwargs.get('location'),
                language=kwargs.get('language', 'English'),
                timezone=kwargs.get('timezone', 'UTC'),
            ),
            medical=MedicalContext(
                surgery_type=surgery_type,
                surgery_date=surgery_date,
                surgeon_hospital=kwargs.get('surgeon_hospital'),
                ostomy_status=kwargs.get('ostomy_status', 'none'),
                radiation=kwargs.get('radiation', False),
                chemo=kwargs.get('chemo', False),
            ),
            lars_assessment=LARSAssessment(
                current_score=500,  # Start at midpoint
                confidence_interval=(400, 600),
                severity_tier=SeverityTier.MODERATE,
                trend=Trend.STABLE,
            ),
            recovery=RecoveryProbability(
                current_score=500,
                confidence_interval=(400, 600),
                predicted_trajectory="Too early to predict - we'll learn together",
            ),
            what_works=WhatWorksForYou(),
            emotional=EmotionalLandscape(
                current_state=EmotionalState.COPING,
            ),
            life_impact=LifeImpact(
                work_status="unknown",
                social_life="unknown",
                relationships="unknown",
            ),
            caregiver=CaregiverContext(),
            patterns=PatternsOverTime(),
            clinical_notes=ClinicalNotes(),
            approach=LARSApproach(
                tone="gentle",
                pacing="slow",
                opening_that_works=f"Hi {preferred_name}. How are you doing today?",
            ),
        )

        self.save_context(patient_id, context)
        return context

    # ============================================
    # CONVERSATION UPDATES
    # ============================================

    def record_conversation(
        self,
        patient_id: str,
        who: str,  # patient/caregiver
        topics: list[str],
        mood: Optional[str] = None,
        physical_status: Optional[str] = None,
        key_quote: Optional[str] = None,
        pattern_detected: Optional[str] = None,
        lars_note: Optional[str] = None,
        duration_minutes: Optional[int] = None,
    ) -> bool:
        """
        Record a conversation and update context.

        Called after every conversation ends.
        """
        context = self.load_context(patient_id)
        if not context:
            return False

        record = ConversationRecord(
            date=datetime.now(),
            who=who,
            duration_minutes=duration_minutes,
            mood=mood,
            physical_status=physical_status,
            topics=topics,
            key_quote=key_quote,
            pattern_detected=pattern_detected,
            lars_note=lars_note,
        )

        context.conversations.append(record)
        context.last_conversation = datetime.now()
        context.total_conversations += 1

        return self.save_context(patient_id, context)

    # ============================================
    # SYMPTOM UPDATES
    # ============================================

    def update_symptom(
        self,
        patient_id: str,
        symptom_name: str,
        frequency: str,
        severity: int,
        pattern: Optional[str] = None,
    ) -> bool:
        """Update or add a symptom profile."""
        context = self.load_context(patient_id)
        if not context or not context.lars_assessment:
            return False

        # Find existing or create new
        existing = next(
            (s for s in context.lars_assessment.symptoms if s.symptom_name == symptom_name),
            None
        )

        freq = Frequency(frequency) if frequency in [f.value for f in Frequency] else Frequency.WEEKLY

        if existing:
            existing.frequency = freq
            existing.severity = severity
            existing.pattern = pattern
        else:
            context.lars_assessment.symptoms.append(
                SymptomProfile(
                    symptom_name=symptom_name,
                    frequency=freq,
                    severity=severity,
                    pattern=pattern,
                )
            )

        # Recalculate LARS score
        self._recalculate_lars_score(context)

        return self.save_context(patient_id, context)

    def _recalculate_lars_score(self, context: PatientContext) -> None:
        """Recalculate LARS score based on symptoms."""
        if not context.lars_assessment or not context.lars_assessment.symptoms:
            return

        # Simple scoring: average severity * frequency weight
        frequency_weights = {
            Frequency.DAILY: 3,
            Frequency.WEEKLY: 2,
            Frequency.RARE: 1,
            Frequency.NEVER: 0,
        }

        total_score = 0
        for symptom in context.lars_assessment.symptoms:
            weight = frequency_weights.get(symptom.frequency, 1)
            total_score += symptom.severity * weight * 10

        # Normalize to 0-1000
        max_possible = len(context.lars_assessment.symptoms) * 10 * 3 * 10
        if max_possible > 0:
            normalized = int((total_score / max_possible) * 1000)
            context.lars_assessment.current_score = normalized

            # Update severity tier
            if normalized < 200:
                context.lars_assessment.severity_tier = SeverityTier.MINIMAL
            elif normalized < 400:
                context.lars_assessment.severity_tier = SeverityTier.MINOR
            elif normalized < 600:
                context.lars_assessment.severity_tier = SeverityTier.MODERATE
            elif normalized < 800:
                context.lars_assessment.severity_tier = SeverityTier.SEVERE
            else:
                context.lars_assessment.severity_tier = SeverityTier.CRITICAL

    # ============================================
    # FOOD UPDATES
    # ============================================

    def add_safe_food(self, patient_id: str, food: str) -> bool:
        """Add a safe food."""
        context = self.load_context(patient_id)
        if not context or not context.what_works:
            return False

        context.what_works.safe_foods.append(
            FoodEntry(food=food, date_learned=date.today())
        )
        return self.save_context(patient_id, context)

    def add_trigger_food(self, patient_id: str, food: str, reaction: str) -> bool:
        """Add a trigger food with reaction."""
        context = self.load_context(patient_id)
        if not context or not context.what_works:
            return False

        context.what_works.trigger_foods.append(
            FoodEntry(food=food, reaction=reaction, date_learned=date.today())
        )
        return self.save_context(patient_id, context)

    # ============================================
    # STRATEGY UPDATES
    # ============================================

    def add_strategy(
        self,
        patient_id: str,
        strategy: str,
        in_their_words: str,
        works: bool = True,
    ) -> bool:
        """Add a strategy that helps or doesn't help."""
        context = self.load_context(patient_id)
        if not context or not context.what_works:
            return False

        entry = StrategyEntry(
            strategy=strategy,
            in_their_words=in_their_words,
            date_learned=date.today(),
            works=works,
        )

        if works:
            context.what_works.strategies_that_help.append(entry)
        else:
            context.what_works.what_doesnt_work.append(entry)

        return self.save_context(patient_id, context)

    # ============================================
    # EMOTIONAL UPDATES
    # ============================================

    def record_win(
        self,
        patient_id: str,
        win: str,
        in_their_words: str,
    ) -> bool:
        """Record a win - progress worth celebrating."""
        context = self.load_context(patient_id)
        if not context or not context.emotional:
            return False

        context.emotional.wins.append(
            WinEntry(win=win, in_their_words=in_their_words, date=date.today())
        )
        return self.save_context(patient_id, context)

    def update_emotional_state(
        self,
        patient_id: str,
        state: str,
        primary_concern: Optional[str] = None,
    ) -> bool:
        """Update emotional state."""
        context = self.load_context(patient_id)
        if not context or not context.emotional:
            return False

        try:
            context.emotional.current_state = EmotionalState(state)
        except ValueError:
            context.emotional.current_state = EmotionalState.COPING

        if primary_concern:
            context.emotional.primary_concern = primary_concern

        return self.save_context(patient_id, context)

    # ============================================
    # MILESTONE UPDATES
    # ============================================

    def add_milestone(
        self,
        patient_id: str,
        milestone: str,
        how_they_felt: Optional[str] = None,
    ) -> bool:
        """Add a recovery milestone."""
        context = self.load_context(patient_id)
        if not context:
            return False

        context.milestones.append(
            Milestone(
                date=date.today(),
                milestone=milestone,
                how_they_felt=how_they_felt,
            )
        )
        return self.save_context(patient_id, context)

    # ============================================
    # APPROACH UPDATES
    # ============================================

    def update_approach(
        self,
        patient_id: str,
        tone: Optional[str] = None,
        what_to_avoid: Optional[list[str]] = None,
        opening: Optional[str] = None,
    ) -> bool:
        """Update how LARS should approach this patient."""
        context = self.load_context(patient_id)
        if not context or not context.approach:
            return False

        if tone:
            context.approach.tone = tone
        if what_to_avoid:
            context.approach.what_to_avoid = what_to_avoid
        if opening:
            context.approach.opening_that_works = opening

        return self.save_context(patient_id, context)

    # ============================================
    # PROMPT GENERATION
    # ============================================

    def get_prompt_context(self, patient_id: str) -> str:
        """
        Generate prompt context for LARS.

        Called before every response LARS generates.
        """
        context = self.load_context(patient_id)
        if not context:
            return "New patient - no history yet. Be extra gentle."

        return context.to_prompt_context()

    def get_full_prompt_injection(self, patient_id: str) -> str:
        """
        Generate full prompt injection for LARS.

        This is what LARS sees before responding.
        """
        context = self.load_context(patient_id)
        if not context:
            return self._new_patient_prompt()

        lines = [
            f"You are LARS, talking to {context.name}.",
            "",
            "What you know about them:",
            context.to_prompt_context(),
            "",
        ]

        # Add recent conversation context
        recent = context.recent_conversations
        if recent:
            lines.append("Recent conversations:")
            for conv in recent[-3:]:  # Last 3
                lines.append(f"  - {conv.date.strftime('%Y-%m-%d')}: {', '.join(conv.topics[:2])}")
                if conv.lars_note:
                    lines.append(f"    Note: {conv.lars_note}")
            lines.append("")

        # Add approach guidance
        if context.approach:
            lines.append("How to approach this conversation:")
            lines.append(f"  Tone: {context.approach.tone}")
            if context.approach.what_to_avoid:
                lines.append(f"  Avoid: {', '.join(context.approach.what_to_avoid)}")
            if context.approach.opening_that_works:
                lines.append(f"  Good opening: \"{context.approach.opening_that_works}\"")
            lines.append("")

        lines.extend([
            "Speak with dignity. Never rush. This is hard.",
            "Keep responses to 2-3 sentences unless they want more.",
            "",
            f"LARS: \"I see {context.name}. I know what they're going through. I'm here.\"",
        ])

        return "\n".join(lines)

    def _new_patient_prompt(self) -> str:
        """Prompt for new patients."""
        return """You are LARS, meeting someone new.

You don't know their story yet. Be gentle. Be curious.
Ask about them, not their symptoms first.
Let them share at their own pace.

This might be the first time they've talked to someone who understands.
Make it safe.

LARS: "I'm here. Take your time."
"""

    # ============================================
    # SERIALIZATION
    # ============================================

    def _serialize_context(self, context: PatientContext) -> dict:
        """Serialize context to JSON-compatible dict."""
        def serialize_value(v):
            if isinstance(v, (datetime, date)):
                return v.isoformat()
            if isinstance(v, Enum):
                return v.value
            if hasattr(v, '__dataclass_fields__'):
                return {k: serialize_value(getattr(v, k)) for k in v.__dataclass_fields__}
            if isinstance(v, list):
                return [serialize_value(i) for i in v]
            if isinstance(v, tuple):
                return list(v)
            return v

        return serialize_value(context)

    def _deserialize_context(self, data: dict) -> PatientContext:
        """Deserialize context from dict."""
        # This is a simplified deserializer - would need more robust implementation
        # For now, return a basic context

        context = PatientContext(
            generated=datetime.fromisoformat(data.get('generated', datetime.now().isoformat())),
            last_conversation=datetime.fromisoformat(data['last_conversation']) if data.get('last_conversation') else None,
            total_conversations=data.get('total_conversations', 0),
        )

        # Deserialize identity
        if data.get('identity'):
            id_data = data['identity']
            context.identity = PatientIdentity(
                patient_id=id_data['patient_id'],
                name=id_data['name'],
                preferred_name=id_data['preferred_name'],
                age=id_data.get('age'),
                location=id_data.get('location'),
                language=id_data.get('language', 'English'),
                timezone=id_data.get('timezone', 'UTC'),
            )

        # Deserialize medical
        if data.get('medical'):
            med_data = data['medical']
            context.medical = MedicalContext(
                surgery_type=med_data['surgery_type'],
                surgery_date=date.fromisoformat(med_data['surgery_date']),
                surgeon_hospital=med_data.get('surgeon_hospital'),
                ostomy_status=med_data.get('ostomy_status', 'none'),
                radiation=med_data.get('radiation', False),
                chemo=med_data.get('chemo', False),
            )

        # Add other deserializers as needed...

        return context
