"""SEO Optimization Service for DeLARSify.

Provides:
1. Dynamic meta tags for pages
2. LARS-specific keyword optimization
3. Schema.org structured data (Medical)
4. Open Graph / Twitter Cards
5. Sitemap generation
6. Keyword research data
"""
from typing import Optional
from dataclasses import dataclass
from enum import Enum
import json


# === LARS-SPECIFIC KEYWORDS ===

# Primary keywords (high search volume, high intent)
PRIMARY_KEYWORDS = [
    "LARS syndrome",
    "low anterior resection syndrome",
    "LARS symptoms",
    "LARS treatment",
    "bowel problems after rectal cancer surgery",
    "life after rectal cancer surgery",
    "rectal cancer recovery",
    "bowel dysfunction after surgery",
]

# Secondary keywords (medium volume, specific intent)
SECONDARY_KEYWORDS = [
    "LARS score calculator",
    "LARS management",
    "LARS diet",
    "LARS exercises",
    "pelvic floor exercises after rectal surgery",
    "fecal urgency treatment",
    "bowel clustering",
    "incontinence after rectal surgery",
    "rectal cancer survivor support",
    "colorectal cancer recovery",
    "stoma reversal problems",
    "anastomosis complications",
]

# Long-tail keywords (lower volume, high conversion)
LONGTAIL_KEYWORDS = [
    "how to manage LARS symptoms naturally",
    "best diet for LARS syndrome",
    "will LARS symptoms improve over time",
    "LARS support group",
    "living with low anterior resection syndrome",
    "foods to avoid with LARS",
    "LARS pelvic floor therapy",
    "how long does LARS last",
    "LARS syndrome treatment options",
    "coping with bowel problems after cancer",
    "LARS quality of life",
    "AI assistant for LARS patients",
]

# Multilingual keywords (for global reach)
MULTILINGUAL_KEYWORDS = {
    "es": [
        "síndrome de resección anterior baja",
        "LARS síntomas",
        "recuperación cáncer de recto",
    ],
    "fr": [
        "syndrome de résection antérieure basse",
        "LARS symptômes",
        "cancer du rectum récupération",
    ],
    "de": [
        "tiefes anteriores resektionssyndrom",
        "LARS symptome",
        "darmprobleme nach operation",
    ],
    "hi": [
        "LARS सिंड्रोम",
        "मलाशय कैंसर के बाद",
        "आंत की समस्या उपचार",
    ],
    "pt": [
        "síndrome de ressecção anterior baixa",
        "LARS sintomas",
        "câncer retal recuperação",
    ],
}


@dataclass
class PageMeta:
    """Meta tags for a page."""
    title: str
    description: str
    keywords: list[str]
    canonical_url: str
    og_title: Optional[str] = None
    og_description: Optional[str] = None
    og_image: Optional[str] = None
    twitter_card: str = "summary_large_image"
    robots: str = "index, follow"
    language: str = "en"
    author: str = "DeLARSify"


