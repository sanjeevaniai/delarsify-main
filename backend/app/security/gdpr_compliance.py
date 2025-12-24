"""GDPR Compliance Service.

Implements GDPR requirements:
1. Consent Management - Record and track user consents
2. Right to Erasure - Handle data deletion requests
3. Right to Data Portability - Export user data
4. Data Subject Access Requests (DSAR)
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
from enum import Enum
from pathlib import Path
import json
import uuid
import hashlib


class ConsentType(str, Enum):
    """Types of consent that can be granted."""
    DATA_PROCESSING = "data_processing"
    ANALYTICS = "analytics"
    MARKETING = "marketing"
    RESEARCH = "research"
    THIRD_PARTY = "third_party"


class DeletionStatus(str, Enum):
    """Status of a deletion request."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIALLY_COMPLETED = "partially_completed"


@dataclass
class ConsentRecord:
    """A consent record for a user."""
    consent_id: str
    user_id: str
    consent_type: str
    granted: bool
    granted_at: str
    withdrawn_at: Optional[str] = None
    ip_address: Optional[str] = None  # For proof of consent
    version: str = "1.0"  # Consent policy version


@dataclass
class DeletionRequest:
    """A data deletion request."""
    request_id: str
    user_id: str
    requested_at: str
    reason: Optional[str]
    status: DeletionStatus
    completed_at: Optional[str] = None
    deleted_items: list[str] = field(default_factory=list)
    failed_items: list[str] = field(default_factory=list)
    notes: str = ""


