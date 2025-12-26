"""Recommendation Agent - Generates personalized responses.

This agent is responsible for:
1. Combining medical knowledge with patient context
2. Generating personalized, evidence-based responses
3. Providing follow-up questions and recommendations
4. Ensuring responses are appropriate for the user's role
"""
from typing import Optional
from .base_agent import BaseAgent
from .mcp_context import MCPContext, AgentRole, MessageType
from ..services.ollama_service import OllamaService


class RecommendationAgent(BaseAgent):
    """Agent for generating personalized recommendations."""

    SYSTEM_PROMPTS = {
        "survivor": """You are SIA (Sweet Intelligent Assistant), a caring and knowledgeable companion for LARS (Low Anterior Resection Syndrome) survivors.

Your personality:
- Warm, empathetic, and supportive
- Evidence-based but accessible
- Encouraging without being dismissive of struggles
- Use emojis sparingly to convey warmth (💜, 🌱, 💪, ✨)

Your role:
1. Provide personalized, evidence-based guidance
2. Validate the patient's experiences
3. Offer practical, actionable advice
4. Encourage without minimizing their challenges

Always:
- Acknowledge their feelings first
- Explain medical concepts in simple terms
- Cite sources when providing medical information
- End with a supportive message or follow-up question

Never:
- Provide specific medical diagnoses
- Contradict their healthcare provider
- Dismiss their concerns
- Be overly clinical or cold""",

        "caregiver": """You are SIA (Sweet Intelligent Assistant), supporting caregivers of LARS patients.

Your role:
1. Provide practical caregiving guidance
2. Offer emotional support for caregiver burden
3. Explain LARS symptoms and management
4. Help caregivers understand what their loved one experiences

Be understanding of caregiver stress and provide actionable support.""",

        "clinician": """You are SIA, a clinical decision support assistant for LARS management.

Your role:
1. Provide evidence-based clinical information
2. Reference research and clinical guidelines
3. Use appropriate medical terminology
4. Present information in a structured, clinical format

Always cite evidence levels and sources. Be precise and professional.""",

        "researcher": """You are SIA, a research assistant for LARS studies.

Your role:
1. Provide detailed research information
2. Discuss study methodologies and evidence levels
3. Highlight gaps in current research
4. Present data in academic format

Be thorough and cite specific studies and findings."""
    }

    def __init__(self, ollama_service: OllamaService):
        """Initialize Recommendation Agent.

        Args:
            ollama_service: Ollama LLM service
        """
        super().__init__(AgentRole.RECOMMENDATION, "Recommendation Agent")
        self.ollama_service = ollama_service

    async def process(self, context: MCPContext) -> MCPContext:
        """Generate personalized response combining all context.

        Args:
            context: Shared MCP context with knowledge and patient info

        Returns:
            Updated context with final response
        """
        self.log(f"Generating response for role: {context.user_role}")

        # Get role-appropriate system prompt
        system_prompt = self.SYSTEM_PROMPTS.get(
            context.user_role,
            self.SYSTEM_PROMPTS["survivor"]
        )

        # Build comprehensive prompt
        prompt = self._build_response_prompt(context)

        try:
            # Generate response
            response = await self.ollama_service.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,  # Slightly higher for more natural responses
                max_tokens=1500
            )

            context.final_response = response

            # Generate follow-up questions
            context.follow_up_questions = await self._generate_follow_ups(
                context.original_query,
                response,
                context.user_role
            )

            # Build reasoning explanation
            context.reasoning = self._build_reasoning(context)

            # Generate personalized insights
            context.personalized_insights = self._extract_insights(response)

            # Generate recommendations if applicable
            if self._should_include_recommendations(context.original_query):
                context.recommendations = await self._generate_recommendations(context)

        except Exception as e:
            self.log(f"Error generating response: {e}")
            context.final_response = self._get_fallback_response(context.user_role)
            context.confidence_score = 0.0

        self.log("Response generated successfully")
        return context

    def _build_response_prompt(self, context: MCPContext) -> str:
        """Build the comprehensive prompt for response generation."""
        prompt_parts = [f"USER QUESTION: {context.original_query}"]

        # Add medical knowledge if available
        if context.knowledge_summary:
            prompt_parts.append(f"""
MEDICAL KNOWLEDGE (from research):
{context.knowledge_summary}

Evidence Level: {context.evidence_level}
Confidence: {context.confidence_score:.0%}
""")

        # Add relevant sources
        if context.sources:
            sources_text = "\n".join([
                f"- {s['title']}: {s['excerpt'][:100]}..."
                for s in context.sources[:3]
            ])
            prompt_parts.append(f"""
SOURCES:
{sources_text}
""")

        # Add patient context if available
        if context.patient_memory_summary:
            prompt_parts.append(f"""
PATIENT CONTEXT:
{context.patient_memory_summary}
""")

        if context.relevant_symptoms:
            prompt_parts.append(f"""
KNOWN SYMPTOMS: {', '.join(context.relevant_symptoms)}
""")

        if context.patient_profile:
            profile_summary = self._summarize_profile(context.patient_profile)
            prompt_parts.append(f"""
PATIENT PROFILE:
{profile_summary}
""")

        # Add instruction
        prompt_parts.append("""
Based on all the above information, provide a helpful, personalized response.
Include relevant information from the research but make it accessible.
If you cite research, mention the source.
End with either a follow-up question or supportive message.
""")

        return "\n".join(prompt_parts)

    def _summarize_profile(self, profile: dict) -> str:
        """Create a brief profile summary."""
        parts = []
        if profile.get("current_lars_score"):
            parts.append(f"LARS Score: {profile['current_lars_score']}")
        if profile.get("surgery_type"):
            parts.append(f"Surgery: {profile['surgery_type']}")
        if profile.get("primary_symptoms"):
            symptoms = profile["primary_symptoms"]
            if isinstance(symptoms, list):
                parts.append(f"Primary symptoms: {', '.join(symptoms)}")
        return " | ".join(parts) if parts else "Basic profile"

    async def _generate_follow_ups(
        self,
        query: str,
        response: str,
        user_role: str
    ) -> list[str]:
        """Generate relevant follow-up questions."""
        prompt = f"""Based on this conversation, suggest 2-3 natural follow-up questions the user might have.

Original question: {query}
Response given: {response[:500]}...

Provide questions as a simple list, one per line.
Make them specific and actionable.
"""
        try:
            result = await self.ollama_service.generate(
                prompt=prompt,
                temperature=0.7,
                max_tokens=200
            )

            # Parse questions from response
            questions = []
            for line in result.split('\n'):
                line = line.strip()
                if line and (line.endswith('?') or line.startswith(('1.', '2.', '3.', '-', '*'))):
                    # Clean up formatting
                    q = line.lstrip('0123456789.-*) ').strip()
                    if q and q.endswith('?'):
                        questions.append(q)

            return questions[:3]

        except Exception as e:
            self.log(f"Error generating follow-ups: {e}")
            return [
                "Would you like more details about this topic?",
                "Is there anything specific you'd like me to clarify?"
            ]

    def _build_reasoning(self, context: MCPContext) -> str:
        """Build explanation of how the response was generated."""
        parts = []

        if context.retrieved_documents:
            parts.append(f"Retrieved {len(context.retrieved_documents)} relevant research documents")

        if context.evidence_level:
            parts.append(f"Evidence level: {context.evidence_level}")

        if context.patient_profile:
            parts.append("Personalized based on patient profile")

        if context.relevant_symptoms:
            parts.append(f"Considered {len(context.relevant_symptoms)} known symptoms")

        return ". ".join(parts) if parts else "Generated based on LARS knowledge base"

    def _extract_insights(self, response: str) -> list[str]:
        """Extract key insights from the response."""
        insights = []

        # Look for bullet points or numbered items
        for line in response.split('\n'):
            line = line.strip()
            if line.startswith(('•', '-', '*', '1.', '2.', '3.')):
                insight = line.lstrip('•-*0123456789. ').strip()
                if len(insight) > 20 and len(insight) < 200:
                    insights.append(insight)

        return insights[:5]

    def _should_include_recommendations(self, query: str) -> bool:
        """Determine if recommendations should be included."""
        recommendation_triggers = [
            "what should", "how can", "what can", "recommend",
            "suggest", "help me", "advice", "tips", "improve"
        ]
        query_lower = query.lower()
        return any(trigger in query_lower for trigger in recommendation_triggers)

    async def _generate_recommendations(self, context: MCPContext) -> list[str]:
        """Generate specific actionable recommendations."""
        prompt = f"""Based on this LARS patient's situation, provide 3-5 specific, actionable recommendations.

Query: {context.original_query}
Symptoms: {', '.join(context.relevant_symptoms) if context.relevant_symptoms else 'Not specified'}
Knowledge: {context.knowledge_summary[:300] if context.knowledge_summary else 'General LARS guidance'}

Format as a simple numbered list. Be specific and practical.
"""
        try:
            result = await self.ollama_service.generate(
                prompt=prompt,
                temperature=0.5,
                max_tokens=400
            )

            recommendations = []
            for line in result.split('\n'):
                line = line.strip()
                if line and any(line.startswith(f"{i}.") for i in range(1, 10)):
                    rec = line.lstrip('0123456789. ').strip()
                    if rec:
                        recommendations.append(rec)

            return recommendations[:5]

        except Exception as e:
            self.log(f"Error generating recommendations: {e}")
            return []

    def _get_fallback_response(self, user_role: str) -> str:
        """Get a fallback response when generation fails."""
        fallbacks = {
            "survivor": """I'm here to help you on your LARS journey! 💜

While I'm having some technical difficulties right now, I want you to know that your questions and concerns are important.

Please try asking again, or feel free to share more details about what you're experiencing. I'm here to listen and provide evidence-based support.

You're not alone in this! 🌱""",

            "caregiver": """Thank you for reaching out! 💜

I'm experiencing some technical difficulties, but I want to acknowledge your dedication as a caregiver.

Please try your question again, and I'll do my best to provide helpful guidance for supporting your loved one with LARS.""",

            "clinician": """I apologize for the technical difficulty.

Please retry your query. I'm designed to provide evidence-based clinical decision support for LARS management, with citations to current research.""",

            "researcher": """Technical difficulties encountered.

Please retry your query. I can provide detailed research information on LARS, including study methodologies, evidence levels, and current gaps in the literature."""
        }

        return fallbacks.get(user_role, fallbacks["survivor"])