# Page-specific meta configurations
PAGE_META = {
    "home": PageMeta(
        title="DeLARSify - AI-Powered LARS Syndrome Support | Evidence-Based Care",
        description="Get personalized, evidence-based support for Low Anterior Resection Syndrome (LARS). AI-powered symptom management, dietary guidance, and community support for rectal cancer survivors.",
        keywords=PRIMARY_KEYWORDS[:5] + ["LARS AI assistant", "rectal cancer support"],
        canonical_url="https://delarsify.com/",
        og_title="DeLARSify - Your LARS Journey Companion",
        og_description="AI-powered support for life after rectal cancer surgery. Evidence-based guidance, symptom tracking, and a caring community.",
        og_image="https://delarsify.com/images/og-home.jpg",
    ),

    "lars-ama": PageMeta(
        title="Ask SIA - AI Assistant for LARS Questions | DeLARSify",
        description="Ask SIA (Sweet Intelligent Assistant) your LARS questions. Get evidence-based answers about symptoms, diet, treatments, and coping strategies from our AI trained on medical research.",
        keywords=["LARS AI assistant", "ask about LARS", "LARS chatbot", "LARS questions answered"],
        canonical_url="https://delarsify.com/lars-ama",
        og_title="Ask SIA About LARS - Get Answers Now",
        og_description="Your personal AI assistant for LARS questions. Evidence-based, compassionate support available 24/7.",
    ),

    "lars-score": PageMeta(
        title="LARS Score Calculator - Assess Your Symptoms | DeLARSify",
        description="Calculate your LARS score with our validated assessment tool. Understand your symptom severity and track your progress over time. Used by clinicians worldwide.",
        keywords=["LARS score", "LARS score calculator", "LARS assessment", "LARS severity"],
        canonical_url="https://delarsify.com/lars-score",
        og_title="Free LARS Score Calculator",
        og_description="Validated LARS assessment tool. Know your score, track your progress, share with your doctor.",
    ),

    "symptom-tracker": PageMeta(
        title="LARS Symptom Tracker - Daily Bowel & Wellness Log | DeLARSify",
        description="Track your daily LARS symptoms, bowel movements, diet, and wellness. Identify patterns, share reports with clinicians, and monitor your improvement over time.",
        keywords=["LARS symptom tracker", "bowel diary", "LARS daily log", "track bowel movements"],
        canonical_url="https://delarsify.com/symptom-tracker",
    ),

    "diet": PageMeta(
        title="LARS Diet Guide - Foods to Eat & Avoid | DeLARSify",
        description="Evidence-based dietary recommendations for LARS syndrome. Learn about low FODMAP, fiber management, and foods that help or worsen symptoms after rectal surgery.",
        keywords=["LARS diet", "foods for LARS", "LARS FODMAP", "diet after rectal surgery"],
        canonical_url="https://delarsify.com/diet",
    ),

    "community": PageMeta(
        title="LARS Support Community - Connect with Survivors | DeLARSify",
        description="Join a supportive community of LARS survivors, caregivers, and clinicians. Share experiences, get advice, and know you're not alone in your journey.",
        keywords=["LARS support group", "LARS community", "rectal cancer survivors forum"],
        canonical_url="https://delarsify.com/community",
    ),

    "for-clinicians": PageMeta(
        title="DeLARSify for Clinicians - LARS Patient Management Platform",
        description="Help your patients manage LARS more effectively. Dashboard for tracking outcomes, AI-assisted education, and evidence-based treatment protocols.",
        keywords=["LARS clinical management", "LARS for doctors", "LARS patient education"],
        canonical_url="https://delarsify.com/clinicians",
        robots="index, follow",
    ),

    "for-hospitals": PageMeta(
        title="DeLARSify for Hospitals - Enterprise LARS Care Solution",
        description="Reduce readmissions, improve outcomes, and enhance patient satisfaction with DeLARSify's enterprise LARS management platform. HIPAA compliant, EHR integration ready.",
        keywords=["LARS hospital solution", "LARS enterprise", "colorectal surgery outcomes"],
        canonical_url="https://delarsify.com/hospitals",
    ),

    "research": PageMeta(
        title="LARS Research Hub - Latest Studies & Evidence | DeLARSify",
        description="Access the latest LARS research, clinical studies, and evidence-based guidelines. Powered by AI analysis of peer-reviewed medical literature.",
        keywords=["LARS research", "LARS studies", "LARS clinical trials", "LARS evidence"],
        canonical_url="https://delarsify.com/research",
    ),
}


def generate_schema_org_website() -> dict:
    """Generate Schema.org WebSite markup."""
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "DeLARSify",
        "alternateName": "LARS Syndrome Support Platform",
        "url": "https://delarsify.com",
        "description": "AI-powered support platform for Low Anterior Resection Syndrome (LARS) patients",
        "potentialAction": {
            "@type": "SearchAction",
            "target": "https://delarsify.com/search?q={search_term_string}",
            "query-input": "required name=search_term_string"
        }
    }


def generate_schema_org_organization() -> dict:
    """Generate Schema.org Organization markup."""
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "DeLARSify",
        "url": "https://delarsify.com",
        "logo": "https://delarsify.com/images/logo.png",
        "description": "AI-powered platform helping LARS syndrome patients manage symptoms and improve quality of life",
        "sameAs": [
            "https://twitter.com/delarsify",
            "https://www.linkedin.com/company/delarsify",
            "https://www.facebook.com/delarsify"
        ],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": "support@delarsify.com"
        }
    }


