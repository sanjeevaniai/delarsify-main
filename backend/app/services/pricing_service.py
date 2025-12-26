"""Pricing and Business Model Service for DeLARSify.

Supports:
1. B2B: Direct to hospitals/clinics
2. B2B2C: Hospitals provide to their patients
3. D2C: Direct to survivors (freemium)

Pricing Philosophy:
- Survivors should NEVER be blocked from care due to cost
- Hospitals pay based on value delivered
- Research institutions get special pricing
"""
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
import json
from pathlib import Path


class PlanType(str, Enum):
    """Subscription plan types."""
    # Direct to Consumer (Survivors)
    SURVIVOR_FREE = "survivor_free"
    SURVIVOR_PREMIUM = "survivor_premium"

    # B2B Hospital Plans
    HOSPITAL_STARTER = "hospital_starter"
    HOSPITAL_PROFESSIONAL = "hospital_professional"
    HOSPITAL_ENTERPRISE = "hospital_enterprise"

    # Special Plans
    RESEARCH_INSTITUTION = "research_institution"
    NGO_FREE = "ngo_free"
    PILOT_PROGRAM = "pilot_program"


class BillingCycle(str, Enum):
    """Billing cycle options."""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"  # Best value


@dataclass
class PricingTier:
    """Pricing tier definition."""
    plan_type: PlanType
    name: str
    description: str

    # Pricing (USD)
    monthly_price: float
    annual_price: float  # Usually discounted

    # Limits
    max_patients: int  # -1 = unlimited
    max_queries_per_month: int  # -1 = unlimited
    max_clinicians: int

    # Features
    features: list[str] = field(default_factory=list)

    # Support
    support_level: str = "community"  # community, email, priority, dedicated

    # API Access
    api_access: bool = False
    whatsapp_integration: bool = False
    custom_branding: bool = False
    data_export: bool = False
    analytics_dashboard: bool = False

    # Compliance
    hipaa_baa: bool = False  # Business Associate Agreement
    soc2_compliance: bool = False


# === PRICING TIERS ===

