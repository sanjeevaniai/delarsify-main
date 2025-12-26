"""HIPAA Compliance Module.

Implements HIPAA technical safeguards:
- Access controls
- Audit controls
- Integrity controls
- Transmission security
"""
from datetime import datetime, timedelta
from typing import Optional
import hashlib
import secrets


class HIPAACompliance:
    """HIPAA compliance checks and enforcement."""

    # HIPAA required retention period (6 years)
    RETENTION_YEARS = 6

    # Maximum session duration (auto-logout)
    MAX_SESSION_HOURS = 8

    # Required password complexity
    MIN_PASSWORD_LENGTH = 12

    def __init__(self, audit_logger=None):
        """Initialize HIPAA compliance module.

        Args:
            audit_logger: Audit logger for compliance logging
        """
        self.audit_logger = audit_logger

    # Access Controls (§164.312(a)(1))

    def validate_access_request(
        self,
        user_id: str,
        user_role: str,
        resource: str,
        action: str
    ) -> dict:
        """Validate an access request against HIPAA rules.

        Args:
            user_id: Requesting user
            user_role: User's role
            resource: Resource being accessed
            action: Action being performed (read, write, delete)

        Returns:
            Validation result
        """
        # Role-based access matrix
        access_matrix = {
            "survivor": {
                "own_profile": ["read", "write"],
                "own_chat": ["read", "write"],
                "own_symptoms": ["read", "write"],
                "community": ["read", "write"],
                "knowledge_base": ["read"]
            },
            "caregiver": {
                "own_profile": ["read", "write"],
                "linked_patient_summary": ["read"],  # Limited view
                "community": ["read", "write"],
                "knowledge_base": ["read"]
            },
            "clinician": {
                "own_profile": ["read", "write"],
                "patient_profiles": ["read"],  # With consent
                "clinical_notes": ["read", "write"],
                "knowledge_base": ["read"]
            },
            "researcher": {
                "own_profile": ["read", "write"],
                "anonymized_data": ["read"],  # Only anonymized
                "knowledge_base": ["read"]
            }
        }

        role_permissions = access_matrix.get(user_role, {})
        allowed_actions = role_permissions.get(resource, [])

        if action in allowed_actions:
            return {
                "allowed": True,
                "reason": "access_permitted",
                "requires_audit": resource in ["patient_profiles", "clinical_notes"]
            }

        return {
            "allowed": False,
            "reason": f"access_denied:{user_role}:{resource}:{action}",
            "violation_type": "access_control"
        }

    # Audit Controls (§164.312(b))

    async def log_phi_disclosure(
        self,
        discloser_id: str,
        recipient_id: str,
        phi_type: str,
        purpose: str,
        legal_basis: str
    ) -> str:
        """Log PHI disclosure as required by HIPAA.

        Args:
            discloser_id: ID of person disclosing PHI
            recipient_id: ID of recipient
            phi_type: Type of PHI disclosed
            purpose: Purpose of disclosure
            legal_basis: Legal basis (consent, treatment, etc.)

        Returns:
            Disclosure record ID
        """
        if self.audit_logger:
            return await self.audit_logger.log_phi_access(
                user_id=discloser_id,
                accessed_user_id=recipient_id,
                data_type=phi_type,
                purpose=f"{purpose}|{legal_basis}"
            )
        return ""

    # Integrity Controls (§164.312(c)(1))

    def compute_data_integrity_hash(self, data: dict) -> str:
        """Compute integrity hash for data verification.

        Args:
            data: Data to hash

        Returns:
            SHA-256 hash
        """
        import json
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()

    def verify_data_integrity(self, data: dict, expected_hash: str) -> bool:
        """Verify data integrity using hash.

        Args:
            data: Data to verify
            expected_hash: Expected hash value

        Returns:
            True if integrity verified
        """
        computed = self.compute_data_integrity_hash(data)
        return secrets.compare_digest(computed, expected_hash)

    # Authentication Requirements (§164.312(d))

    def validate_password_strength(self, password: str) -> dict:
        """Validate password meets HIPAA strength requirements.

        Args:
            password: Password to validate

        Returns:
            Validation result with details
        """
        issues = []

        if len(password) < self.MIN_PASSWORD_LENGTH:
            issues.append(f"minimum_length_{self.MIN_PASSWORD_LENGTH}")

        if not any(c.isupper() for c in password):
            issues.append("requires_uppercase")

        if not any(c.islower() for c in password):
            issues.append("requires_lowercase")

        if not any(c.isdigit() for c in password):
            issues.append("requires_number")

        if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            issues.append("requires_special_char")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "strength": "strong" if len(issues) == 0 else "weak"
        }

    def check_session_timeout(self, session_start: datetime) -> dict:
        """Check if session should be timed out.

        Args:
            session_start: When session started

        Returns:
            Timeout status
        """
        max_duration = timedelta(hours=self.MAX_SESSION_HOURS)
        now = datetime.utcnow()
        elapsed = now - session_start

        if elapsed > max_duration:
            return {
                "timed_out": True,
                "reason": "max_session_duration_exceeded",
                "elapsed_hours": elapsed.total_seconds() / 3600
            }

        return {
            "timed_out": False,
            "remaining_hours": (max_duration - elapsed).total_seconds() / 3600
        }

    # Minimum Necessary Rule (§164.502(b))

    def apply_minimum_necessary(
        self,
        data: dict,
        purpose: str,
        requester_role: str
    ) -> dict:
        """Apply minimum necessary rule to limit data access.

        Args:
            data: Full data set
            purpose: Purpose of access
            requester_role: Role of requester

        Returns:
            Filtered data with only necessary fields
        """
        # Define minimum necessary for each purpose/role combination
        necessary_fields = {
            ("treatment", "clinician"): [
                "full_name", "age", "current_lars_score", "surgery_type",
                "surgery_date", "primary_symptoms", "current_medications",
                "allergies", "treatment_history"
            ],
            ("care_coordination", "caregiver"): [
                "first_name", "current_lars_score", "primary_symptoms",
                "next_appointment", "medication_schedule"
            ],
            ("research", "researcher"): [
                "age_range", "gender", "surgery_type", "lars_score_category",
                "symptom_categories", "treatment_outcomes"
                # Note: All identifying info excluded
            ],
            ("self_care", "survivor"): [
                # Full access to own data
                "*"
            ]
        }

        key = (purpose, requester_role)
        allowed = necessary_fields.get(key, [])

        if "*" in allowed:
            return data

        return {k: v for k, v in data.items() if k in allowed}

    # Breach Notification Preparation

    def assess_breach_risk(
        self,
        incident_type: str,
        affected_records: int,
        phi_types: list[str]
    ) -> dict:
        """Assess risk level of a potential breach.

        Args:
            incident_type: Type of incident
            affected_records: Number of records affected
            phi_types: Types of PHI involved

        Returns:
            Risk assessment
        """
        high_risk_phi = ["ssn", "financial", "full_medical_record", "genetic"]

        risk_score = 0

        # Volume factor
        if affected_records > 500:
            risk_score += 3
        elif affected_records > 50:
            risk_score += 2
        elif affected_records > 0:
            risk_score += 1

        # PHI sensitivity factor
        for phi_type in phi_types:
            if phi_type in high_risk_phi:
                risk_score += 2
            else:
                risk_score += 1

        # Incident type factor
        if incident_type in ["unauthorized_access", "ransomware", "theft"]:
            risk_score += 3
        elif incident_type in ["accidental_disclosure", "lost_device"]:
            risk_score += 2

        # Determine risk level
        if risk_score >= 7:
            risk_level = "high"
            notification_required = True
        elif risk_score >= 4:
            risk_level = "medium"
            notification_required = True
        else:
            risk_level = "low"
            notification_required = False

        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "notification_required": notification_required,
            "notification_deadline_days": 60 if notification_required else None,
            "hhs_notification_required": affected_records >= 500
        }

    # Data Retention

    def check_retention_status(self, record_date: datetime) -> dict:
        """Check if data is within retention period.

        Args:
            record_date: Date record was created

        Returns:
            Retention status
        """
        retention_end = record_date + timedelta(days=self.RETENTION_YEARS * 365)
        now = datetime.utcnow()

        if now > retention_end:
            return {
                "status": "expired",
                "action": "eligible_for_deletion",
                "retained_until": retention_end.isoformat()
            }

        remaining = retention_end - now
        return {
            "status": "active",
            "action": "must_retain",
            "remaining_days": remaining.days,
            "retained_until": retention_end.isoformat()
        }