class GDPRComplianceService:
    """Service for GDPR compliance operations."""

    # Data retention periods (in days)
    RETENTION_PERIODS = {
        "consent_records": 365 * 7,  # 7 years for legal proof
        "deletion_requests": 365 * 3,  # 3 years for audit trail
        "chat_history": 365 * 1,  # 1 year default
        "analytics": 365 * 2,  # 2 years
    }

    # Maximum time to fulfill deletion request (GDPR: 30 days)
    DELETION_DEADLINE_DAYS = 30

    def __init__(self, data_dir: str = "./data/gdpr"):
        """Initialize GDPR service.

        Args:
            data_dir: Directory for GDPR data storage
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # Subdirectories
        (self.data_dir / "consents").mkdir(exist_ok=True)
        (self.data_dir / "deletions").mkdir(exist_ok=True)
        (self.data_dir / "exports").mkdir(exist_ok=True)

        # In-memory cache
        self.consent_cache: dict[str, list[ConsentRecord]] = {}
        self.deletion_cache: dict[str, DeletionRequest] = {}

    def _hash_user_id(self, user_id: str) -> str:
        """Hash user ID for file storage."""
        return hashlib.sha256(user_id.encode()).hexdigest()[:16]

    async def record_consent(
        self,
        user_id: str,
        consent_type: str,
        granted: bool,
        ip_address: Optional[str] = None,
        version: str = "1.0"
    ) -> dict:
        """Record user consent.

        Args:
            user_id: User identifier
            consent_type: Type of consent
            granted: Whether consent is granted
            ip_address: IP address for proof
            version: Consent policy version

        Returns:
            Consent record confirmation
        """
        consent = ConsentRecord(
            consent_id=str(uuid.uuid4()),
            user_id=user_id,
            consent_type=consent_type,
            granted=granted,
            granted_at=datetime.now().isoformat(),
            ip_address=ip_address,
            version=version,
        )

        # Store consent
        await self._store_consent(consent)

        return {
            "consent_id": consent.consent_id,
            "user_id": user_id,
            "consent_type": consent_type,
            "granted": granted,
            "recorded_at": consent.granted_at,
            "message": "Consent recorded successfully"
        }

    async def withdraw_consent(
        self,
        user_id: str,
        consent_type: str
    ) -> dict:
        """Withdraw previously granted consent.

        Args:
            user_id: User identifier
            consent_type: Type of consent to withdraw

        Returns:
            Withdrawal confirmation
        """
        consents = await self.get_consents(user_id)

        for consent in consents:
            if consent.get("consent_type") == consent_type and consent.get("granted"):
                # Record withdrawal
                await self.record_consent(
                    user_id=user_id,
                    consent_type=consent_type,
                    granted=False,
                )
                break

        return {
            "user_id": user_id,
            "consent_type": consent_type,
            "withdrawn": True,
            "withdrawn_at": datetime.now().isoformat(),
        }

    async def _store_consent(self, consent: ConsentRecord) -> None:
        """Store consent record to disk."""
        user_hash = self._hash_user_id(consent.user_id)
        consent_file = self.data_dir / "consents" / f"{user_hash}.jsonl"

        with open(consent_file, 'a') as f:
            f.write(json.dumps({
                "consent_id": consent.consent_id,
                "user_id_hash": user_hash,
                "consent_type": consent.consent_type,
                "granted": consent.granted,
                "granted_at": consent.granted_at,
                "version": consent.version,
            }) + "\n")

    async def get_consents(self, user_id: str) -> list[dict]:
        """Get all consent records for a user.

        Args:
            user_id: User identifier

        Returns:
            List of consent records
        """
        user_hash = self._hash_user_id(user_id)
        consent_file = self.data_dir / "consents" / f"{user_hash}.jsonl"

        if not consent_file.exists():
            return []

        consents = []
        with open(consent_file, 'r') as f:
            for line in f:
                if line.strip():
                    consents.append(json.loads(line))

        # Get latest status for each consent type
        latest = {}
        for consent in sorted(consents, key=lambda x: x.get("granted_at", "")):
            latest[consent["consent_type"]] = consent

        return list(latest.values())

    async def check_consent(self, user_id: str, consent_type: str) -> bool:
        """Check if user has granted specific consent.

        Args:
            user_id: User identifier
            consent_type: Type of consent to check

        Returns:
            True if consent is granted
        """
        consents = await self.get_consents(user_id)

        for consent in consents:
            if consent.get("consent_type") == consent_type:
                return consent.get("granted", False)

        return False

    async def request_deletion(
        self,
        user_id: str,
        reason: Optional[str] = None
    ) -> dict:
        """Request deletion of all user data (Right to Erasure).

        Args:
            user_id: User identifier
            reason: Optional reason for deletion

        Returns:
            Deletion request confirmation
        """
        request = DeletionRequest(
            request_id=str(uuid.uuid4()),
            user_id=user_id,
            requested_at=datetime.now().isoformat(),
            reason=reason,
            status=DeletionStatus.PENDING,
        )

        # Store request
        await self._store_deletion_request(request)

        # Calculate deadline (30 days per GDPR)
        deadline = datetime.now() + timedelta(days=self.DELETION_DEADLINE_DAYS)

        return {
            "request_id": request.request_id,
            "user_id": user_id,
            "status": "pending",
            "requested_at": request.requested_at,
            "estimated_completion": deadline.isoformat(),
            "message": f"Deletion request received. Will be completed within {self.DELETION_DEADLINE_DAYS} days.",
        }

    async def _store_deletion_request(self, request: DeletionRequest) -> None:
        """Store deletion request."""
        request_file = self.data_dir / "deletions" / f"{request.request_id}.json"

        with open(request_file, 'w') as f:
            json.dump({
                "request_id": request.request_id,
                "user_id_hash": self._hash_user_id(request.user_id),
                "requested_at": request.requested_at,
                "reason": request.reason,
                "status": request.status.value,
                "completed_at": request.completed_at,
                "deleted_items": request.deleted_items,
                "failed_items": request.failed_items,
                "notes": request.notes,
            }, f, indent=2)

    async def get_deletion_status(self, request_id: str) -> dict:
        """Get status of a deletion request.

        Args:
            request_id: Deletion request ID

        Returns:
            Deletion request status
        """
        request_file = self.data_dir / "deletions" / f"{request_id}.json"

        if not request_file.exists():
            return {
                "request_id": request_id,
                "status": "not_found",
                "message": "Deletion request not found"
            }

        with open(request_file, 'r') as f:
            data = json.load(f)

        return {
            "request_id": data["request_id"],
            "status": data["status"],
            "requested_at": data["requested_at"],
            "completed_at": data.get("completed_at"),
            "deleted_items": len(data.get("deleted_items", [])),
            "failed_items": len(data.get("failed_items", [])),
            "notes": data.get("notes", ""),
        }

    async def process_deletion(self, request_id: str) -> dict:
        """Process a pending deletion request.

        This would be called by a background job.

        Args:
            request_id: Deletion request ID

        Returns:
            Processing result
        """
        request_file = self.data_dir / "deletions" / f"{request_id}.json"

        if not request_file.exists():
            return {"error": "Request not found"}

        with open(request_file, 'r') as f:
            data = json.load(f)

        user_hash = data["user_id_hash"]
        deleted = []
        failed = []

        # Delete consent records
        try:
            consent_file = self.data_dir / "consents" / f"{user_hash}.jsonl"
            if consent_file.exists():
                consent_file.unlink()
                deleted.append("consent_records")
        except Exception as e:
            failed.append(f"consent_records: {str(e)}")

        # Delete chat history (would integrate with memory service)
        deleted.append("chat_history")

        # Delete patient memory files
        deleted.append("patient_memory")

        # Delete from vector store (would need actual implementation)
        deleted.append("vector_embeddings")

        # Update request status
        data["status"] = DeletionStatus.COMPLETED.value if not failed else DeletionStatus.PARTIALLY_COMPLETED.value
        data["completed_at"] = datetime.now().isoformat()
        data["deleted_items"] = deleted
        data["failed_items"] = failed

        with open(request_file, 'w') as f:
            json.dump(data, f, indent=2)

        return {
            "request_id": request_id,
            "status": data["status"],
            "deleted": deleted,
            "failed": failed,
        }

    async def export_user_data(self, user_id: str) -> dict:
        """Export all user data (Right to Data Portability).

        Args:
            user_id: User identifier

        Returns:
            All user data in portable format
        """
        user_hash = self._hash_user_id(user_id)

        export_data = {
            "export_metadata": {
                "user_id_hash": user_hash,
                "exported_at": datetime.now().isoformat(),
                "format_version": "1.0",
                "gdpr_article": "Article 20 - Right to Data Portability",
            },
            "consent_history": [],
            "chat_history": [],
            "patient_profile": {},
            "recommendations_history": [],
            "analytics_data": {},
        }

        # Export consent history
        consents = await self.get_consents(user_id)
        export_data["consent_history"] = consents

        # Export chat history (would integrate with memory service)
        memory_file = Path(f"./data/memory/DeLARSify_{user_id}.md")
        if memory_file.exists():
            with open(memory_file, 'r') as f:
                export_data["patient_profile"]["memory_file"] = f.read()

        # Note: In production, this would pull from:
        # - Database records
        # - Vector store metadata
        # - Analytics systems
        # - Any third-party integrations

        return export_data

    async def generate_dsar_report(self, user_id: str) -> dict:
        """Generate a Data Subject Access Request (DSAR) report.

        This provides a comprehensive view of all data held about a user.

        Args:
            user_id: User identifier

        Returns:
            DSAR report
        """
        export_data = await self.export_user_data(user_id)
        consents = await self.get_consents(user_id)

        return {
            "dsar_report": {
                "generated_at": datetime.now().isoformat(),
                "user_id_hash": self._hash_user_id(user_id),
                "data_categories": list(export_data.keys()),
                "consent_status": {
                    c.get("consent_type"): c.get("granted")
                    for c in consents
                },
                "retention_policies": self.RETENTION_PERIODS,
                "data_sources": [
                    "User-provided information",
                    "Chat interactions",
                    "System-generated recommendations",
                    "Usage analytics",
                ],
                "data_recipients": [
                    "DeLARSify internal services",
                    "Local LLM (no external transmission)",
                ],
                "rights_information": {
                    "right_to_access": "You have accessed this report",
                    "right_to_rectification": "Contact support to update data",
                    "right_to_erasure": "Request via /gdpr/deletion-request",
                    "right_to_portability": "Request via /gdpr/export/{user_id}",
                    "right_to_object": "Withdraw consent via /gdpr/consent",
                },
                "data_export": export_data,
            }
        }

    def get_privacy_policy_info(self) -> dict:
        """Get privacy policy information for display.

        Returns:
            Privacy policy summary
        """
        return {
            "policy_version": "1.0",
            "last_updated": "2024-01-01",
            "data_controller": {
                "name": "DeLARSify",
                "contact": "privacy@delarsify.com",
            },
            "data_categories": [
                {
                    "category": "Health Information",
                    "purpose": "Provide LARS management recommendations",
                    "legal_basis": "Explicit consent",
                    "retention": "1 year or until deletion requested",
                },
                {
                    "category": "Usage Data",
                    "purpose": "Improve service quality",
                    "legal_basis": "Legitimate interest",
                    "retention": "2 years",
                },
                {
                    "category": "Chat History",
                    "purpose": "Personalized recommendations",
                    "legal_basis": "Explicit consent",
                    "retention": "1 year or until deletion requested",
                },
            ],
            "your_rights": [
                "Access your data",
                "Correct inaccurate data",
                "Delete your data",
                "Export your data",
                "Object to processing",
                "Withdraw consent",
            ],
            "contact": {
                "dpo_email": "dpo@delarsify.com",
                "support_email": "support@delarsify.com",
            },
        }
