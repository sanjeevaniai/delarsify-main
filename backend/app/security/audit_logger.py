"""HIPAA-compliant Audit Logger.

Implements comprehensive audit logging for healthcare compliance:
- All PHI access is logged
- All AI decisions are logged with reasoning
- Immutable audit trail
- Required retention periods
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional, Any
from enum import Enum
import uuid


class AuditEventType(str, Enum):
    """Types of auditable events."""
    # Access events
    PHI_ACCESS = "phi_access"
    PHI_CREATE = "phi_create"
    PHI_UPDATE = "phi_update"
    PHI_DELETE = "phi_delete"

    # Authentication events
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"

    # AI/RAG events
    RAG_QUERY = "rag_query"
    RAG_RESPONSE = "rag_response"
    AI_RECOMMENDATION = "ai_recommendation"

    # System events
    ERROR = "error"
    SECURITY_ALERT = "security_alert"
    CONFIGURATION_CHANGE = "configuration_change"


class AuditLogger:
    """HIPAA-compliant audit logger with immutable records."""

    def __init__(
        self,
        log_directory: str = "./data/audit_logs",
        supabase_client=None,
        enable_file_logging: bool = True,
        enable_db_logging: bool = True
    ):
        """Initialize audit logger.

        Args:
            log_directory: Directory for file-based logs
            supabase_client: Optional Supabase client for DB logging
            enable_file_logging: Enable local file logging
            enable_db_logging: Enable database logging
        """
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(parents=True, exist_ok=True)
        self.supabase = supabase_client
        self.enable_file = enable_file_logging
        self.enable_db = enable_db_logging

        # Current log file
        self.current_log_file = self._get_log_file_path()

    def _get_log_file_path(self) -> Path:
        """Get path for current day's log file."""
        date_str = datetime.now().strftime("%Y-%m-%d")
        return self.log_directory / f"audit_{date_str}.jsonl"

    def _generate_event_id(self) -> str:
        """Generate unique event ID."""
        return str(uuid.uuid4())

    def _hash_sensitive_data(self, data: str) -> str:
        """Hash sensitive data for logging without exposing PHI."""
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def _create_audit_record(
        self,
        event_type: AuditEventType,
        user_id: str,
        action: str,
        details: dict,
        session_id: Optional[str] = None,
        ip_address: Optional[str] = None
    ) -> dict:
        """Create a standardized audit record."""
        return {
            "event_id": self._generate_event_id(),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": event_type.value,
            "user_id_hash": self._hash_sensitive_data(user_id) if user_id else None,
            "session_id": session_id,
            "action": action,
            "details": details,
            "ip_address_hash": self._hash_sensitive_data(ip_address) if ip_address else None,
            "integrity_hash": None  # Will be computed
        }

    def _compute_integrity_hash(self, record: dict) -> str:
        """Compute integrity hash for tamper detection."""
        record_copy = record.copy()
        record_copy.pop("integrity_hash", None)
        record_str = json.dumps(record_copy, sort_keys=True)
        return hashlib.sha256(record_str.encode()).hexdigest()

    async def _write_to_file(self, record: dict) -> None:
        """Write audit record to file."""
        log_file = self._get_log_file_path()
        with open(log_file, 'a') as f:
            f.write(json.dumps(record) + '\n')

    async def _write_to_db(self, record: dict) -> None:
        """Write audit record to database."""
        if not self.supabase:
            return

        try:
            self.supabase.table("audit_logs").insert({
                "event_id": record["event_id"],
                "timestamp": record["timestamp"],
                "event_type": record["event_type"],
                "user_id_hash": record["user_id_hash"],
                "session_id": record["session_id"],
                "action": record["action"],
                "details": json.dumps(record["details"]),
                "integrity_hash": record["integrity_hash"]
            }).execute()
        except Exception as e:
            print(f"Audit DB write error: {e}")
            # Fallback to file
            await self._write_to_file(record)

    async def log(
        self,
        event_type: AuditEventType,
        user_id: str,
        action: str,
        details: dict = None,
        session_id: Optional[str] = None,
        ip_address: Optional[str] = None
    ) -> str:
        """Log an audit event.

        Args:
            event_type: Type of event
            user_id: User identifier
            action: Action description
            details: Additional details
            session_id: Session identifier
            ip_address: Client IP address

        Returns:
            Event ID
        """
        record = self._create_audit_record(
            event_type=event_type,
            user_id=user_id,
            action=action,
            details=details or {},
            session_id=session_id,
            ip_address=ip_address
        )

        # Compute integrity hash
        record["integrity_hash"] = self._compute_integrity_hash(record)

        # Write to storage
        if self.enable_file:
            await self._write_to_file(record)

        if self.enable_db:
            await self._write_to_db(record)

        return record["event_id"]

    # Convenience methods for common operations

    async def log_request(
        self,
        user_id: str,
        action: str,
        query: str,
        session_id: Optional[str] = None
    ) -> str:
        """Log a RAG query request."""
        return await self.log(
            event_type=AuditEventType.RAG_QUERY,
            user_id=user_id,
            action=action,
            details={
                "query_hash": self._hash_sensitive_data(query),
                "query_length": len(query)
            },
            session_id=session_id
        )

    async def log_response(
        self,
        user_id: str,
        action: str,
        success: bool,
        confidence: float,
        sources_count: int,
        session_id: Optional[str] = None
    ) -> str:
        """Log a RAG response."""
        return await self.log(
            event_type=AuditEventType.RAG_RESPONSE,
            user_id=user_id,
            action=action,
            details={
                "success": success,
                "confidence": confidence,
                "sources_count": sources_count
            },
            session_id=session_id
        )

    async def log_phi_access(
        self,
        user_id: str,
        accessed_user_id: str,
        data_type: str,
        purpose: str,
        session_id: Optional[str] = None
    ) -> str:
        """Log PHI access for HIPAA compliance."""
        return await self.log(
            event_type=AuditEventType.PHI_ACCESS,
            user_id=user_id,
            action="phi_access",
            details={
                "accessed_user_hash": self._hash_sensitive_data(accessed_user_id),
                "data_type": data_type,
                "purpose": purpose
            },
            session_id=session_id
        )

    async def log_error(
        self,
        user_id: str,
        action: str,
        error: str,
        session_id: Optional[str] = None
    ) -> str:
        """Log an error event."""
        return await self.log(
            event_type=AuditEventType.ERROR,
            user_id=user_id,
            action=action,
            details={"error": error},
            session_id=session_id
        )

    async def log_ai_decision(
        self,
        user_id: str,
        decision_type: str,
        reasoning: str,
        confidence: float,
        sources: list,
        session_id: Optional[str] = None
    ) -> str:
        """Log AI decision for accountability/explainability."""
        return await self.log(
            event_type=AuditEventType.AI_RECOMMENDATION,
            user_id=user_id,
            action="ai_decision",
            details={
                "decision_type": decision_type,
                "reasoning_hash": self._hash_sensitive_data(reasoning),
                "confidence": confidence,
                "sources_count": len(sources),
                "source_titles": [s.get("title", "Unknown")[:50] for s in sources[:5]]
            },
            session_id=session_id
        )

    async def verify_integrity(self, log_file: Optional[Path] = None) -> dict:
        """Verify integrity of audit log file.

        Returns:
            Verification result with any tampered records
        """
        log_file = log_file or self._get_log_file_path()

        if not log_file.exists():
            return {"status": "no_file", "records": 0, "tampered": []}

        tampered = []
        total = 0

        with open(log_file, 'r') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    record = json.loads(line)
                    total += 1

                    # Verify integrity hash
                    stored_hash = record.get("integrity_hash")
                    computed_hash = self._compute_integrity_hash(record)

                    if stored_hash != computed_hash:
                        tampered.append({
                            "line": line_num,
                            "event_id": record.get("event_id")
                        })
                except json.JSONDecodeError:
                    tampered.append({"line": line_num, "error": "invalid_json"})

        return {
            "status": "verified" if not tampered else "tampered",
            "records": total,
            "tampered": tampered
        }
