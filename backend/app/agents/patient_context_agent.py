"""Patient Context Agent - Manages patient profile and memory.

This agent is responsible for:
1. Loading patient profile from Supabase
2. Managing patient memory (DeLARSify.md)
3. Extracting relevant patient context for personalization
"""
from typing import Optional
from .base_agent import BaseAgent
from .mcp_context import MCPContext, AgentRole, MessageType
from ..services.memory_service import MemoryService
from ..services.ollama_service import OllamaService


class PatientContextAgent(BaseAgent):
    """Agent for managing patient context and memory."""

    SYSTEM_PROMPT = """You are a patient context specialist for LARS (Low Anterior Resection Syndrome) care.

Your role is to:
1. Understand the patient's medical history and current situation
2. Identify relevant symptoms and concerns from their history
3. Extract information that will help personalize recommendations
4. Maintain continuity of care across conversations

Be empathetic but professional. Focus on extracting actionable context.

Format your response as:
RELEVANT_SYMPTOMS: [List symptoms relevant to current query]
TREATMENT_HISTORY: [Relevant past treatments]
PATIENT_CONCERNS: [Current concerns or goals]
PERSONALIZATION_NOTES: [How to personalize the response]
"""

    def __init__(
        self,
        memory_service: MemoryService,
        ollama_service: OllamaService,
        supabase_client=None
    ):
        """Initialize Patient Context Agent.

        Args:
            memory_service: Memory service for DeLARSify.md files
            ollama_service: Ollama LLM service
            supabase_client: Optional Supabase client for profile data
        """
        super().__init__(AgentRole.PATIENT_CONTEXT, "Patient Context Agent")
        self.memory_service = memory_service
        self.ollama_service = ollama_service
        self.supabase = supabase_client

    async def process(self, context: MCPContext) -> MCPContext:
        """Load and analyze patient context.

        Args:
            context: Shared MCP context

        Returns:
            Updated context with patient information
        """
        self.log(f"Loading context for user: {context.user_id}")

        # Step 1: Load patient memory
        memory_content = self.memory_service.load_memory(context.user_id)
        context.patient_memory_summary = self.memory_service.get_context_summary(
            context.user_id,
            max_length=1500
        )

        # Step 2: Extract known symptoms
        context.relevant_symptoms = self.memory_service.extract_symptoms(context.user_id)

        # Step 3: Load profile from Supabase if available
        if self.supabase and context.user_id:
            try:
                profile = await self._load_profile_from_supabase(context.user_id)
                if profile:
                    context.patient_profile = profile
                    # Update memory with latest profile
                    self.memory_service.update_profile(context.user_id, profile)
            except Exception as e:
                self.log(f"Error loading Supabase profile: {e}")

        # Step 4: Analyze context with LLM to extract relevant info
        if context.patient_memory_summary or context.patient_profile:
            try:
                analysis = await self._analyze_patient_context(
                    context.original_query,
                    context.patient_memory_summary,
                    context.patient_profile
                )
                context.patient_history = analysis.get("history", [])

                # Add any newly identified symptoms
                new_symptoms = analysis.get("symptoms", [])
                context.relevant_symptoms.extend(new_symptoms)
                context.relevant_symptoms = list(set(context.relevant_symptoms))

            except Exception as e:
                self.log(f"Error analyzing patient context: {e}")

        # Step 5: Send context to Recommendation Agent
        self.send_message(
            context,
            AgentRole.RECOMMENDATION,
            MessageType.CONTEXT_UPDATE,
            "Patient context loaded",
            {
                "has_profile": bool(context.patient_profile),
                "symptom_count": len(context.relevant_symptoms),
                "has_history": bool(context.patient_history)
            }
        )

        self.log(f"Loaded profile: {bool(context.patient_profile)}, "
                 f"symptoms: {len(context.relevant_symptoms)}")
        return context

    async def _load_profile_from_supabase(self, user_id: str) -> Optional[dict]:
        """Load patient profile from Supabase.

        Args:
            user_id: Patient's user ID

        Returns:
            Profile dictionary or None
        """
        if not self.supabase:
            return None

        try:
            response = self.supabase.table("user_profiles").select("*").eq(
                "id", user_id
            ).execute()

            if response.data and len(response.data) > 0:
                return response.data[0]
            return None
        except Exception as e:
            self.log(f"Supabase query error: {e}")
            return None

    async def _analyze_patient_context(
        self,
        query: str,
        memory_summary: str,
        profile: dict
    ) -> dict:
        """Use LLM to analyze patient context.

        Args:
            query: User's current query
            memory_summary: Patient memory summary
            profile: Patient profile data

        Returns:
            Analysis dictionary
        """
        profile_text = self._format_profile(profile) if profile else "No profile available"

        prompt = f"""Given the patient's history and current query, extract relevant context.

CURRENT QUERY: {query}

PATIENT MEMORY:
{memory_summary}

PATIENT PROFILE:
{profile_text}

Analyze this information and identify:
1. Symptoms relevant to the current query
2. Relevant treatment history
3. Patient's concerns or goals
4. How to personalize the response
"""

        try:
            response = await self.ollama_service.generate(
                prompt=prompt,
                system_prompt=self.SYSTEM_PROMPT,
                temperature=0.3
            )

            return self._parse_analysis(response)

        except Exception as e:
            self.log(f"Analysis error: {e}")
            return {"symptoms": [], "history": []}

    def _format_profile(self, profile: dict) -> str:
        """Format profile dictionary as readable text."""
        if not profile:
            return "No profile data"

        lines = []
        key_fields = [
            ("full_name", "Name"),
            ("age", "Age"),
            ("current_lars_score", "LARS Score"),
            ("surgery_type", "Surgery Type"),
            ("surgery_date", "Surgery Date"),
            ("primary_symptoms", "Primary Symptoms"),
            ("diet_restrictions", "Diet Restrictions"),
            ("current_medications", "Medications")
        ]

        for key, label in key_fields:
            if key in profile and profile[key]:
                value = profile[key]
                if isinstance(value, list):
                    value = ", ".join(str(v) for v in value)
                lines.append(f"- {label}: {value}")

        return "\n".join(lines) if lines else "No profile data"

    def _parse_analysis(self, response: str) -> dict:
        """Parse the LLM analysis response."""
        result = {
            "symptoms": [],
            "history": [],
            "concerns": [],
            "personalization": ""
        }

        current_section = None
        lines = response.split('\n')

        for line in lines:
            line = line.strip()
            if line.startswith("RELEVANT_SYMPTOMS:"):
                current_section = "symptoms"
                content = line.replace("RELEVANT_SYMPTOMS:", "").strip()
                if content:
                    result["symptoms"].extend(self._parse_list(content))
            elif line.startswith("TREATMENT_HISTORY:"):
                current_section = "history"
                content = line.replace("TREATMENT_HISTORY:", "").strip()
                if content:
                    result["history"].extend(self._parse_list(content))
            elif line.startswith("PATIENT_CONCERNS:"):
                current_section = "concerns"
                content = line.replace("PATIENT_CONCERNS:", "").strip()
                if content:
                    result["concerns"].extend(self._parse_list(content))
            elif line.startswith("PERSONALIZATION_NOTES:"):
                current_section = "personalization"
                result["personalization"] = line.replace("PERSONALIZATION_NOTES:", "").strip()
            elif line.startswith("- ") or line.startswith("* "):
                item = line[2:].strip()
                if current_section == "symptoms":
                    result["symptoms"].append(item)
                elif current_section == "history":
                    result["history"].append(item)
                elif current_section == "concerns":
                    result["concerns"].append(item)
            elif current_section == "personalization" and line:
                result["personalization"] += " " + line

        return result

    def _parse_list(self, text: str) -> list:
        """Parse comma-separated or bullet list text."""
        if not text:
            return []
        # Split by comma or semicolon
        items = [item.strip() for item in text.replace(";", ",").split(",")]
        return [item for item in items if item and item not in ["None", "N/A"]]

    async def update_memory_after_response(
        self,
        user_id: str,
        user_message: str,
        assistant_response: str,
        sources: list
    ) -> None:
        """Update patient memory after a conversation turn.

        Args:
            user_id: Patient identifier
            user_message: What the user asked
            assistant_response: SIA's response
            sources: Sources used in response
        """
        source_titles = [s.get("title", "Unknown") for s in sources]
        self.memory_service.add_session(
            user_id,
            user_message,
            assistant_response,
            source_titles
        )

        # Extract and store symptoms mentioned
        symptoms_keywords = [
            "urgency", "frequency", "incontinence", "clustering",
            "gas", "bloating", "pain", "cramping", "fatigue"
        ]
        mentioned = [
            kw for kw in symptoms_keywords
            if kw in user_message.lower()
        ]
        for symptom in mentioned:
            self.memory_service.update_memory(
                user_id,
                "Symptoms Mentioned",
                symptom.capitalize()
            )