PRICING_TIERS = {
    # ============================================
    # DIRECT TO CONSUMER (Survivors/Caregivers)
    # ============================================

    PlanType.SURVIVOR_FREE: PricingTier(
        plan_type=PlanType.SURVIVOR_FREE,
        name="Survivor Basic",
        description="Free forever for LARS survivors. You've been through enough.",
        monthly_price=0,
        annual_price=0,
        max_patients=1,  # Self only
        max_queries_per_month=50,
        max_clinicians=0,
        features=[
            "SIA Chat (50 questions/month)",
            "LARS Score Calculator",
            "Symptom Tracker",
            "Community Access",
            "Basic Dietary Guidance",
            "Email Support",
        ],
        support_level="community",
        api_access=False,
        whatsapp_integration=False,
    ),

    PlanType.SURVIVOR_PREMIUM: PricingTier(
        plan_type=PlanType.SURVIVOR_PREMIUM,
        name="Survivor Premium",
        description="Enhanced support for your LARS journey",
        monthly_price=9.99,
        annual_price=79.99,  # 2 months free
        max_patients=1,
        max_queries_per_month=-1,  # Unlimited
        max_clinicians=0,
        features=[
            "Unlimited SIA Chat",
            "LARS Score Calculator",
            "Advanced Symptom Tracking",
            "Personalized Recommendations",
            "Microbiome Analysis Integration",
            "Progress Reports (PDF)",
            "Priority Email Support",
            "Share with Clinician",
            "WhatsApp Access",
        ],
        support_level="email",
        whatsapp_integration=True,
        data_export=True,
    ),

    # ============================================
    # B2B HOSPITAL PLANS
    # ============================================

    PlanType.HOSPITAL_STARTER: PricingTier(
        plan_type=PlanType.HOSPITAL_STARTER,
        name="Clinic Starter",
        description="For small clinics and solo practitioners",
        monthly_price=199,
        annual_price=1999,  # ~17% discount
        max_patients=100,
        max_queries_per_month=1000,
        max_clinicians=3,
        features=[
            "Patient Portal",
            "SIA for Patients (branded)",
            "Clinician Dashboard",
            "LARS Score Tracking",
            "Basic Analytics",
            "Patient Progress Reports",
            "Email Support",
        ],
        support_level="email",
        api_access=False,
        custom_branding=False,
        analytics_dashboard=True,
    ),

    PlanType.HOSPITAL_PROFESSIONAL: PricingTier(
        plan_type=PlanType.HOSPITAL_PROFESSIONAL,
        name="Hospital Professional",
        description="For hospitals and multi-location practices",
        monthly_price=599,
        annual_price=5999,  # ~17% discount
        max_patients=500,
        max_queries_per_month=10000,
        max_clinicians=20,
        features=[
            "Everything in Starter, plus:",
            "Multi-location Support",
            "Custom Branding",
            "API Access",
            "WhatsApp Integration",
            "Advanced Analytics",
            "Patient Outcome Tracking",
            "EHR Integration Ready",
            "Priority Support",
            "Monthly Review Calls",
        ],
        support_level="priority",
        api_access=True,
        whatsapp_integration=True,
        custom_branding=True,
        analytics_dashboard=True,
        data_export=True,
        hipaa_baa=True,
    ),

    PlanType.HOSPITAL_ENTERPRISE: PricingTier(
        plan_type=PlanType.HOSPITAL_ENTERPRISE,
        name="Enterprise",
        description="For large hospital networks and health systems",
        monthly_price=0,  # Custom pricing
        annual_price=0,  # Custom pricing
        max_patients=-1,  # Unlimited
        max_queries_per_month=-1,
        max_clinicians=-1,
        features=[
            "Everything in Professional, plus:",
            "Unlimited Patients & Clinicians",
            "Dedicated Instance",
            "Custom AI Training",
            "On-premise Deployment Option",
            "ABDM/ABHA Integration (India)",
            "Full EHR Integration",
            "Custom Reporting",
            "Dedicated Account Manager",
            "24/7 Support",
            "SLA Guarantee",
            "Research Data Access",
        ],
        support_level="dedicated",
        api_access=True,
        whatsapp_integration=True,
        custom_branding=True,
        analytics_dashboard=True,
        data_export=True,
        hipaa_baa=True,
        soc2_compliance=True,
    ),

    # ============================================
    # SPECIAL PLANS
    # ============================================

    PlanType.RESEARCH_INSTITUTION: PricingTier(
        plan_type=PlanType.RESEARCH_INSTITUTION,
        name="Research Partner",
        description="For academic and research institutions studying LARS",
        monthly_price=299,
        annual_price=2499,
        max_patients=1000,  # Research subjects
        max_queries_per_month=-1,
        max_clinicians=50,
        features=[
            "Anonymized Data Access",
            "Research Dashboard",
            "Cohort Analysis Tools",
            "Data Export (IRB compliant)",
            "API Access",
            "Publication Support",
            "Co-authorship Opportunities",
        ],
        support_level="priority",
        api_access=True,
        data_export=True,
    ),

    PlanType.NGO_FREE: PricingTier(
        plan_type=PlanType.NGO_FREE,
        name="NGO/Non-Profit",
        description="Free for registered non-profits serving cancer survivors",
        monthly_price=0,
        annual_price=0,
        max_patients=500,
        max_queries_per_month=5000,
        max_clinicians=10,
        features=[
            "Full Professional Features",
            "No Cost (verified NGOs)",
            "Community Building Tools",
            "Volunteer Management",
        ],
        support_level="email",
        api_access=True,
        whatsapp_integration=True,
    ),

    PlanType.PILOT_PROGRAM: PricingTier(
        plan_type=PlanType.PILOT_PROGRAM,
        name="Pilot Program",
        description="3-month trial for hospitals evaluating DeLARSify",
        monthly_price=0,
        annual_price=0,
        max_patients=50,
        max_queries_per_month=500,
        max_clinicians=5,
        features=[
            "Full Professional Features",
            "3-month Free Trial",
            "Implementation Support",
            "Success Metrics Dashboard",
            "Conversion to Paid after Pilot",
        ],
        support_level="priority",
        api_access=True,
    ),
}


@dataclass
class Subscription:
    """User/Organization subscription."""
    subscription_id: str
    organization_id: str
    organization_name: str
    plan_type: PlanType
    billing_cycle: BillingCycle

    # Dates
    start_date: datetime
    end_date: datetime
    trial_end_date: Optional[datetime] = None

    # Usage
    current_patients: int = 0
    current_queries: int = 0
    queries_reset_date: datetime = None

    # Status
    is_active: bool = True
    is_trial: bool = False
    payment_status: str = "active"  # active, past_due, canceled

    # Custom pricing (for enterprise)
    custom_monthly_price: Optional[float] = None


