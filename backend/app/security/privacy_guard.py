"""Privacy Guard - Data protection and minimization.

Implements privacy-preserving measures:
- PII/PHI detection and redaction
- Data minimization
- Consent tracking
- Right to be forgotten
"""
import re
from typing import Optional
from datetime import datetime


class PrivacyGuard:
    """Privacy protection service for PHI/PII handling."""

    # Patterns for detecting sensitive information
    PII_PATTERNS = {
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "phone": r'\b(\+?1?[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b',
        "ssn": r'\b\d{3}[-]?\d{2}[-]?\d{4}\b',
        "credit_card": r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        "date_of_birth": r'\b(0[1-9]|1[0-2])[-/](0[1-9]|[12]\d|3[01])[-/](19|20)\d{2}\b',
        "address": r'\b\d+\s+[A-Za-z]+\s+(Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)\b',
        "medical_record": r'\bMRN[:\s]?\d+\b',
    }

    # HIPAA PHI identifiers (18 identifiers)
    PHI_CATEGORIES = [
        "names", "geographic_data", "dates", "phone_numbers", "fax_numbers",
        "email_addresses", "ssn", "medical_record_numbers", "health_plan_numbers",
        "account_numbers", "certificate_numbers", "vehicle_identifiers",
        "device_identifiers", "urls", "ip_addresses", "biometric_identifiers",
        "photos", "any_unique_identifier"
    ]

    def __init__(self, strict_mode: bool = True):
        """Initialize privacy guard.

        Args:
            strict_mode: If True, apply stricter privacy rules
        """
        self.strict_mode = strict_mode
        self.compiled_patterns = {
            name: re.compile(pattern, re.IGNORECASE)
            for name, pattern in self.PII_PATTERNS.items()
        }

    def detect_pii(self, text: str) -> list[dict]:
        """Detect PII in text.

        Args:
            text: Text to scan

        Returns:
            List of detected PII with type and location
        """
        detections = []

        for pii_type, pattern in self.compiled_patterns.items():
            for match in pattern.finditer(text):
                detections.append({
                    "type": pii_type,
                    "start": match.start(),
                    "end": match.end(),
                    "text_length": len(match.group())
                })

        return detections

    def redact_pii(self, text: str, replacement: str = "[REDACTED]") -> tuple[str, int]:
        """Redact PII from text.

        Args:
            text: Text to redact
            replacement: Replacement string

        Returns:
            Tuple of (redacted text, count of redactions)
        """
        redacted = text
        count = 0

        for pii_type, pattern in self.compiled_patterns.items():
            matches = pattern.findall(redacted)
            count += len(matches)
            redacted = pattern.sub(f"{replacement}", redacted)

        return redacted, count

    def sanitize_for_logging(self, data: dict) -> dict:
        """Sanitize data dictionary for safe logging.

        Args:
            data: Data to sanitize

        Returns:
            Sanitized copy of data
        """
        sensitive_keys = [
            "password", "token", "secret", "api_key", "ssn",
            "credit_card", "phone", "email", "address", "dob",
            "date_of_birth", "medical_record", "mrn"
        ]

        def sanitize_value(key: str, value) -> any:
            key_lower = key.lower()

            # Check if key is sensitive
            for sensitive in sensitive_keys:
                if sensitive in key_lower:
                    if isinstance(value, str):
                        return f"[REDACTED:{len(value)} chars]"
                    return "[REDACTED]"

            # Recursively sanitize nested structures
            if isinstance(value, dict):
                return {k: sanitize_value(k, v) for k, v in value.items()}
            elif isinstance(value, list):
                return [sanitize_value(key, v) for v in value]
            elif isinstance(value, str):
                # Check for PII patterns in string values
                _, count = self.redact_pii(value)
                if count > 0:
                    return f"[CONTAINS_PII:{count} items]"

            return value

        return {k: sanitize_value(k, v) for k, v in data.items()}

    def minimize_data(self, profile: dict, purpose: str) -> dict:
        """Apply data minimization based on purpose.

        Args:
            profile: Full user profile
            purpose: Purpose of data access (chat, research, clinical)

        Returns:
            Minimized profile with only necessary data
        """
        purpose_fields = {
            "chat": [
                "current_lars_score", "primary_symptoms", "surgery_type",
                "surgery_date", "diet_restrictions"
            ],
            "research": [
                "age_range", "gender", "surgery_type", "current_lars_score",
                "primary_symptoms", "quality_of_life_score"
                # Note: No identifying information
            ],
            "clinical": [
                "full_name", "age", "gender", "surgery_type", "surgery_date",
                "current_lars_score", "primary_symptoms", "current_medications",
                "colorectal_cancer_stage", "chemo_regimen", "radiation_type"
            ],
            "caregiver": [
                "first_name", "current_lars_score", "primary_symptoms",
                "diet_restrictions", "current_medications"
            ]
        }

        allowed_fields = purpose_fields.get(purpose, purpose_fields["chat"])

        return {k: v for k, v in profile.items() if k in allowed_fields}

    def anonymize_for_research(self, profile: dict) -> dict:
        """Anonymize profile data for research purposes.

        Args:
            profile: User profile

        Returns:
            Anonymized profile suitable for research
        """
        anonymized = {}

        # Age -> Age range
        if "age" in profile:
            age = profile["age"]
            if age < 30:
                anonymized["age_range"] = "under_30"
            elif age < 50:
                anonymized["age_range"] = "30_49"
            elif age < 70:
                anonymized["age_range"] = "50_69"
            else:
                anonymized["age_range"] = "70_plus"

        # Keep non-identifying medical data
        safe_fields = [
            "gender", "surgery_type", "current_lars_score", "primary_symptoms",
            "colorectal_cancer_stage", "quality_of_life_score", "symptom_severity"
        ]

        for field in safe_fields:
            if field in profile:
                anonymized[field] = profile[field]

        # Generalize dates
        if "surgery_date" in profile:
            try:
                date = datetime.fromisoformat(profile["surgery_date"])
                # Only keep year and quarter
                quarter = (date.month - 1) // 3 + 1
                anonymized["surgery_period"] = f"{date.year}_Q{quarter}"
            except:
                pass

        return anonymized

    def check_data_access(
        self,
        requester_role: str,
        data_owner_id: str,
        requester_id: str,
        data_type: str
    ) -> dict:
        """Check if data access is permitted.

        Args:
            requester_role: Role of person requesting data
            data_owner_id: ID of data owner
            requester_id: ID of requester
            data_type: Type of data being accessed

        Returns:
            Access decision with reasoning
        """
        # Self-access always allowed
        if data_owner_id == requester_id:
            return {"allowed": True, "reason": "self_access"}

        # Role-based access rules
        access_rules = {
            "clinician": {
                "allowed_types": ["medical_profile", "symptoms", "treatments"],
                "requires_consent": True
            },
            "researcher": {
                "allowed_types": ["anonymized_data"],
                "requires_consent": True,
                "must_anonymize": True
            },
            "caregiver": {
                "allowed_types": ["basic_profile", "symptoms"],
                "requires_consent": True,
                "requires_relationship": True
            },
            "survivor": {
                "allowed_types": ["own_data_only"],
                "requires_consent": False
            }
        }

        rules = access_rules.get(requester_role, {"allowed_types": []})

        if data_type not in rules.get("allowed_types", []):
            return {
                "allowed": False,
                "reason": f"data_type_not_permitted_for_role:{requester_role}"
            }

        return {
            "allowed": True,
            "reason": "role_permitted",
            "requires_consent": rules.get("requires_consent", True),
            "must_anonymize": rules.get("must_anonymize", False)
        }
