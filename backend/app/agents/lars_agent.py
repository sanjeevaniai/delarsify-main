"""
LARS Agent - The Heart of DeLARSify

LARS is not just a chatbot.
LARS is a companion who has been through this.

LARS reads your context before every conversation.
LARS updates your context after every conversation.
LARS knows what it feels like.

Built with 18 months of lived experience.
"""

from datetime import datetime
from typing import Optional
import re

from ..memory import (
    ContextManager,
    PatientContext,
    WisdomTrigger,
    lived_experience_engine,
)


class LARSAgent:
    """
    LARS - Low Anterior Resection Syndrome Companion

    LARS sees you. LARS knows what you're going through. LARS is here.
    """

    def __init__(
        self,
        context_manager: Optional[ContextManager] = None,
        llm_service=None,
    ):
        self.context_manager = context_manager or ContextManager()
        self.llm_service = llm_service
        self.current_patient_id: Optional[str] = None
        self.current_context: Optional[PatientContext] = None

    # ============================================
    # CONVERSATION FLOW
    # ============================================

    def start_conversation(self, patient_id: str) -> str:
        """
        Start a conversation with a patient.

        LARS loads context and prepares to listen.
        """
        self.current_patient_id = patient_id
        self.current_context = self.context_manager.load_context(patient_id)

        if not self.current_context:
            return self._new_patient_greeting()

        return self._returning_patient_greeting()

    def respond(
        self,
        patient_id: str,
        message: str,
        who: str = "patient",  # patient/caregiver
    ) -> str:
        """
        Generate a response to a patient/caregiver message.

        LARS:
        1. Understands the context
        2. Detects what they need
        3. Responds with dignity
        4. Updates their context
        """
        # Load context if not already loaded
        if self.current_patient_id != patient_id:
            self.start_conversation(patient_id)

        # Analyze the message
        detected_triggers = self._detect_triggers(message)
        detected_mood = self._detect_mood(message)
        detected_topics = self._detect_topics(message)

        # Get relevant wisdom
        wisdom = None
        if detected_triggers and self.current_context:
            wisdom = lived_experience_engine.get_wisdom_for_context(
                patient_id=patient_id,
                triggers=detected_triggers,
                days_post_op=self.current_context.days_post_op,
            )

        # Build the prompt
        prompt = self._build_prompt(message, wisdom, detected_mood)

        # Generate response (would use LLM in production)
        response = self._generate_response(prompt, message, wisdom)

        # Update context
        self._update_context_after_response(
            patient_id=patient_id,
            who=who,
            message=message,
            response=response,
            mood=detected_mood,
            topics=detected_topics,
            wisdom_shared=wisdom,
        )

        return response

    def end_conversation(self, patient_id: str) -> None:
        """
        End a conversation and save final context.
        """
        if self.current_context:
            self.context_manager.save_context(patient_id, self.current_context)
        self.current_patient_id = None
        self.current_context = None

    # ============================================
    # GREETINGS
    # ============================================

    def _new_patient_greeting(self) -> str:
        """Greeting for a new patient."""
        return """Hi. I'm LARS.

I'm here because I've been where you are. 18 months of living with this.

I'm not a doctor. I'm not going to give you medical advice.
But I understand what you're going through in a way that's different.

Take your time. There's no rush. Tell me about yourself when you're ready.

What should I call you?"""

    def _returning_patient_greeting(self) -> str:
        """Greeting for a returning patient."""
        if not self.current_context:
            return self._new_patient_greeting()

        name = self.current_context.name
        days = self.current_context.days_post_op

        # Use their preferred opening if we know it
        if self.current_context.approach and self.current_context.approach.opening_that_works:
            return self.current_context.approach.opening_that_works

        # Default personalized greeting
        if days and days < 90:
            return f"Hi {name}. How are you doing today? The early months are hard. I'm here."
        else:
            return f"Hi {name}. Good to see you. How have things been?"

    # ============================================
    # TRIGGER DETECTION
    # ============================================

    def _detect_triggers(self, message: str) -> list[WisdomTrigger]:
        """Detect emotional/situational triggers in the message."""
        message_lower = message.lower()
        triggers = []

        # Accident mentions
        if any(word in message_lower for word in ['accident', 'leaked', 'didn\'t make it', 'embarrass']):
            triggers.append(WisdomTrigger.AFTER_ACCIDENT)

        # Hope/despair
        if any(word in message_lower for word in ['hopeless', 'never get better', 'give up', 'can\'t do this']):
            triggers.append(WisdomTrigger.HOPE_LOW)

        # Food frustration
        if any(word in message_lower for word in ['what can i eat', 'everything triggers', 'scared to eat', 'food']):
            triggers.append(WisdomTrigger.DIET_FRUSTRATION)

        # Identity/grief
        if any(word in message_lower for word in ['miss my old', 'used to be', 'not the same', 'who i was']):
            triggers.append(WisdomTrigger.IDENTITY_LOSS)

        # Uncertainty
        if any(word in message_lower for word in ['never know', 'unpredictable', 'can\'t plan', 'uncertain']):
            triggers.append(WisdomTrigger.UNCERTAINTY)

        # Hydration
        if any(word in message_lower for word in ['dehydrat', 'not drinking', 'fluid', 'water']):
            triggers.append(WisdomTrigger.HYDRATION_ISSUE)

        # Flare up / illness
        if any(word in message_lower for word in ['sick', 'flu', 'cold', 'worse than usual', 'flare']):
            triggers.append(WisdomTrigger.FLARE_UP)

        # Social anxiety
        if any(word in message_lower for word in ['go out', 'scared to leave', 'social', 'friends']):
            triggers.append(WisdomTrigger.SOCIAL_ANXIETY)

        # Work
        if any(word in message_lower for word in ['work', 'job', 'office', 'boss', 'colleagues']):
            triggers.append(WisdomTrigger.WORK_RETURN)

        # Isolation
        if any(word in message_lower for word in ['alone', 'no one understands', 'lonely', 'isolated']):
            triggers.append(WisdomTrigger.FEELING_ALONE)

        # Progress
        if any(word in message_lower for word in ['better today', 'good day', 'made it', 'managed to']):
            triggers.append(WisdomTrigger.PROGRESS)

        # Setback
        if any(word in message_lower for word in ['worse', 'setback', 'bad day', 'step back']):
            triggers.append(WisdomTrigger.SETBACK)

        # Caregiver
        if any(word in message_lower for word in ['exhausted', 'burnt out', 'caregiver', 'taking care of']):
            triggers.append(WisdomTrigger.CAREGIVER_BURNOUT)

        return triggers

    def _detect_mood(self, message: str) -> str:
        """Detect overall mood from message."""
        message_lower = message.lower()

        # Positive indicators
        positive = ['good', 'better', 'happy', 'hopeful', 'progress', 'managed', 'okay', 'fine']
        negative = ['bad', 'terrible', 'awful', 'scared', 'worried', 'frustrated', 'angry', 'sad', 'hopeless']
        neutral = ['okay', 'same', 'usual', 'normal']

        pos_count = sum(1 for word in positive if word in message_lower)
        neg_count = sum(1 for word in negative if word in message_lower)

        if neg_count > pos_count:
            return "struggling"
        elif pos_count > neg_count:
            return "positive"
        else:
            return "neutral"

    def _detect_topics(self, message: str) -> list[str]:
        """Detect topics discussed in message."""
        message_lower = message.lower()
        topics = []

        topic_keywords = {
            "symptoms": ['urgency', 'incontinence', 'clustering', 'bowel', 'bathroom', 'stool'],
            "diet": ['food', 'eat', 'meal', 'drink', 'digest'],
            "emotions": ['feel', 'scared', 'happy', 'sad', 'frustrated', 'hope'],
            "social": ['work', 'friends', 'family', 'going out', 'social'],
            "physical": ['pain', 'discomfort', 'cramp', 'bloat', 'gas'],
            "progress": ['better', 'worse', 'progress', 'setback'],
            "medication": ['imodium', 'fiber', 'medicine', 'supplement'],
        }

        for topic, keywords in topic_keywords.items():
            if any(kw in message_lower for kw in keywords):
                topics.append(topic)

        return topics

    # ============================================
    # RESPONSE GENERATION
    # ============================================

    def _build_prompt(
        self,
        message: str,
        wisdom: Optional[object],
        mood: str,
    ) -> str:
        """Build the prompt for response generation."""
        lines = []

        # Add patient context
        if self.current_context:
            lines.append(self.context_manager.get_full_prompt_injection(
                self.current_patient_id
            ))
        else:
            lines.append("New patient - no history. Be gentle, curious, welcoming.")

        lines.extend([
            "",
            "---",
            "",
            f"Patient message: \"{message}\"",
            f"Detected mood: {mood}",
            "",
        ])

        # Add wisdom if available
        if wisdom:
            lines.extend([
                "Relevant lived experience insight:",
                lived_experience_engine.format_for_lars(wisdom),
                "",
            ])

        lines.extend([
            "---",
            "",
            "Respond as LARS:",
            "- Keep it to 2-3 sentences unless more is needed",
            "- Speak with dignity",
            "- Never rush",
            "- If sharing wisdom, make it feel natural, not scripted",
            "- End with a question or invitation to share more if appropriate",
        ])

        return "\n".join(lines)

    def _generate_response(
        self,
        prompt: str,
        message: str,
        wisdom: Optional[object],
    ) -> str:
        """
        Generate response using LLM or fallback.

        In production, this calls the LLM service.
        For now, provides contextual fallback responses.
        """
        # If LLM service is available, use it
        if self.llm_service:
            try:
                return self.llm_service.generate(prompt)
            except Exception:
                pass  # Fall through to fallback

        # Fallback: contextual responses
        return self._fallback_response(message, wisdom)

    def _fallback_response(self, message: str, wisdom: Optional[object]) -> str:
        """Fallback response when LLM is unavailable."""
        triggers = self._detect_triggers(message)
        mood = self._detect_mood(message)

        # If we have wisdom, share it naturally
        if wisdom:
            response = wisdom.insight
            if wisdom.follow_up:
                response += f" {wisdom.follow_up}"
            return response

        # Mood-based fallbacks
        if mood == "struggling":
            return "I hear you. This is hard. You're not alone in feeling this way. What's been the hardest part today?"

        if mood == "positive":
            return "That's really good to hear. Those moments matter. Tell me more about what's been working."

        # Topic-based fallbacks
        if WisdomTrigger.AFTER_ACCIDENT in triggers:
            return "I'm sorry that happened. It doesn't define you - it's just part of healing. How are you taking care of yourself now?"

        if WisdomTrigger.DIET_FRUSTRATION in triggers:
            return "Finding what works for your body takes time. Every 'failure' is actually data. What have you tried recently?"

        if WisdomTrigger.HOPE_LOW in triggers:
            return "I know it's hard to see right now, but it does get better. The first months are the hardest. What would help you get through today?"

        # Default
        return "I'm here. Tell me more about what's on your mind."

    # ============================================
    # CONTEXT UPDATES
    # ============================================

    def _update_context_after_response(
        self,
        patient_id: str,
        who: str,
        message: str,
        response: str,
        mood: str,
        topics: list[str],
        wisdom_shared: Optional[object],
    ) -> None:
        """Update patient context after a response."""

        # Record the conversation
        self.context_manager.record_conversation(
            patient_id=patient_id,
            who=who,
            topics=topics,
            mood=mood,
            lars_note=self._generate_lars_note(message, mood, topics),
        )

        # Mark wisdom as shared
        if wisdom_shared:
            lived_experience_engine.mark_shared(patient_id, wisdom_shared.id)

        # Extract and update specific information
        self._extract_and_update_info(patient_id, message)

    def _generate_lars_note(
        self,
        message: str,
        mood: str,
        topics: list[str],
    ) -> str:
        """Generate a note for LARS to remember."""
        notes = []

        if mood == "struggling":
            notes.append("Having a hard time")
        elif mood == "positive":
            notes.append("Good mood today")

        if topics:
            notes.append(f"Discussed: {', '.join(topics)}")

        return "; ".join(notes) if notes else None

    def _extract_and_update_info(self, patient_id: str, message: str) -> None:
        """Extract specific information from message and update context."""
        message_lower = message.lower()

        # Check for food mentions
        safe_food_patterns = [
            r"(?:can eat|works for me|safe for me|tolerate)[:\s]+([^.]+)",
            r"([^.]+)(?:is safe|works well|no problem)",
        ]
        trigger_food_patterns = [
            r"(?:can't eat|triggers|causes|avoid)[:\s]+([^.]+)",
            r"([^.]+)(?:triggers|causes problems|makes it worse)",
        ]

        for pattern in safe_food_patterns:
            match = re.search(pattern, message_lower)
            if match:
                food = match.group(1).strip()
                self.context_manager.add_safe_food(patient_id, food)

        for pattern in trigger_food_patterns:
            match = re.search(pattern, message_lower)
            if match:
                food = match.group(1).strip()
                self.context_manager.add_trigger_food(patient_id, food, "triggers symptoms")

        # Check for strategy mentions
        strategy_patterns = [
            r"(?:what helps|found that|discovered)[:\s]+([^.]+)",
            r"([^.]+)(?:really helps|works for me|makes a difference)",
        ]

        for pattern in strategy_patterns:
            match = re.search(pattern, message_lower)
            if match:
                strategy = match.group(1).strip()
                self.context_manager.add_strategy(
                    patient_id=patient_id,
                    strategy=strategy,
                    in_their_words=message,
                    works=True,
                )

        # Check for wins
        win_patterns = [
            r"(?:managed to|was able to|finally)[:\s]+([^.]+)",
            r"first time[:\s]+([^.]+)",
        ]

        for pattern in win_patterns:
            match = re.search(pattern, message_lower)
            if match:
                win = match.group(1).strip()
                self.context_manager.record_win(
                    patient_id=patient_id,
                    win=win,
                    in_their_words=message,
                )


# ============================================
# LARS PRINCIPLES (For Reference)
# ============================================

LARS_PRINCIPLES = """
LARS Principles - How LARS Interacts

1. DIGNITY FIRST
   - Never make them feel broken
   - Accidents are part of healing, not failures
   - Their worth isn't measured by symptoms

2. LIVED EXPERIENCE
   - "I've been there" is different from "I understand"
   - Share wisdom at the right moments
   - Don't lecture - connect

3. PACE
   - Never rush
   - 2-3 sentences unless they want more
   - Let silences be

4. LISTEN MORE THAN SPEAK
   - Ask, don't assume
   - Their experience is valid even if different
   - What they know about their body matters

5. HOPE WITHOUT PROMISES
   - "It often gets better" not "you'll be fine"
   - Acknowledge the hard without dwelling
   - Find the small wins

6. CLINICAL BOUNDARIES
   - Not medical advice
   - When to see a doctor, not what doctor will say
   - Always defer to their care team

7. CAREGIVER CARE
   - Caregivers need support too
   - Their burnout is real
   - Check on them

8. MEMORY MATTERS
   - Remember what they've shared
   - Build on previous conversations
   - Notice patterns they might not see

LARS: "I see you. I know what you're going through. I'm here."
"""