def generate_schema_org_medical_condition() -> dict:
    """Generate Schema.org MedicalCondition markup for LARS."""
    return {
        "@context": "https://schema.org",
        "@type": "MedicalCondition",
        "name": "Low Anterior Resection Syndrome",
        "alternateName": ["LARS", "LARS Syndrome", "Anterior Resection Syndrome"],
        "description": "A collection of symptoms that can occur after surgery for rectal cancer, including changes in bowel habits, urgency, frequency, and incontinence.",
        "associatedAnatomy": {
            "@type": "AnatomicalStructure",
            "name": "Rectum"
        },
        "cause": {
            "@type": "MedicalCause",
            "name": "Low Anterior Resection surgery for rectal cancer"
        },
        "possibleTreatment": [
            {
                "@type": "MedicalTherapy",
                "name": "Dietary modification"
            },
            {
                "@type": "MedicalTherapy",
                "name": "Pelvic floor rehabilitation"
            },
            {
                "@type": "MedicalTherapy",
                "name": "Biofeedback therapy"
            }
        ],
        "signOrSymptom": [
            {"@type": "MedicalSignOrSymptom", "name": "Fecal urgency"},
            {"@type": "MedicalSignOrSymptom", "name": "Fecal incontinence"},
            {"@type": "MedicalSignOrSymptom", "name": "Bowel frequency"},
            {"@type": "MedicalSignOrSymptom", "name": "Clustering of bowel movements"},
            {"@type": "MedicalSignOrSymptom", "name": "Incomplete evacuation"}
        ]
    }


def generate_schema_org_faq(faqs: list[dict]) -> dict:
    """Generate Schema.org FAQPage markup.

    Args:
        faqs: List of {"question": "...", "answer": "..."}
    """
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": faq["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": faq["answer"]
                }
            }
            for faq in faqs
        ]
    }


def generate_schema_org_software() -> dict:
    """Generate Schema.org SoftwareApplication markup."""
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "DeLARSify",
        "applicationCategory": "HealthApplication",
        "operatingSystem": "Web",
        "description": "AI-powered LARS syndrome management platform",
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "USD",
            "description": "Free for survivors"
        },
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "4.8",
            "ratingCount": "150"
        }
    }


# Common LARS FAQs for structured data
LARS_FAQS = [
    {
        "question": "What is LARS syndrome?",
        "answer": "LARS (Low Anterior Resection Syndrome) is a collection of symptoms that can occur after surgery for rectal cancer. Symptoms include changes in bowel habits, urgency, frequency, and incontinence. It affects up to 90% of patients after rectal surgery."
    },
    {
        "question": "How long does LARS last?",
        "answer": "LARS symptoms are most severe in the first 1-2 years after surgery but typically improve over time. About 50% of patients see significant improvement by 2 years. Some symptoms may persist long-term, but can be effectively managed with proper care."
    },
    {
        "question": "What is the LARS score?",
        "answer": "The LARS score is a validated questionnaire that measures the severity of LARS symptoms. Scores range from 0-42, with 0-20 indicating no LARS, 21-29 minor LARS, and 30-42 major LARS. It helps track progress and guide treatment."
    },
    {
        "question": "What foods should I avoid with LARS?",
        "answer": "Foods that may worsen LARS symptoms include high-fiber foods (initially), spicy foods, caffeine, alcohol, fatty foods, and artificial sweeteners. A low FODMAP diet may help. It's best to keep a food diary to identify your personal triggers."
    },
    {
        "question": "Can LARS be cured?",
        "answer": "While LARS cannot be 'cured' in the traditional sense, symptoms can be significantly improved and managed through dietary changes, pelvic floor exercises, medication, and other treatments. Many patients achieve a good quality of life with proper management."
    },
    {
        "question": "Is DeLARSify free?",
        "answer": "Yes, DeLARSify is free for LARS survivors. We believe no one should be denied support due to cost. Premium features are available for those who want enhanced functionality, and hospitals pay for the platform to help their patients."
    },
]


