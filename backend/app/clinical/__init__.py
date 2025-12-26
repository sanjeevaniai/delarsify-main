"""Clinical Education Modules for DeLARSify.

IMPORTANT DISCLAIMER:
    This package provides EDUCATIONAL content only.
    It does not provide medical advice, diagnosis, or treatment.
    Always consult your healthcare provider for medical decisions.

This package contains educational support systems
to help LARS patients understand their symptoms and
have better conversations with their healthcare providers.

Modules:
- case_doctrine: Educational patterns from patient experience
- lars_manager: Educational support and care navigation
- ama_explainer: Patient education and understanding

Design Philosophy:
    DeLARSify helps patients understand their bodies
    to have better conversations with their care team.
    It does NOT replace medical care.
"""
from .case_doctrine import (
    CaseDoctrineService,
    CaseDoctrine,
    GuidanceLevel,
)
from .lars_manager import (
    LARSEducationalSupport,
    SymptomDescription,
    PatientContext,
    EducationalResult,
)
from .ama_explainer import AMAExplainer, AudienceLevel

__all__ = [
    # Case Doctrine (Educational)
    "CaseDoctrineService",
    "CaseDoctrine",
    "GuidanceLevel",

    # Educational Support
    "LARSEducationalSupport",
    "SymptomDescription",
    "PatientContext",
    "EducationalResult",

    # Patient Education
    "AMAExplainer",
    "AudienceLevel",
]

# Package-level disclaimer
DISCLAIMER = """
IMPORTANT: All content in this package is for educational purposes only.
It does not constitute medical advice, diagnosis, or treatment recommendations.
Always consult your healthcare provider for medical decisions.
"""
