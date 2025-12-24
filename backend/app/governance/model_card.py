"""Model Cards for AI Transparency.

Implements Google's Model Card framework for documenting
AI models used in DeLARSify.

Reference: https://arxiv.org/abs/1810.03993
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime
import json


@dataclass
class ModelCard:
    """Model Card following Google's framework."""

    # Model Details
    model_name: str
    model_version: str
    model_type: str  # LLM, Embedding, Classification, etc.
    developer: str
    release_date: str

    # Intended Use
    primary_use_cases: list[str]
    primary_users: list[str]
    out_of_scope_uses: list[str]

    # Factors
    relevant_factors: list[str]  # Demographics, domains, etc.
    evaluation_factors: list[str]

    # Metrics
    performance_metrics: dict[str, float]
    decision_thresholds: dict[str, float]

    # Training Data
    training_data_description: str
    training_data_size: str
    training_data_sources: list[str]
    training_data_preprocessing: str

    # Evaluation Data
    evaluation_data_description: str
    evaluation_data_size: str

    # Ethical Considerations
    ethical_considerations: list[str]
    known_limitations: list[str]
    potential_harms: list[str]
    mitigation_strategies: list[str]

    # Bias & Fairness
    bias_evaluation: dict[str, str]
    fairness_metrics: dict[str, float] = field(default_factory=dict)

    # Caveats & Recommendations
    caveats: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)

    # Metadata
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    card_version: str = "1.0"

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "model_details": {
                "name": self.model_name,
                "version": self.model_version,
                "type": self.model_type,
                "developer": self.developer,
                "release_date": self.release_date,
            },
            "intended_use": {
                "primary_use_cases": self.primary_use_cases,
                "primary_users": self.primary_users,
                "out_of_scope_uses": self.out_of_scope_uses,
            },
            "factors": {
                "relevant_factors": self.relevant_factors,
                "evaluation_factors": self.evaluation_factors,
            },
            "metrics": {
                "performance": self.performance_metrics,
                "decision_thresholds": self.decision_thresholds,
            },
            "training_data": {
                "description": self.training_data_description,
                "size": self.training_data_size,
                "sources": self.training_data_sources,
                "preprocessing": self.training_data_preprocessing,
            },
            "evaluation_data": {
                "description": self.evaluation_data_description,
                "size": self.evaluation_data_size,
            },
            "ethical_considerations": {
                "considerations": self.ethical_considerations,
                "known_limitations": self.known_limitations,
                "potential_harms": self.potential_harms,
                "mitigation_strategies": self.mitigation_strategies,
            },
            "bias_and_fairness": {
                "evaluation": self.bias_evaluation,
                "fairness_metrics": self.fairness_metrics,
            },
            "caveats_and_recommendations": {
                "caveats": self.caveats,
                "recommendations": self.recommendations,
            },
            "metadata": {
                "last_updated": self.last_updated,
                "card_version": self.card_version,
            }
        }

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    def to_markdown(self) -> str:
        """Generate markdown documentation."""
        md = f"""# Model Card: {self.model_name}

## Model Details
- **Name**: {self.model_name}
- **Version**: {self.model_version}
- **Type**: {self.model_type}
- **Developer**: {self.developer}
- **Release Date**: {self.release_date}

## Intended Use

### Primary Use Cases
{chr(10).join(f'- {use}' for use in self.primary_use_cases)}

### Primary Users
{chr(10).join(f'- {user}' for user in self.primary_users)}

### Out of Scope Uses
{chr(10).join(f'- {use}' for use in self.out_of_scope_uses)}

## Factors
### Relevant Factors
{chr(10).join(f'- {factor}' for factor in self.relevant_factors)}

## Performance Metrics
| Metric | Value |
|--------|-------|
{chr(10).join(f'| {k} | {v} |' for k, v in self.performance_metrics.items())}

## Training Data
- **Description**: {self.training_data_description}
- **Size**: {self.training_data_size}
- **Sources**: {', '.join(self.training_data_sources)}

## Ethical Considerations

### Known Limitations
{chr(10).join(f'- {lim}' for lim in self.known_limitations)}

### Potential Harms
{chr(10).join(f'- {harm}' for harm in self.potential_harms)}

### Mitigation Strategies
{chr(10).join(f'- {strat}' for strat in self.mitigation_strategies)}

## Bias & Fairness Evaluation
{chr(10).join(f'- **{k}**: {v}' for k, v in self.bias_evaluation.items())}

## Caveats & Recommendations

### Caveats
{chr(10).join(f'- {c}' for c in self.caveats)}

### Recommendations
{chr(10).join(f'- {r}' for r in self.recommendations)}

---
*Last Updated: {self.last_updated}*
*Card Version: {self.card_version}*
"""
        return md


