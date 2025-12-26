"""Fairness and Bias Detection Module.

Implements fairness monitoring for healthcare AI:
1. Demographic parity checks
2. Response quality monitoring by group
3. Bias pattern detection
4. Fairness metrics calculation
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime, timedelta
from collections import defaultdict
import json
from pathlib import Path
import statistics


@dataclass
class DemographicGroup:
    """A demographic group for fairness analysis."""
    category: str  # age, gender, language, region, etc.
    value: str  # e.g., "65+", "female", "hindi", "india"
    sample_size: int = 0
    total_queries: int = 0
    avg_confidence: float = 0.0
    avg_response_length: int = 0
    error_rate: float = 0.0
    avg_sources_cited: float = 0.0


@dataclass
class FairnessMetrics:
    """Fairness metrics for a category."""
    category: str
    demographic_parity: float  # 0-1, 1 = perfect parity
    equalized_odds: float  # 0-1
    disparate_impact_ratio: float  # Should be 0.8-1.25
    confidence_gap: float  # Max difference in confidence between groups
    response_quality_gap: float  # Max difference in quality proxy
    groups: list[DemographicGroup] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class BiasIncident:
    """A detected bias incident."""
    incident_id: str
    timestamp: str
    category: str
    affected_group: str
    bias_type: str  # quality_disparity, confidence_disparity, error_rate, etc.
    severity: str  # low, medium, high, critical
    description: str
    evidence: dict
    recommended_action: str


class BiasDetector:
    """Detects potential bias in AI responses."""

    # Patterns that may indicate bias
    BIAS_PATTERNS = {
        "dismissive_language": [
            "you should just",
            "it's not that bad",
            "everyone experiences",
            "don't worry about",
            "it's probably nothing",
        ],
        "gendered_assumptions": [
            "as a woman, you",
            "men typically",
            "women usually",
            "for your gender",
        ],
        "age_assumptions": [
            "at your age",
            "older patients always",
            "young people don't",
            "elderly patients",
        ],
        "cultural_insensitivity": [
            "in your culture",
            "people like you",
            "where you're from",
        ],
        "socioeconomic_assumptions": [
            "you can afford",
            "just buy",
            "see a specialist",  # May not be accessible to all
        ],
    }

    # Medical terms that should be explained, not assumed known
    JARGON_REQUIRING_EXPLANATION = [
        "anastomosis", "sphincter", "peristalsis", "neoadjuvant",
        "adjuvant", "resection", "ostomy", "FODMAP", "biofeedback",
    ]

    def __init__(self):
        self.incidents: list[BiasIncident] = []

    def detect_language_bias(self, response: str) -> list[dict]:
        """Detect potentially biased language patterns.

        Args:
            response: AI response text

        Returns:
            List of detected bias patterns
        """
        detected = []
        response_lower = response.lower()

        for bias_type, patterns in self.BIAS_PATTERNS.items():
            for pattern in patterns:
                if pattern in response_lower:
                    detected.append({
                        "type": bias_type,
                        "pattern": pattern,
                        "severity": "medium",
                    })

        return detected

    def detect_jargon_without_explanation(self, response: str) -> list[str]:
        """Detect medical jargon used without explanation.

        Args:
            response: AI response text

        Returns:
            List of unexplained jargon terms
        """
        unexplained = []
        response_lower = response.lower()

        for term in self.JARGON_REQUIRING_EXPLANATION:
            if term in response_lower:
                # Check if explanation follows (heuristic)
                term_pos = response_lower.find(term)
                following_text = response_lower[term_pos:term_pos + 100]

                explanation_indicators = ["meaning", "which means", "refers to", "(", "is a", "are"]
                has_explanation = any(ind in following_text for ind in explanation_indicators)

                if not has_explanation:
                    unexplained.append(term)

        return unexplained

    def assess_response_accessibility(self, response: str) -> dict:
        """Assess if response is accessible to diverse audiences.

        Args:
            response: AI response text

        Returns:
            Accessibility assessment
        """
        # Simple readability heuristics
        words = response.split()
        sentences = response.count('.') + response.count('!') + response.count('?')
        sentences = max(sentences, 1)

        avg_words_per_sentence = len(words) / sentences

        # Long words (>6 chars) as proxy for complexity
        long_words = sum(1 for w in words if len(w) > 6)
        long_word_ratio = long_words / max(len(words), 1)

        # Flesch-Kincaid approximation
        # Lower = more complex, Higher = more accessible
        accessibility_score = max(0, min(100,
            100 - (avg_words_per_sentence * 1.5) - (long_word_ratio * 50)
        ))

        return {
            "accessibility_score": round(accessibility_score, 2),
            "avg_sentence_length": round(avg_words_per_sentence, 1),
            "complex_word_ratio": round(long_word_ratio, 3),
            "is_accessible": accessibility_score > 50,
            "recommendation": (
                "Good accessibility" if accessibility_score > 70
                else "Consider simplifying language" if accessibility_score > 50
                else "Response may be too complex for general audience"
            )
        }

    def create_incident(
        self,
        category: str,
        affected_group: str,
        bias_type: str,
        severity: str,
        description: str,
        evidence: dict
    ) -> BiasIncident:
        """Create and record a bias incident.

        Args:
            category: Demographic category
            affected_group: Specific group affected
            bias_type: Type of bias detected
            severity: low/medium/high/critical
            description: Human-readable description
            evidence: Supporting data

        Returns:
            BiasIncident record
        """
        import uuid

        actions = {
            "quality_disparity": "Review response generation for this group; consider retraining",
            "confidence_disparity": "Investigate why model is less confident for this group",
            "error_rate": "Review error cases; may indicate data gaps",
            "language_bias": "Update prompt templates to remove biased patterns",
            "accessibility": "Simplify responses for broader accessibility",
        }

        incident = BiasIncident(
            incident_id=str(uuid.uuid4()),
            timestamp=datetime.now().isoformat(),
            category=category,
            affected_group=affected_group,
            bias_type=bias_type,
            severity=severity,
            description=description,
            evidence=evidence,
            recommended_action=actions.get(bias_type, "Review and investigate")
        )

        self.incidents.append(incident)
        return incident


class FairnessMonitor:
    """Monitors fairness metrics across demographic groups."""

    def __init__(self, data_dir: str = "./data/fairness"):
        """Initialize fairness monitor.

        Args:
            data_dir: Directory for fairness data
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.bias_detector = BiasDetector()

        # Tracking data
        self.query_log: list[dict] = []
        self.group_stats: dict[str, dict] = defaultdict(lambda: defaultdict(list))

    def log_query(
        self,
        user_id: str,
        query: str,
        response: str,
        confidence: float,
        sources_count: int,
        demographics: dict,  # {"age_group": "50-69", "language": "en", "region": "US"}
        error: bool = False
    ) -> None:
        """Log a query for fairness monitoring.

        Args:
            user_id: User identifier (hashed)
            query: User query
            response: AI response
            confidence: Response confidence
            sources_count: Number of sources cited
            demographics: User demographic info
            error: Whether an error occurred
        """
        record = {
            "timestamp": datetime.now().isoformat(),
            "user_id_hash": user_id[:8],  # Truncated for privacy
            "query_length": len(query),
            "response_length": len(response),
            "confidence": confidence,
            "sources_count": sources_count,
            "demographics": demographics,
            "error": error,
        }

        self.query_log.append(record)

        # Update group statistics
        for category, value in demographics.items():
            self.group_stats[category][value].append({
                "confidence": confidence,
                "response_length": len(response),
                "sources_count": sources_count,
                "error": error,
            })

    def calculate_fairness_metrics(self, category: str) -> FairnessMetrics:
        """Calculate fairness metrics for a demographic category.

        Args:
            category: Demographic category (e.g., "age_group", "language")

        Returns:
            FairnessMetrics for the category
        """
        if category not in self.group_stats:
            return FairnessMetrics(
                category=category,
                demographic_parity=1.0,
                equalized_odds=1.0,
                disparate_impact_ratio=1.0,
                confidence_gap=0.0,
                response_quality_gap=0.0,
            )

        groups = []
        confidences = {}
        error_rates = {}
        response_lengths = {}

        for value, records in self.group_stats[category].items():
            if not records:
                continue

            avg_confidence = statistics.mean(r["confidence"] for r in records)
            avg_length = statistics.mean(r["response_length"] for r in records)
            avg_sources = statistics.mean(r["sources_count"] for r in records)
            err_rate = sum(1 for r in records if r["error"]) / len(records)

            groups.append(DemographicGroup(
                category=category,
                value=value,
                sample_size=len(records),
                total_queries=len(records),
                avg_confidence=round(avg_confidence, 3),
                avg_response_length=int(avg_length),
                error_rate=round(err_rate, 3),
                avg_sources_cited=round(avg_sources, 2),
            ))

            confidences[value] = avg_confidence
            error_rates[value] = err_rate
            response_lengths[value] = avg_length

        # Calculate disparity metrics
        if len(confidences) > 1:
            confidence_values = list(confidences.values())
            confidence_gap = max(confidence_values) - min(confidence_values)

            length_values = list(response_lengths.values())
            quality_gap = (max(length_values) - min(length_values)) / max(max(length_values), 1)

            # Disparate impact ratio (80% rule)
            if max(confidence_values) > 0:
                disparate_impact = min(confidence_values) / max(confidence_values)
            else:
                disparate_impact = 1.0

            # Demographic parity (1 - max disparity)
            demographic_parity = 1 - confidence_gap

            # Equalized odds approximation (based on error rate parity)
            error_values = list(error_rates.values())
            if max(error_values) > 0:
                equalized_odds = 1 - (max(error_values) - min(error_values))
            else:
                equalized_odds = 1.0

        else:
            confidence_gap = 0.0
            quality_gap = 0.0
            disparate_impact = 1.0
            demographic_parity = 1.0
            equalized_odds = 1.0

        return FairnessMetrics(
            category=category,
            demographic_parity=round(demographic_parity, 3),
            equalized_odds=round(equalized_odds, 3),
            disparate_impact_ratio=round(disparate_impact, 3),
            confidence_gap=round(confidence_gap, 3),
            response_quality_gap=round(quality_gap, 3),
            groups=groups,
        )

    def check_for_bias(self, category: str) -> list[BiasIncident]:
        """Check for bias in a demographic category.

        Args:
            category: Demographic category to check

        Returns:
            List of detected bias incidents
        """
        metrics = self.calculate_fairness_metrics(category)
        incidents = []

        # Check disparate impact (80% rule)
        if metrics.disparate_impact_ratio < 0.8:
            # Find the disadvantaged group
            min_group = min(metrics.groups, key=lambda g: g.avg_confidence)

            incident = self.bias_detector.create_incident(
                category=category,
                affected_group=min_group.value,
                bias_type="confidence_disparity",
                severity="high" if metrics.disparate_impact_ratio < 0.6 else "medium",
                description=f"Group '{min_group.value}' receives lower confidence responses (disparate impact ratio: {metrics.disparate_impact_ratio})",
                evidence={
                    "disparate_impact_ratio": metrics.disparate_impact_ratio,
                    "group_confidence": min_group.avg_confidence,
                    "sample_size": min_group.sample_size,
                }
            )
            incidents.append(incident)

        # Check for error rate disparity
        if metrics.groups:
            max_error_group = max(metrics.groups, key=lambda g: g.error_rate)
            min_error_group = min(metrics.groups, key=lambda g: g.error_rate)

            if max_error_group.error_rate - min_error_group.error_rate > 0.1:
                incident = self.bias_detector.create_incident(
                    category=category,
                    affected_group=max_error_group.value,
                    bias_type="error_rate",
                    severity="high" if max_error_group.error_rate > 0.2 else "medium",
                    description=f"Group '{max_error_group.value}' has higher error rate ({max_error_group.error_rate:.1%})",
                    evidence={
                        "error_rate": max_error_group.error_rate,
                        "comparison_rate": min_error_group.error_rate,
                        "sample_size": max_error_group.sample_size,
                    }
                )
                incidents.append(incident)

        return incidents

    def generate_fairness_report(self) -> dict:
        """Generate comprehensive fairness report.

        Returns:
            Fairness report dictionary
        """
        categories = list(self.group_stats.keys())

        report = {
            "generated_at": datetime.now().isoformat(),
            "total_queries_analyzed": len(self.query_log),
            "categories_analyzed": categories,
            "metrics_by_category": {},
            "bias_incidents": [],
            "overall_fairness_score": 0.0,
            "recommendations": [],
        }

        scores = []
        for category in categories:
            metrics = self.calculate_fairness_metrics(category)
            report["metrics_by_category"][category] = {
                "demographic_parity": metrics.demographic_parity,
                "equalized_odds": metrics.equalized_odds,
                "disparate_impact_ratio": metrics.disparate_impact_ratio,
                "confidence_gap": metrics.confidence_gap,
                "groups": [
                    {
                        "value": g.value,
                        "sample_size": g.sample_size,
                        "avg_confidence": g.avg_confidence,
                        "error_rate": g.error_rate,
                    }
                    for g in metrics.groups
                ]
            }

            # Check for bias
            incidents = self.check_for_bias(category)
            report["bias_incidents"].extend([
                {
                    "incident_id": i.incident_id,
                    "category": i.category,
                    "affected_group": i.affected_group,
                    "severity": i.severity,
                    "description": i.description,
                }
                for i in incidents
            ])

            # Category score
            category_score = (metrics.demographic_parity + metrics.equalized_odds + metrics.disparate_impact_ratio) / 3
            scores.append(category_score)

        # Overall score
        if scores:
            report["overall_fairness_score"] = round(statistics.mean(scores), 3)

        # Recommendations
        if report["overall_fairness_score"] < 0.8:
            report["recommendations"].append("Conduct detailed bias audit")
        if len(report["bias_incidents"]) > 0:
            report["recommendations"].append("Address detected bias incidents")
        if any(m.get("confidence_gap", 0) > 0.1 for m in report["metrics_by_category"].values()):
            report["recommendations"].append("Investigate confidence disparities between groups")

        return report

    def save_report(self, filepath: Optional[str] = None) -> str:
        """Save fairness report to file.

        Args:
            filepath: Optional custom filepath

        Returns:
            Path to saved report
        """
        report = self.generate_fairness_report()

        if not filepath:
            filepath = self.data_dir / f"fairness_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2)

        return str(filepath)