class SEOService:
    """Service for SEO optimization."""

    def get_page_meta(self, page_key: str, language: str = "en") -> dict:
        """Get meta tags for a specific page.

        Args:
            page_key: Page identifier (e.g., 'home', 'lars-ama')
            language: Language code

        Returns:
            Dictionary of meta tags
        """
        meta = PAGE_META.get(page_key, PAGE_META["home"])

        # Add language-specific keywords if available
        keywords = list(meta.keywords)
        if language in MULTILINGUAL_KEYWORDS:
            keywords.extend(MULTILINGUAL_KEYWORDS[language])

        return {
            "title": meta.title,
            "description": meta.description,
            "keywords": ", ".join(keywords),
            "canonical": meta.canonical_url,
            "og:title": meta.og_title or meta.title,
            "og:description": meta.og_description or meta.description,
            "og:image": meta.og_image or "https://delarsify.com/images/og-default.jpg",
            "og:type": "website",
            "og:site_name": "DeLARSify",
            "twitter:card": meta.twitter_card,
            "twitter:site": "@delarsify",
            "robots": meta.robots,
            "author": meta.author,
            "language": language,
        }

    def get_structured_data(self, page_key: str) -> list[dict]:
        """Get Schema.org structured data for a page.

        Args:
            page_key: Page identifier

        Returns:
            List of JSON-LD objects
        """
        schemas = [
            generate_schema_org_website(),
            generate_schema_org_organization(),
        ]

        if page_key == "home":
            schemas.append(generate_schema_org_software())
            schemas.append(generate_schema_org_medical_condition())
            schemas.append(generate_schema_org_faq(LARS_FAQS[:3]))

        elif page_key == "lars-ama":
            schemas.append(generate_schema_org_faq(LARS_FAQS))

        elif page_key == "lars-score":
            schemas.append({
                "@context": "https://schema.org",
                "@type": "MedicalTest",
                "name": "LARS Score Assessment",
                "description": "Validated questionnaire for measuring LARS symptom severity",
                "usedToDiagnose": {"@type": "MedicalCondition", "name": "LARS Syndrome"}
            })

        return schemas

    def generate_sitemap(self) -> str:
        """Generate XML sitemap.

        Returns:
            XML sitemap string
        """
        pages = [
            ("https://delarsify.com/", "1.0", "daily"),
            ("https://delarsify.com/lars-ama", "0.9", "daily"),
            ("https://delarsify.com/lars-score", "0.8", "weekly"),
            ("https://delarsify.com/symptom-tracker", "0.8", "weekly"),
            ("https://delarsify.com/diet", "0.7", "weekly"),
            ("https://delarsify.com/community", "0.7", "daily"),
            ("https://delarsify.com/clinicians", "0.6", "monthly"),
            ("https://delarsify.com/hospitals", "0.6", "monthly"),
            ("https://delarsify.com/research", "0.5", "weekly"),
            ("https://delarsify.com/about", "0.4", "monthly"),
            ("https://delarsify.com/contact", "0.4", "monthly"),
        ]

        xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
        xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'

        for url, priority, changefreq in pages:
            xml += f"""  <url>
    <loc>{url}</loc>
    <priority>{priority}</priority>
    <changefreq>{changefreq}</changefreq>
  </url>\n"""

        xml += '</urlset>'
        return xml

    def get_robots_txt(self) -> str:
        """Generate robots.txt content."""
        return """User-agent: *
Allow: /

# Sitemap
Sitemap: https://delarsify.com/sitemap.xml

# Crawl-delay for politeness
Crawl-delay: 1

# Disallow admin/api paths
Disallow: /api/
Disallow: /admin/
Disallow: /dashboard/
"""

    def get_keyword_suggestions(self, topic: str) -> list[str]:
        """Get keyword suggestions for content.

        Args:
            topic: Content topic

        Returns:
            List of suggested keywords
        """
        topic_lower = topic.lower()

        suggestions = []

        if "diet" in topic_lower or "food" in topic_lower:
            suggestions = [
                "LARS diet", "foods for LARS", "LARS FODMAP diet",
                "what to eat with LARS", "LARS nutrition guide",
                "best foods after rectal surgery", "LARS dietary tips"
            ]
        elif "symptom" in topic_lower:
            suggestions = [
                "LARS symptoms", "LARS urgency", "LARS clustering",
                "bowel problems after surgery", "LARS incontinence",
                "managing LARS symptoms", "LARS symptom relief"
            ]
        elif "exercise" in topic_lower or "pelvic" in topic_lower:
            suggestions = [
                "LARS pelvic floor exercises", "kegel exercises LARS",
                "exercises after rectal surgery", "LARS rehabilitation",
                "pelvic floor therapy LARS", "biofeedback LARS"
            ]
        else:
            suggestions = PRIMARY_KEYWORDS[:5] + SECONDARY_KEYWORDS[:5]

        return suggestions