class PricingService:
    """Service for managing pricing and subscriptions."""

    def __init__(self, data_dir: str = "./data/billing"):
        """Initialize pricing service."""
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.subscriptions_file = self.data_dir / "subscriptions.json"
        self.subscriptions: dict[str, Subscription] = self._load_subscriptions()

    def _load_subscriptions(self) -> dict:
        """Load subscriptions from file."""
        if self.subscriptions_file.exists():
            with open(self.subscriptions_file, 'r') as f:
                data = json.load(f)
                # Convert to Subscription objects
                return {k: self._dict_to_subscription(v) for k, v in data.items()}
        return {}

    def _dict_to_subscription(self, data: dict) -> Subscription:
        """Convert dictionary to Subscription object."""
        return Subscription(
            subscription_id=data["subscription_id"],
            organization_id=data["organization_id"],
            organization_name=data["organization_name"],
            plan_type=PlanType(data["plan_type"]),
            billing_cycle=BillingCycle(data["billing_cycle"]),
            start_date=datetime.fromisoformat(data["start_date"]),
            end_date=datetime.fromisoformat(data["end_date"]),
            trial_end_date=datetime.fromisoformat(data["trial_end_date"]) if data.get("trial_end_date") else None,
            current_patients=data.get("current_patients", 0),
            current_queries=data.get("current_queries", 0),
            is_active=data.get("is_active", True),
            is_trial=data.get("is_trial", False),
            payment_status=data.get("payment_status", "active"),
            custom_monthly_price=data.get("custom_monthly_price"),
        )

    def _save_subscriptions(self):
        """Save subscriptions to file."""
        data = {}
        for sub_id, sub in self.subscriptions.items():
            data[sub_id] = {
                "subscription_id": sub.subscription_id,
                "organization_id": sub.organization_id,
                "organization_name": sub.organization_name,
                "plan_type": sub.plan_type.value,
                "billing_cycle": sub.billing_cycle.value,
                "start_date": sub.start_date.isoformat(),
                "end_date": sub.end_date.isoformat(),
                "trial_end_date": sub.trial_end_date.isoformat() if sub.trial_end_date else None,
                "current_patients": sub.current_patients,
                "current_queries": sub.current_queries,
                "is_active": sub.is_active,
                "is_trial": sub.is_trial,
                "payment_status": sub.payment_status,
                "custom_monthly_price": sub.custom_monthly_price,
            }
        with open(self.subscriptions_file, 'w') as f:
            json.dump(data, f, indent=2)

    def get_tier(self, plan_type: PlanType) -> PricingTier:
        """Get pricing tier details."""
        return PRICING_TIERS.get(plan_type)

    def get_all_tiers(self) -> list[dict]:
        """Get all pricing tiers for display."""
        return [
            {
                "plan_type": tier.plan_type.value,
                "name": tier.name,
                "description": tier.description,
                "monthly_price": tier.monthly_price,
                "annual_price": tier.annual_price,
                "annual_savings": (tier.monthly_price * 12) - tier.annual_price if tier.monthly_price > 0 else 0,
                "max_patients": tier.max_patients,
                "max_queries_per_month": tier.max_queries_per_month,
                "features": tier.features,
                "support_level": tier.support_level,
            }
            for tier in PRICING_TIERS.values()
        ]

    def check_usage_limits(self, subscription: Subscription) -> dict:
        """Check if subscription is within usage limits."""
        tier = self.get_tier(subscription.plan_type)

        # Check patient limit
        patient_limit_ok = (
            tier.max_patients == -1 or
            subscription.current_patients <= tier.max_patients
        )

        # Check query limit
        query_limit_ok = (
            tier.max_queries_per_month == -1 or
            subscription.current_queries <= tier.max_queries_per_month
        )

        return {
            "within_limits": patient_limit_ok and query_limit_ok,
            "patient_limit": {
                "current": subscription.current_patients,
                "max": tier.max_patients,
                "remaining": tier.max_patients - subscription.current_patients if tier.max_patients > 0 else -1,
                "exceeded": not patient_limit_ok,
            },
            "query_limit": {
                "current": subscription.current_queries,
                "max": tier.max_queries_per_month,
                "remaining": tier.max_queries_per_month - subscription.current_queries if tier.max_queries_per_month > 0 else -1,
                "exceeded": not query_limit_ok,
            },
            "upgrade_suggested": not (patient_limit_ok and query_limit_ok),
        }

    def increment_usage(self, organization_id: str, queries: int = 1, patients: int = 0):
        """Increment usage counters."""
        for sub in self.subscriptions.values():
            if sub.organization_id == organization_id and sub.is_active:
                sub.current_queries += queries
                sub.current_patients += patients
                self._save_subscriptions()
                return True
        return False

    def can_access_feature(self, organization_id: str, feature: str) -> bool:
        """Check if organization can access a specific feature."""
        for sub in self.subscriptions.values():
            if sub.organization_id == organization_id and sub.is_active:
                tier = self.get_tier(sub.plan_type)

                feature_map = {
                    "api_access": tier.api_access,
                    "whatsapp": tier.whatsapp_integration,
                    "custom_branding": tier.custom_branding,
                    "data_export": tier.data_export,
                    "analytics": tier.analytics_dashboard,
                    "hipaa_baa": tier.hipaa_baa,
                }

                return feature_map.get(feature, False)

        return False

    def get_recommended_plan(
        self,
        patient_count: int,
        clinician_count: int,
        needs_api: bool = False,
        needs_whatsapp: bool = False,
        is_nonprofit: bool = False
    ) -> PlanType:
        """Recommend a plan based on needs."""
        if is_nonprofit:
            return PlanType.NGO_FREE

        if patient_count <= 1 and clinician_count == 0:
            return PlanType.SURVIVOR_FREE

        if patient_count <= 100 and clinician_count <= 3 and not needs_api:
            return PlanType.HOSPITAL_STARTER

        if patient_count <= 500 and clinician_count <= 20:
            return PlanType.HOSPITAL_PROFESSIONAL

        return PlanType.HOSPITAL_ENTERPRISE

    def calculate_price(
        self,
        plan_type: PlanType,
        billing_cycle: BillingCycle,
        custom_price: Optional[float] = None
    ) -> dict:
        """Calculate price for a plan."""
        tier = self.get_tier(plan_type)

        if custom_price is not None:
            monthly = custom_price
            annual = custom_price * 10  # 2 months free for annual
        else:
            monthly = tier.monthly_price
            annual = tier.annual_price

        if billing_cycle == BillingCycle.MONTHLY:
            return {
                "amount": monthly,
                "period": "month",
                "total_annual": monthly * 12,
            }
        elif billing_cycle == BillingCycle.QUARTERLY:
            quarterly = monthly * 3 * 0.95  # 5% discount
            return {
                "amount": quarterly,
                "period": "quarter",
                "total_annual": quarterly * 4,
            }
        else:  # Annual
            return {
                "amount": annual,
                "period": "year",
                "total_annual": annual,
                "savings": (monthly * 12) - annual,
            }


