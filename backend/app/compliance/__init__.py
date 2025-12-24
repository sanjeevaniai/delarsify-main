"""Compliance modules for DeLARSify.

Regional compliance implementations:
- India: DPDP Act 2023, Telemedicine Guidelines
- EU: GDPR, EU AI Act
- UK: UK GDPR, DPA 2018
- Brazil: LGPD
- USA: HIPAA, CCPA
"""
from .india_dpdp import IndiaDPDPCompliance
from .eu_ai_act import EUAIActCompliance
from .regional import RegionalComplianceService, UKGDPRCompliance, BrazilLGPDCompliance

__all__ = [
    "IndiaDPDPCompliance",
    "EUAIActCompliance",
    "RegionalComplianceService",
    "UKGDPRCompliance",
    "BrazilLGPDCompliance",
]
