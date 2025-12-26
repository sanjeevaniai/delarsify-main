"""Patient memory service using DeLARSify.md files.

This service manages persistent patient context stored in markdown files.
Each patient has their own DeLARSify_{user_id}.md file that maintains
conversation history, symptoms, preferences, and treatment progress.
"""
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional


class MemoryService:
    """Manages patient memory using markdown files."""

    def __init__(self, memory_directory: str = "./data/memories"):
        """Initialize memory service.

        Args:
            memory_directory: Directory to store patient memory files
        """
        self.memory_directory = Path(memory_directory)
        self.memory_directory.mkdir(parents=True, exist_ok=True)

    def _get_memory_path(self, user_id: str) -> Path:
        """Get the path to a patient's memory file."""
        return self.memory_directory / f"DeLARSify_{user_id}.md"

    def _create_initial_memory(self, user_id: str, profile: Optional[dict] = None) -> str:
        """Create initial memory file content."""
        now = datetime.now().isoformat()

        content = f"""# DeLARSify Patient Memory
## Patient ID: {user_id}
## Created: {now}
## Last Updated: {now}

---

## Patient Profile
"""
        if profile:
            content += f"""
- **Name**: {profile.get('full_name', 'Unknown')}
- **Age**: {profile.get('age', 'Unknown')}
- **LARS Score**: {profile.get('current_lars_score', 'Not assessed')}
- **Primary Symptoms**: {', '.join(profile.get('primary_symptoms', ['Not specified']))}
- **Surgery Date**: {profile.get('surgery_date', 'Unknown')}
- **Surgery Type**: {profile.get('surgery_type', 'Unknown')}
"""
        else:
            content += "\n*Profile not yet loaded*\n"

        content += """
---

## Conversation Summary

*No conversations yet*

---

## Key Information Learned

### Symptoms Mentioned
- *None recorded*

### Treatments Discussed
- *None recorded*

### Dietary Preferences
- *None recorded*

### Concerns & Goals
- *None recorded*

---

## Session History

"""
        return content

    def load_memory(self, user_id: str) -> str:
        """Load patient memory from file.

        Args:
            user_id: Patient identifier

        Returns:
            Memory content as string
        """
        memory_path = self._get_memory_path(user_id)

        if memory_path.exists():
            return memory_path.read_text()
        else:
            # Create new memory file
            content = self._create_initial_memory(user_id)
            self.save_memory(user_id, content)
            return content

    def save_memory(self, user_id: str, content: str) -> None:
        """Save patient memory to file.

        Args:
            user_id: Patient identifier
            content: Memory content to save
        """
        memory_path = self._get_memory_path(user_id)
        memory_path.write_text(content)

    def update_memory(
        self,
        user_id: str,
        section: str,
        content: str,
        append: bool = True
    ) -> None:
        """Update a specific section of patient memory.

        Args:
            user_id: Patient identifier
            section: Section header to update (e.g., "Symptoms Mentioned")
            content: Content to add/replace
            append: If True, append to section; if False, replace
        """
        memory = self.load_memory(user_id)
        lines = memory.split('\n')

        # Find section
        section_start = -1
        section_end = len(lines)

        for i, line in enumerate(lines):
            if section in line:
                section_start = i + 1
            elif section_start > 0 and line.startswith('### ') and i > section_start:
                section_end = i
                break

        if section_start > 0:
            if append:
                # Insert new content
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                new_line = f"- [{timestamp}] {content}"
                lines.insert(section_start + 1, new_line)
            else:
                # Replace section content
                lines = lines[:section_start + 1] + [content] + lines[section_end:]

        # Update last updated timestamp
        for i, line in enumerate(lines):
            if line.startswith("## Last Updated:"):
                lines[i] = f"## Last Updated: {datetime.now().isoformat()}"
                break

        self.save_memory(user_id, '\n'.join(lines))

    def add_session(
        self,
        user_id: str,
        user_message: str,
        assistant_response: str,
        sources_used: list[str] = None
    ) -> None:
        """Add a conversation session to memory.

        Args:
            user_id: Patient identifier
            user_message: User's message
            assistant_response: SIA's response
            sources_used: List of source titles used
        """
        memory = self.load_memory(user_id)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        session_entry = f"""
### Session: {timestamp}

**User**: {user_message[:200]}{'...' if len(user_message) > 200 else ''}

**SIA**: {assistant_response[:300]}{'...' if len(assistant_response) > 300 else ''}

**Sources**: {', '.join(sources_used) if sources_used else 'None'}

---
"""
        # Append to Session History section
        session_marker = "## Session History"
        if session_marker in memory:
            memory = memory.replace(
                session_marker + "\n",
                session_marker + "\n" + session_entry
            )

        # Update last updated
        lines = memory.split('\n')
        for i, line in enumerate(lines):
            if line.startswith("## Last Updated:"):
                lines[i] = f"## Last Updated: {datetime.now().isoformat()}"
                break

        self.save_memory(user_id, '\n'.join(lines))

    def update_profile(self, user_id: str, profile: dict) -> None:
        """Update patient profile section.

        Args:
            user_id: Patient identifier
            profile: Profile data dictionary
        """
        memory = self.load_memory(user_id)

        profile_section = f"""
- **Name**: {profile.get('full_name', 'Unknown')}
- **Age**: {profile.get('age', 'Unknown')}
- **LARS Score**: {profile.get('current_lars_score', 'Not assessed')}
- **Primary Symptoms**: {', '.join(profile.get('primary_symptoms', ['Not specified']))}
- **Surgery Date**: {profile.get('surgery_date', 'Unknown')}
- **Surgery Type**: {profile.get('surgery_type', 'Unknown')}
- **Diet Restrictions**: {', '.join(profile.get('diet_restrictions', ['None']))}
- **Medications**: {', '.join(profile.get('current_medications', ['None']))}
"""
        # Replace profile section
        start_marker = "## Patient Profile"
        end_marker = "---"

        start_idx = memory.find(start_marker)
        if start_idx > 0:
            end_idx = memory.find(end_marker, start_idx + len(start_marker))
            if end_idx > 0:
                memory = (
                    memory[:start_idx + len(start_marker)] +
                    "\n" + profile_section + "\n" +
                    memory[end_idx:]
                )

        self.save_memory(user_id, memory)

    def get_context_summary(self, user_id: str, max_length: int = 2000) -> str:
        """Get a condensed context summary for the LLM.

        Args:
            user_id: Patient identifier
            max_length: Maximum length of summary

        Returns:
            Condensed context string
        """
        memory = self.load_memory(user_id)

        # Extract key sections for context
        sections_to_include = [
            "## Patient Profile",
            "### Symptoms Mentioned",
            "### Treatments Discussed",
            "### Concerns & Goals"
        ]

        context_parts = []
        lines = memory.split('\n')

        for section in sections_to_include:
            for i, line in enumerate(lines):
                if section in line:
                    # Get next few lines until next section
                    section_content = [line]
                    for j in range(i + 1, min(i + 10, len(lines))):
                        if lines[j].startswith('#'):
                            break
                        section_content.append(lines[j])
                    context_parts.append('\n'.join(section_content))
                    break

        context = '\n\n'.join(context_parts)

        if len(context) > max_length:
            context = context[:max_length] + "..."

        return context

    def extract_symptoms(self, user_id: str) -> list[str]:
        """Extract mentioned symptoms from memory.

        Returns:
            List of symptom strings
        """
        memory = self.load_memory(user_id)
        symptoms = []

        # Find symptoms section
        in_symptoms = False
        for line in memory.split('\n'):
            if "### Symptoms Mentioned" in line:
                in_symptoms = True
                continue
            if in_symptoms:
                if line.startswith('### '):
                    break
                if line.strip().startswith('- ') and '*None' not in line:
                    # Extract symptom text after timestamp
                    symptom = line.strip('- ')
                    if ']' in symptom:
                        symptom = symptom.split(']')[1].strip()
                    symptoms.append(symptom)

        return symptoms

    def list_patients(self) -> list[str]:
        """List all patient IDs with memory files.

        Returns:
            List of patient IDs
        """
        files = self.memory_directory.glob("DeLARSify_*.md")
        return [f.stem.replace("DeLARSify_", "") for f in files]
