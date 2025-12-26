# AI Governance Module for METRIS Scoring
from .model_card import ModelCard, generate_model_cards
from .fairness import FairnessMonitor, BiasDetector
from .governance_score import GovernanceScorer, GovernanceReport
from .gdpr_compliance import GDPRCompliance
from .consent_manager import ConsentManager