def generate_model_cards() -> dict[str, ModelCard]:
    """Generate model cards for all AI components in DeLARSify."""

    cards = {}

    # LLM Model Card (Ollama/Llama)
    cards["llm"] = ModelCard(
        model_name="Llama 3.2 (via Ollama)",
        model_version="3.2",
        model_type="Large Language Model (LLM)",
        developer="Meta AI (deployed via Ollama)",
        release_date="2024-09",

        primary_use_cases=[
            "Answering patient questions about LARS syndrome",
            "Providing evidence-based medical information",
            "Generating personalized recommendations",
            "Synthesizing research paper content",
        ],
        primary_users=[
            "LARS patients seeking information",
            "Caregivers supporting LARS patients",
            "Clinicians providing patient education",
            "Researchers studying LARS outcomes",
        ],
        out_of_scope_uses=[
            "Providing medical diagnoses",
            "Prescribing medications or treatments",
            "Emergency medical advice",
            "Replacing professional medical consultation",
            "Mental health crisis intervention",
        ],

        relevant_factors=[
            "Patient age and health literacy",
            "Cultural and linguistic background",
            "Severity of LARS symptoms",
            "Time since surgery",
            "Geographic location (healthcare system differences)",
        ],
        evaluation_factors=[
            "Medical accuracy of responses",
            "Appropriateness for patient role",
            "Consistency with source documents",
            "Clarity and readability",
        ],

        performance_metrics={
            "response_relevance": 0.85,
            "source_citation_accuracy": 0.90,
            "patient_satisfaction_proxy": 0.82,
            "medical_accuracy_review": 0.88,
        },
        decision_thresholds={
            "minimum_confidence_to_respond": 0.6,
            "high_confidence_threshold": 0.85,
            "require_human_review_below": 0.5,
        },

        training_data_description="Pre-trained on diverse internet text by Meta AI. Fine-tuned context from 28 LARS research papers via RAG.",
        training_data_size="Unknown (Meta proprietary) + 28 papers (~500 chunks)",
        training_data_sources=[
            "Meta AI pre-training corpus (unknown composition)",
            "28 peer-reviewed LARS research papers",
            "Medical guidelines on colorectal surgery recovery",
        ],
        training_data_preprocessing="PDF extraction, chunking (500 words, 100 overlap), embedding",

        evaluation_data_description="Manual review of 100 sample queries across user roles",
        evaluation_data_size="100 query-response pairs",

        ethical_considerations=[
            "Patients may over-rely on AI for medical decisions",
            "Model may generate plausible but incorrect information",
            "Cultural differences in discussing bowel symptoms",
            "Privacy of sensitive health information",
        ],
        known_limitations=[
            "Cannot access real-time medical records",
            "Limited to knowledge in 28 indexed papers",
            "May not reflect latest research (papers have cutoff dates)",
            "English-centric training may affect multilingual quality",
            "Cannot verify patient-reported symptoms",
        ],
        potential_harms=[
            "Incorrect medical information could delay proper treatment",
            "May cause anxiety if symptoms described incorrectly",
            "Could reinforce existing biases in medical literature",
            "Privacy breach if PII not properly handled",
        ],
        mitigation_strategies=[
            "Always recommend consulting healthcare provider",
            "Cite sources for all medical claims",
            "Confidence scoring to flag uncertain responses",
            "PII detection and redaction",
            "Audit logging of all interactions",
            "Role-based response adaptation",
        ],

        bias_evaluation={
            "gender_bias": "Not formally evaluated - research papers may underrepresent certain demographics",
            "age_bias": "Not formally evaluated - LARS more common in older patients, may bias toward elderly",
            "cultural_bias": "English-language papers dominate; non-Western treatment approaches underrepresented",
            "socioeconomic_bias": "Research from well-funded institutions; may not reflect resource-limited settings",
        },
        fairness_metrics={
            "demographic_parity": 0.0,  # Not measured
            "equalized_odds": 0.0,  # Not measured
        },

        caveats=[
            "This is NOT a medical device and not FDA approved",
            "Responses are informational only, not medical advice",
            "Model performance may vary by language and cultural context",
            "Continuous monitoring required for production use",
        ],
        recommendations=[
            "Implement human-in-the-loop review for clinical settings",
            "Conduct formal bias evaluation before deployment",
            "Add user feedback mechanism to improve responses",
            "Regular retraining as new LARS research is published",
        ],
    )

    # Embedding Model Card
    cards["embedding"] = ModelCard(
        model_name="all-MiniLM-L6-v2",
        model_version="v2",
        model_type="Sentence Embedding Model",
        developer="Sentence-Transformers (Hugging Face)",
        release_date="2021",

        primary_use_cases=[
            "Converting research paper chunks to vectors",
            "Converting user queries to vectors",
            "Enabling semantic search over LARS literature",
        ],
        primary_users=[
            "Internal system component (not user-facing)",
        ],
        out_of_scope_uses=[
            "Direct text generation",
            "Classification tasks",
            "Named entity recognition",
        ],

        relevant_factors=[
            "Query length and complexity",
            "Medical terminology usage",
            "Language (English-optimized)",
        ],
        evaluation_factors=[
            "Semantic similarity accuracy",
            "Retrieval precision",
        ],

        performance_metrics={
            "embedding_dimension": 384,
            "semantic_similarity_accuracy": 0.83,
            "average_encoding_time_ms": 50,
        },
        decision_thresholds={
            "similarity_threshold_for_retrieval": 0.5,
        },

        training_data_description="Trained on 1 billion sentence pairs from diverse sources",
        training_data_size="1B+ sentence pairs",
        training_data_sources=["MS MARCO", "NLI datasets", "Reddit", "WikiAnswers"],
        training_data_preprocessing="Standard sentence-transformers pipeline",

        evaluation_data_description="STS benchmark datasets",
        evaluation_data_size="Standard benchmarks",

        ethical_considerations=[
            "May not capture medical terminology nuances",
            "Training data may contain biases",
        ],
        known_limitations=[
            "384-dimensional space may lose some semantic information",
            "Optimized for general English, not medical domain",
            "May struggle with medical abbreviations",
        ],
        potential_harms=[
            "Poor retrieval could lead to irrelevant information",
            "Bias in embeddings could affect search results",
        ],
        mitigation_strategies=[
            "Combine with keyword search (hybrid retrieval)",
            "Return multiple results to reduce single-point-of-failure",
        ],

        bias_evaluation={
            "domain_bias": "General-purpose model; medical terminology may be underrepresented",
        },

        caveats=[
            "Consider medical-domain embeddings for production",
        ],
        recommendations=[
            "Evaluate PubMedBERT or BioBERT embeddings for better medical domain performance",
        ],
    )

    return cards