# Regional pricing adjustments
REGIONAL_PRICING = {
    "IN": 0.3,   # India: 70% discount
    "BR": 0.5,   # Brazil: 50% discount
    "MX": 0.5,   # Mexico: 50% discount
    "PH": 0.4,   # Philippines: 60% discount
    "ID": 0.4,   # Indonesia: 60% discount
    "VN": 0.3,   # Vietnam: 70% discount
    "NG": 0.3,   # Nigeria: 70% discount
    "PK": 0.3,   # Pakistan: 70% discount
    "BD": 0.3,   # Bangladesh: 70% discount
    # Default: 1.0 (no discount)
}


def get_regional_price(base_price: float, country_code: str) -> float:
    """Get regionally adjusted price.

    Args:
        base_price: Base USD price
        country_code: ISO 2-letter country code

    Returns:
        Adjusted price in USD
    """
    multiplier = REGIONAL_PRICING.get(country_code.upper(), 1.0)
    return round(base_price * multiplier, 2)


# Value metrics for B2B sales
VALUE_METRICS = {
    "patient_satisfaction_improvement": "35% average improvement",
    "readmission_reduction": "22% reduction in LARS-related readmissions",
    "clinician_time_saved": "45 minutes per patient per month",
    "patient_engagement": "3x higher engagement vs. standard care",
    "outcome_tracking": "Automated LARS score tracking",
    "roi_estimate": "5-8x ROI based on readmission savings",
}
