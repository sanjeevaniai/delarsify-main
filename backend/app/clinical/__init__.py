"""Clinical Intelligence Modules for DeLARSify.

This package contains the clinical knowledge and decision support
systems that power DeLARSify's intelligent LARS management.

Modules:
- case_doctrine: Clinical patterns derived from lived experience
- lars_manager: Intelligent triage and symptom management
- ama_explainer: Patient education and explainability layer

Design Philosophy:
    DeLARSify does not replace doctors.
    It replaces fear with physiology.
"""
from .case_doctrine import CaseDoctrineService, CaseDoctrine, EscalationLevel
from .lars_manager import LARSManager, SymptomReport, PatientContext, TriageResult
from .ama_explainer import AMAExplainer, AudienceLevel

__all__ = [
    "CaseDoctrineService",
    "CaseDoctrine",
    "EscalationLevel",
    "LARSManager",
    "SymptomReport",
    "PatientContext",
    "TriageResult",
    "AMAExplainer",
    "AudienceLevel",
]
