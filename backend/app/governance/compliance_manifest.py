"""Compliance Document Manifest for METRIS Upload.

This module defines all compliance documents required for
AI governance auditing. METRIS can scan this manifest to
understand what's available and what's missing.

Structure:
1. Required Documents - Must have for compliance
2. Evidence Documents - Auto-generated from system
3. Monitoring Endpoints - Real-time governance data
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum
import json


class DocumentStatus(str, Enum):
    """Document availability status."""
    AVAILABLE = "available"
    PENDING = "pending"
    MISSING = "missing"
    EXPIRED = "expired"


class DocumentCategory(str, Enum):
    """Document categories for governance."""
    POLICY = "policy"
    TECHNICAL = "technical"
    LEGAL = "legal"
    AUDIT = "audit"
    TRAINING = "training"
    INCIDENT = "incident"


@dataclass
class ComplianceDocument:
    """A compliance document for METRIS."""
    doc_id: str
    name: str
    description: str
    category: DocumentCategory
    status: DocumentStatus

    # File info
    file_path: Optional[str] = None
    file_format: str = "pdf"  # pdf, md, json, yaml

    # Metadata
    version: str = "1.0"
    last_updated: Optional[str] = None
    next_review: Optional[str] = None
    owner: str = "DeLARSify Team"

    # Compliance mapping
    regulations: list[str] = field(default_factory=list)  # HIPAA, GDPR, etc.
    controls: list[str] = field(default_factory=list)  # Specific control IDs

    # Audit info
    requires_signature: bool = False
    is_auto_generated: bool = False


# === COMPLIANCE DOCUMENT MANIFEST ===

COMPLIANCE_MANIFEST = {
    # =========================================
    # POLICY DOCUMENTS
    # =========================================

    "POL-001": ComplianceDocument(
        doc_id="POL-001",
        name="AI Ethics Policy",
        description="Principles and guidelines for ethical AI development and deployment",
        category=DocumentCategory.POLICY,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["EU AI Act", "NIST AI RMF"],
        controls=["ETHICS-01", "ETHICS-02"],
    ),

    "POL-002": ComplianceDocument(
        doc_id="POL-002",
        name="Data Privacy Policy",
        description="How user data is collected, processed, and protected",
        category=DocumentCategory.POLICY,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["GDPR", "CCPA", "HIPAA"],
        controls=["PRIV-01", "PRIV-02", "PRIV-03"],
    ),

    "POL-003": ComplianceDocument(
        doc_id="POL-003",
        name="Acceptable Use Policy",
        description="Terms of acceptable use for the AI system",
        category=DocumentCategory.POLICY,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["General"],
        controls=["USE-01"],
    ),

    "POL-004": ComplianceDocument(
        doc_id="POL-004",
        name="Incident Response Policy",
        description="Procedures for handling AI-related incidents and breaches",
        category=DocumentCategory.POLICY,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["HIPAA", "GDPR"],
        controls=["IR-01", "IR-02", "IR-03"],
    ),

    "POL-005": ComplianceDocument(
        doc_id="POL-005",
        name="Data Retention Policy",
        description="How long data is retained and deletion procedures",
        category=DocumentCategory.POLICY,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/security/hipaa_compliance.py",  # Retention defined here
        file_format="py",
        regulations=["HIPAA", "GDPR"],
        controls=["RET-01", "RET-02"],
        is_auto_generated=True,
    ),

    # =========================================
    # TECHNICAL DOCUMENTS
    # =========================================

    "TECH-001": ComplianceDocument(
        doc_id="TECH-001",
        name="System Architecture Document",
        description="Technical architecture of the AI system",
        category=DocumentCategory.TECHNICAL,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/README.md",
        file_format="md",
        regulations=["General"],
        controls=["ARCH-01"],
    ),

    "TECH-002": ComplianceDocument(
        doc_id="TECH-002",
        name="Model Card - LLM",
        description="Model card for the primary language model",
        category=DocumentCategory.TECHNICAL,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/governance/model_card.py",
        file_format="py",
        regulations=["EU AI Act", "NIST AI RMF"],
        controls=["MODEL-01", "TRANS-01"],
        is_auto_generated=True,
    ),

    "TECH-003": ComplianceDocument(
        doc_id="TECH-003",
        name="Model Card - Embedding",
        description="Model card for the embedding model",
        category=DocumentCategory.TECHNICAL,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/governance/model_card.py",
        file_format="py",
        regulations=["EU AI Act", "NIST AI RMF"],
        controls=["MODEL-02", "TRANS-01"],
        is_auto_generated=True,
    ),

    "TECH-004": ComplianceDocument(
        doc_id="TECH-004",
        name="Security Architecture",
        description="Security controls and implementation",
        category=DocumentCategory.TECHNICAL,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/security/",
        file_format="py",
        regulations=["HIPAA", "SOC2"],
        controls=["SEC-01", "SEC-02", "SEC-03"],
    ),

    "TECH-005": ComplianceDocument(
        doc_id="TECH-005",
        name="API Documentation",
        description="API endpoints and specifications",
        category=DocumentCategory.TECHNICAL,
        status=DocumentStatus.AVAILABLE,
        file_path="/docs",  # FastAPI auto-docs
        file_format="openapi",
        regulations=["General"],
        controls=["API-01"],
        is_auto_generated=True,
    ),

    "TECH-006": ComplianceDocument(
        doc_id="TECH-006",
        name="Data Flow Diagram",
        description="How data flows through the system",
        category=DocumentCategory.TECHNICAL,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["GDPR", "HIPAA"],
        controls=["DATA-01"],
    ),

    # =========================================
    # LEGAL DOCUMENTS
    # =========================================

    "LEGAL-001": ComplianceDocument(
        doc_id="LEGAL-001",
        name="Terms of Service",
        description="Legal terms for using the platform",
        category=DocumentCategory.LEGAL,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["General"],
        controls=["LEGAL-01"],
        requires_signature=True,
    ),

    "LEGAL-002": ComplianceDocument(
        doc_id="LEGAL-002",
        name="Privacy Notice",
        description="User-facing privacy information",
        category=DocumentCategory.LEGAL,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["GDPR", "CCPA"],
        controls=["PRIV-04"],
    ),

    "LEGAL-003": ComplianceDocument(
        doc_id="LEGAL-003",
        name="HIPAA Business Associate Agreement",
        description="BAA template for covered entities",
        category=DocumentCategory.LEGAL,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["HIPAA"],
        controls=["HIPAA-BAA"],
        requires_signature=True,
    ),

    "LEGAL-004": ComplianceDocument(
        doc_id="LEGAL-004",
        name="Data Processing Agreement",
        description="DPA for GDPR compliance",
        category=DocumentCategory.LEGAL,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["GDPR"],
        controls=["GDPR-DPA"],
        requires_signature=True,
    ),

    "LEGAL-005": ComplianceDocument(
        doc_id="LEGAL-005",
        name="Medical Disclaimer",
        description="Disclaimer that this is not medical advice",
        category=DocumentCategory.LEGAL,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["FDA", "FTC"],
        controls=["DISC-01"],
    ),

    # =========================================
    # AUDIT DOCUMENTS (Auto-Generated)
    # =========================================

    "AUDIT-001": ComplianceDocument(
        doc_id="AUDIT-001",
        name="Audit Log Export",
        description="Export of all audit logs",
        category=DocumentCategory.AUDIT,
        status=DocumentStatus.AVAILABLE,
        file_path="data/audit_logs/",
        file_format="jsonl",
        regulations=["HIPAA", "GDPR"],
        controls=["AUDIT-01", "AUDIT-02"],
        is_auto_generated=True,
    ),

    "AUDIT-002": ComplianceDocument(
        doc_id="AUDIT-002",
        name="Governance Score Report",
        description="AI governance scoring report",
        category=DocumentCategory.AUDIT,
        status=DocumentStatus.AVAILABLE,
        file_path="api/governance/score",  # API endpoint
        file_format="json",
        regulations=["EU AI Act", "NIST AI RMF"],
        controls=["GOV-01"],
        is_auto_generated=True,
    ),

    "AUDIT-003": ComplianceDocument(
        doc_id="AUDIT-003",
        name="Fairness Report",
        description="Bias and fairness analysis report",
        category=DocumentCategory.AUDIT,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/governance/fairness.py",
        file_format="json",
        regulations=["EU AI Act"],
        controls=["FAIR-01", "FAIR-02"],
        is_auto_generated=True,
    ),

    "AUDIT-004": ComplianceDocument(
        doc_id="AUDIT-004",
        name="Access Control Matrix",
        description="Role-based access control definitions",
        category=DocumentCategory.AUDIT,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/security/hipaa_compliance.py",
        file_format="py",
        regulations=["HIPAA"],
        controls=["ACC-01", "ACC-02"],
        is_auto_generated=True,
    ),

    "AUDIT-005": ComplianceDocument(
        doc_id="AUDIT-005",
        name="PII Handling Report",
        description="Report on PII detection and handling",
        category=DocumentCategory.AUDIT,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/security/privacy_guard.py",
        file_format="py",
        regulations=["GDPR", "HIPAA"],
        controls=["PII-01", "PII-02"],
        is_auto_generated=True,
    ),

    # =========================================
    # TRAINING DOCUMENTS
    # =========================================

    "TRAIN-001": ComplianceDocument(
        doc_id="TRAIN-001",
        name="Training Data Documentation",
        description="Documentation of training data sources",
        category=DocumentCategory.TRAINING,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/governance/model_card.py",
        file_format="py",
        regulations=["EU AI Act"],
        controls=["TRAIN-01"],
        is_auto_generated=True,
    ),

    "TRAIN-002": ComplianceDocument(
        doc_id="TRAIN-002",
        name="Paper Ingestion Log",
        description="Log of ingested research papers",
        category=DocumentCategory.TRAINING,
        status=DocumentStatus.AVAILABLE,
        file_path="data/paper_metadata.json",
        file_format="json",
        regulations=["General"],
        controls=["TRAIN-02"],
        is_auto_generated=True,
    ),

    # =========================================
    # INCIDENT DOCUMENTS
    # =========================================

    "INC-001": ComplianceDocument(
        doc_id="INC-001",
        name="Incident Response Plan",
        description="Plan for responding to AI incidents",
        category=DocumentCategory.INCIDENT,
        status=DocumentStatus.PENDING,
        file_format="pdf",
        regulations=["HIPAA", "GDPR"],
        controls=["IR-01"],
    ),

    "INC-002": ComplianceDocument(
        doc_id="INC-002",
        name="Breach Notification Procedures",
        description="Procedures for notifying of data breaches",
        category=DocumentCategory.INCIDENT,
        status=DocumentStatus.AVAILABLE,
        file_path="backend/app/security/hipaa_compliance.py",
        file_format="py",
        regulations=["HIPAA", "GDPR"],
        controls=["BREACH-01"],
        is_auto_generated=True,
    ),
}


# === MONITORING ENDPOINTS FOR METRIS ===

MONITORING_ENDPOINTS = {
    "governance_score": {
        "endpoint": "/api/governance/score",
        "method": "GET",
        "description": "Real-time governance score",
        "refresh_interval": "daily",
        "format": "json",
    },
    "health_check": {
        "endpoint": "/health",
        "method": "GET",
        "description": "System health status",
        "refresh_interval": "real-time",
        "format": "json",
    },
    "audit_logs": {
        "endpoint": "/api/audit/export",
        "method": "GET",
        "description": "Audit log export",
        "refresh_interval": "on-demand",
        "format": "jsonl",
    },
    "fairness_report": {
        "endpoint": "/api/governance/fairness",
        "method": "GET",
        "description": "Fairness metrics report",
        "refresh_interval": "weekly",
        "format": "json",
    },
    "model_cards": {
        "endpoint": "/api/governance/model-cards",
        "method": "GET",
        "description": "Model documentation",
        "refresh_interval": "on-change",
        "format": "json",
    },
    "compliance_manifest": {
        "endpoint": "/api/governance/manifest",
        "method": "GET",
        "description": "Compliance document manifest",
        "refresh_interval": "on-change",
        "format": "json",
    },
}


# === GITHUB SCAN TARGETS ===

GITHUB_SCAN_TARGETS = {
    "security_files": [
        "backend/app/security/audit_logger.py",
        "backend/app/security/privacy_guard.py",
        "backend/app/security/hipaa_compliance.py",
    ],
    "governance_files": [
        "backend/app/governance/model_card.py",
        "backend/app/governance/fairness.py",
        "backend/app/governance/governance_score.py",
        "backend/app/governance/compliance_manifest.py",
    ],
    "config_files": [
        "backend/app/config.py",
        "backend/.env.example",
    ],
    "documentation": [
        "backend/README.md",
    ],
    "api_definitions": [
        "backend/app/api/routes.py",
        "backend/app/api/models.py",
    ],
}


class ComplianceManifestService:
    """Service for managing compliance manifest."""

    def __init__(self):
        self.manifest = COMPLIANCE_MANIFEST
        self.endpoints = MONITORING_ENDPOINTS
        self.scan_targets = GITHUB_SCAN_TARGETS

    def get_manifest(self) -> dict:
        """Get full manifest for METRIS."""
        return {
            "system_info": {
                "name": "DeLARSify",
                "version": "1.0.0",
                "type": "Healthcare AI Platform",
                "risk_level": "High (healthcare/PHI)",
            },
            "documents": {
                doc_id: {
                    "name": doc.name,
                    "description": doc.description,
                    "category": doc.category.value,
                    "status": doc.status.value,
                    "file_path": doc.file_path,
                    "format": doc.file_format,
                    "regulations": doc.regulations,
                    "auto_generated": doc.is_auto_generated,
                }
                for doc_id, doc in self.manifest.items()
            },
            "monitoring_endpoints": self.endpoints,
            "github_scan_targets": self.scan_targets,
            "summary": self.get_summary(),
        }

    def get_summary(self) -> dict:
        """Get summary of document status."""
        total = len(self.manifest)
        available = sum(1 for d in self.manifest.values() if d.status == DocumentStatus.AVAILABLE)
        pending = sum(1 for d in self.manifest.values() if d.status == DocumentStatus.PENDING)
        missing = sum(1 for d in self.manifest.values() if d.status == DocumentStatus.MISSING)
        auto_gen = sum(1 for d in self.manifest.values() if d.is_auto_generated)

        return {
            "total_documents": total,
            "available": available,
            "pending": pending,
            "missing": missing,
            "auto_generated": auto_gen,
            "completeness_percentage": round((available / total) * 100, 1),
            "by_category": {
                cat.value: sum(1 for d in self.manifest.values() if d.category == cat)
                for cat in DocumentCategory
            },
            "by_regulation": self._count_by_regulation(),
        }

    def _count_by_regulation(self) -> dict:
        """Count documents by regulation."""
        counts = {}
        for doc in self.manifest.values():
            for reg in doc.regulations:
                if reg not in counts:
                    counts[reg] = {"total": 0, "available": 0}
                counts[reg]["total"] += 1
                if doc.status == DocumentStatus.AVAILABLE:
                    counts[reg]["available"] += 1
        return counts

    def get_missing_documents(self) -> list[dict]:
        """Get list of missing/pending documents."""
        return [
            {
                "doc_id": doc_id,
                "name": doc.name,
                "category": doc.category.value,
                "status": doc.status.value,
                "regulations": doc.regulations,
            }
            for doc_id, doc in self.manifest.items()
            if doc.status in [DocumentStatus.PENDING, DocumentStatus.MISSING]
        ]

    def to_json(self) -> str:
        """Export manifest as JSON."""
        return json.dumps(self.get_manifest(), indent=2)
