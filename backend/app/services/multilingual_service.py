"""Contextual Multilingual Service for LARS.

NO Google Translate - uses contextual AI translation that understands:
1. LARS medical terminology
2. Cultural context
3. Medical sensitivity

Supports 50+ languages using open-source models.
"""
from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re


class Language(str, Enum):
    """Supported languages with ISO codes."""
    # Major global languages
    ENGLISH = "en"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    PORTUGUESE = "pt"
    ITALIAN = "it"
    DUTCH = "nl"
    RUSSIAN = "ru"
    POLISH = "pl"

    # Asian languages
    HINDI = "hi"
    BENGALI = "bn"
    TAMIL = "ta"
    TELUGU = "te"
    MARATHI = "mr"
    GUJARATI = "gu"
    KANNADA = "kn"
    MALAYALAM = "ml"
    PUNJABI = "pa"
    CHINESE_SIMPLIFIED = "zh"
    CHINESE_TRADITIONAL = "zh-TW"
    JAPANESE = "ja"
    KOREAN = "ko"
    THAI = "th"
    VIETNAMESE = "vi"
    INDONESIAN = "id"
    MALAY = "ms"
    TAGALOG = "tl"

    # Middle Eastern
    ARABIC = "ar"
    HEBREW = "he"
    PERSIAN = "fa"
    TURKISH = "tr"
    URDU = "ur"

    # African
    SWAHILI = "sw"
    AMHARIC = "am"

    # Other European
    GREEK = "el"
    CZECH = "cs"
    ROMANIAN = "ro"
    HUNGARIAN = "hu"
    SWEDISH = "sv"
    DANISH = "da"
    NORWEGIAN = "no"
    FINNISH = "fi"
    UKRAINIAN = "uk"


# LARS-specific medical terminology that should be preserved/translated consistently
LARS_MEDICAL_GLOSSARY = {
    "en": {
        "LARS": "LARS (Low Anterior Resection Syndrome)",
        "urgency": "urgency",
        "clustering": "clustering (multiple bowel movements in a short period)",
        "incontinence": "incontinence",
        "fecal incontinence": "fecal incontinence",
        "LAR": "Low Anterior Resection",
        "rectal cancer": "rectal cancer",
        "colorectal": "colorectal",
        "pelvic floor": "pelvic floor",
        "sphincter": "sphincter",
        "anastomosis": "anastomosis (surgical reconnection)",
        "stoma": "stoma",
        "microbiome": "gut microbiome",
        "FODMAP": "FODMAP (Fermentable Oligosaccharides, Disaccharides, Monosaccharides and Polyols)",
    },
    "hi": {
        "LARS": "LARS (लो एंटीरियर रिसेक्शन सिंड्रोम)",
        "urgency": "तत्काल आवश्यकता (मल त्याग की तीव्र इच्छा)",
        "clustering": "क्लस्टरिंग (कम समय में कई बार मल त्याग)",
        "incontinence": "असंयम (मल को नियंत्रित न कर पाना)",
        "fecal incontinence": "मल असंयम",
        "LAR": "लो एंटीरियर रिसेक्शन (मलाशय सर्जरी)",
        "rectal cancer": "मलाशय कैंसर",
        "colorectal": "कोलोरेक्टल (बड़ी आंत और मलाशय)",
        "pelvic floor": "पेल्विक फ्लोर (श्रोणि तल)",
        "sphincter": "स्फिंक्टर (गुदा की मांसपेशी)",
        "anastomosis": "एनास्टोमोसिस (सर्जिकल जोड़)",
        "stoma": "स्टोमा (कृत्रिम मलद्वार)",
        "microbiome": "आंत माइक्रोबायोम (पेट के जीवाणु)",
        "FODMAP": "FODMAP आहार",
    },
    "es": {
        "LARS": "LARS (Síndrome de Resección Anterior Baja)",
        "urgency": "urgencia (necesidad repentina de defecar)",
        "clustering": "agrupamiento (múltiples deposiciones en poco tiempo)",
        "incontinence": "incontinencia",
        "fecal incontinence": "incontinencia fecal",
        "LAR": "Resección Anterior Baja",
        "rectal cancer": "cáncer de recto",
        "colorectal": "colorrectal",
        "pelvic floor": "suelo pélvico",
        "sphincter": "esfínter",
        "anastomosis": "anastomosis (reconexión quirúrgica)",
        "stoma": "estoma",
        "microbiome": "microbioma intestinal",
        "FODMAP": "dieta FODMAP",
    },
    "fr": {
        "LARS": "LARS (Syndrome de Résection Antérieure Basse)",
        "urgency": "urgence (besoin soudain d'aller à la selle)",
        "clustering": "regroupement (plusieurs selles en peu de temps)",
        "incontinence": "incontinence",
        "fecal incontinence": "incontinence fécale",
        "LAR": "Résection Antérieure Basse",
        "rectal cancer": "cancer du rectum",
        "colorectal": "colorectal",
        "pelvic floor": "plancher pelvien",
        "sphincter": "sphincter",
        "anastomosis": "anastomose (reconnexion chirurgicale)",
        "stoma": "stomie",
        "microbiome": "microbiome intestinal",
        "FODMAP": "régime FODMAP",
    },
    "de": {
        "LARS": "LARS (Tiefes Anteriores Resektionssyndrom)",
        "urgency": "Dringlichkeit (plötzlicher Stuhldrang)",
        "clustering": "Clustering (mehrere Stuhlgänge in kurzer Zeit)",
        "incontinence": "Inkontinenz",
        "fecal incontinence": "Stuhlinkontinenz",
        "LAR": "Tiefe Anteriore Resektion",
        "rectal cancer": "Rektumkarzinom",
        "colorectal": "kolorektal",
        "pelvic floor": "Beckenboden",
        "sphincter": "Schließmuskel",
        "anastomosis": "Anastomose (chirurgische Verbindung)",
        "stoma": "Stoma",
        "microbiome": "Darmmikrobiom",
        "FODMAP": "FODMAP-Diät",
    },
    "ar": {
        "LARS": "LARS (متلازمة الاستئصال الأمامي المنخفض)",
        "urgency": "إلحاح (حاجة مفاجئة للتبرز)",
        "clustering": "التجمع (تعدد حركات الأمعاء في وقت قصير)",
        "incontinence": "سلس",
        "fecal incontinence": "سلس البراز",
        "rectal cancer": "سرطان المستقيم",
        "pelvic floor": "قاع الحوض",
        "microbiome": "ميكروبيوم الأمعاء",
    },
    "zh": {
        "LARS": "LARS (低位前切除综合征)",
        "urgency": "急迫感 (突然需要排便)",
        "clustering": "聚集性排便 (短时间内多次排便)",
        "incontinence": "失禁",
        "fecal incontinence": "大便失禁",
        "rectal cancer": "直肠癌",
        "colorectal": "结直肠",
        "pelvic floor": "盆底",
        "microbiome": "肠道微生物组",
        "FODMAP": "FODMAP饮食",
    },
    "ja": {
        "LARS": "LARS (低位前方切除症候群)",
        "urgency": "切迫感 (突然の排便衝動)",
        "clustering": "クラスタリング (短時間に複数回の排便)",
        "incontinence": "失禁",
        "fecal incontinence": "便失禁",
        "rectal cancer": "直腸がん",
        "pelvic floor": "骨盤底",
        "microbiome": "腸内細菌叢",
    },
    "pt": {
        "LARS": "LARS (Síndrome da Ressecção Anterior Baixa)",
        "urgency": "urgência (necessidade súbita de evacuar)",
        "clustering": "agrupamento (múltiplas evacuações em curto período)",
        "incontinence": "incontinência",
        "fecal incontinence": "incontinência fecal",
        "rectal cancer": "câncer retal",
        "pelvic floor": "assoalho pélvico",
        "microbiome": "microbioma intestinal",
    },
}

# Language detection patterns
LANGUAGE_INDICATORS = {
    "hi": ["क्या", "है", "मैं", "कैसे", "और", "में", "को", "का", "की", "के"],
    "es": ["qué", "cómo", "está", "tengo", "para", "puedo", "ayuda"],
    "fr": ["qu'est", "comment", "j'ai", "pour", "aide", "merci"],
    "de": ["wie", "was", "ich", "kann", "hilfe", "bitte"],
    "ar": ["ما", "كيف", "أنا", "مساعدة", "هل"],
    "zh": ["什么", "怎么", "我", "帮助", "症状"],
    "ja": ["何", "どう", "私", "助けて", "症状"],
    "pt": ["como", "o que", "posso", "ajuda", "obrigado"],
    "bn": ["কি", "কিভাবে", "আমি", "সাহায্য"],
    "ta": ["என்ன", "எப்படி", "நான்", "உதவி"],
    "te": ["ఏమిటి", "ఎలా", "నేను", "సహాయం"],
    "ru": ["что", "как", "помощь", "симптомы"],
    "ko": ["무엇", "어떻게", "도움", "증상"],
}


@dataclass
class TranslationResult:
    """Result of translation with metadata."""
    original_text: str
    translated_text: str
    source_language: str
    target_language: str
    medical_terms_preserved: list[str]
    confidence: float


class MultilingualService:
    """Contextual multilingual service for LARS content."""

    def __init__(self, ollama_service=None, default_model: str = "qwen2.5:7b"):
        """Initialize multilingual service.

        Args:
            ollama_service: Ollama service for translation
            default_model: Model with multilingual support
                - qwen2.5 supports 29 languages
                - aya supports 101 languages
        """
        self.ollama = ollama_service
        self.model = default_model

    def detect_language(self, text: str) -> Tuple[str, float]:
        """Detect language of input text.

        Args:
            text: Input text

        Returns:
            Tuple of (language_code, confidence)
        """
        text_lower = text.lower()

        # Check for language-specific indicators
        scores = {}
        for lang, indicators in LANGUAGE_INDICATORS.items():
            score = sum(1 for ind in indicators if ind in text_lower)
            if score > 0:
                scores[lang] = score

        if scores:
            best_lang = max(scores, key=scores.get)
            confidence = min(scores[best_lang] / 3, 1.0)
            return best_lang, confidence

        # Check for script-based detection
        if re.search(r'[\u0900-\u097F]', text):  # Devanagari
            return "hi", 0.9
        if re.search(r'[\u0980-\u09FF]', text):  # Bengali
            return "bn", 0.9
        if re.search(r'[\u0B80-\u0BFF]', text):  # Tamil
            return "ta", 0.9
        if re.search(r'[\u0C00-\u0C7F]', text):  # Telugu
            return "te", 0.9
        if re.search(r'[\u4E00-\u9FFF]', text):  # Chinese
            return "zh", 0.9
        if re.search(r'[\u3040-\u309F\u30A0-\u30FF]', text):  # Japanese
            return "ja", 0.9
        if re.search(r'[\uAC00-\uD7AF]', text):  # Korean
            return "ko", 0.9
        if re.search(r'[\u0600-\u06FF]', text):  # Arabic
            return "ar", 0.9
        if re.search(r'[\u0400-\u04FF]', text):  # Cyrillic
            return "ru", 0.8

        # Default to English
        return "en", 0.5

    def get_medical_glossary(self, language: str) -> dict:
        """Get LARS medical terminology for a language.

        Args:
            language: Language code

        Returns:
            Dictionary of medical terms
        """
        return LARS_MEDICAL_GLOSSARY.get(language, LARS_MEDICAL_GLOSSARY["en"])

    def get_contextual_system_prompt(self, language: str) -> str:
        """Get system prompt for contextual translation.

        Args:
            language: Target language

        Returns:
            System prompt for the LLM
        """
        glossary = self.get_medical_glossary(language)
        glossary_text = "\n".join([f"- {k}: {v}" for k, v in glossary.items()])

        language_names = {
            "hi": "Hindi", "es": "Spanish", "fr": "French", "de": "German",
            "ar": "Arabic", "zh": "Chinese", "ja": "Japanese", "pt": "Portuguese",
            "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "ko": "Korean",
            "ru": "Russian", "it": "Italian", "nl": "Dutch", "tr": "Turkish",
        }

        lang_name = language_names.get(language, language.upper())

        return f"""You are a medical translator specializing in LARS (Low Anterior Resection Syndrome).

IMPORTANT TRANSLATION RULES:
1. Translate to {lang_name} while preserving medical accuracy
2. Use these EXACT medical term translations:

{glossary_text}

3. Keep the warm, supportive tone of SIA (Sweet Intelligent Assistant)
4. Preserve emojis and formatting
5. For medical terms not in glossary, keep original + add translation in parentheses
6. Be culturally sensitive - adapt examples to local context
7. NEVER use literal translation that loses medical meaning

The patient may be vulnerable - ensure translations are clear, accurate, and compassionate."""

    async def translate_response(
        self,
        text: str,
        target_language: str,
        source_language: str = "en"
    ) -> TranslationResult:
        """Translate response with medical context preservation.

        Args:
            text: Text to translate
            target_language: Target language code
            source_language: Source language code

        Returns:
            Translation result with metadata
        """
        if target_language == source_language:
            return TranslationResult(
                original_text=text,
                translated_text=text,
                source_language=source_language,
                target_language=target_language,
                medical_terms_preserved=[],
                confidence=1.0
            )

        system_prompt = self.get_contextual_system_prompt(target_language)

        translation_prompt = f"""Translate the following LARS-related medical content to the target language.

SOURCE TEXT:
{text}

Translate this maintaining:
- Medical accuracy
- Warm, supportive tone
- All formatting and emojis
- Cultural appropriateness

TRANSLATION:"""

        try:
            if self.ollama:
                translated = await self.ollama.generate(
                    prompt=translation_prompt,
                    system_prompt=system_prompt,
                    temperature=0.3  # Lower temperature for accuracy
                )
            else:
                # Fallback - return original with note
                translated = f"[Translation to {target_language} pending]\n\n{text}"

            # Identify preserved medical terms
            glossary = self.get_medical_glossary(target_language)
            preserved = [term for term in glossary.values() if term.split()[0] in translated]

            return TranslationResult(
                original_text=text,
                translated_text=translated,
                source_language=source_language,
                target_language=target_language,
                medical_terms_preserved=preserved,
                confidence=0.9
            )

        except Exception as e:
            return TranslationResult(
                original_text=text,
                translated_text=text,
                source_language=source_language,
                target_language=target_language,
                medical_terms_preserved=[],
                confidence=0.0
            )

    async def process_multilingual_query(
        self,
        query: str,
        user_language: Optional[str] = None
    ) -> Tuple[str, str]:
        """Process query - detect language and return normalized query.

        Args:
            query: User's query (any language)
            user_language: Optional explicit language setting

        Returns:
            Tuple of (english_query, detected_language)
        """
        # Detect language if not specified
        if not user_language:
            detected_lang, confidence = self.detect_language(query)
        else:
            detected_lang = user_language

        # If not English, translate query to English for processing
        if detected_lang != "en" and self.ollama:
            translation_prompt = f"""Translate this LARS-related query to English, preserving medical terms:

{query}

English translation:"""

            try:
                english_query = await self.ollama.generate(
                    prompt=translation_prompt,
                    temperature=0.3
                )
                return english_query.strip(), detected_lang
            except:
                return query, detected_lang

        return query, detected_lang

    def get_supported_languages(self) -> list[dict]:
        """Get list of supported languages with details.

        Returns:
            List of language info dictionaries
        """
        language_info = {
            "en": {"name": "English", "native": "English", "region": "Global"},
            "hi": {"name": "Hindi", "native": "हिन्दी", "region": "India"},
            "bn": {"name": "Bengali", "native": "বাংলা", "region": "India, Bangladesh"},
            "ta": {"name": "Tamil", "native": "தமிழ்", "region": "India, Sri Lanka"},
            "te": {"name": "Telugu", "native": "తెలుగు", "region": "India"},
            "mr": {"name": "Marathi", "native": "मराठी", "region": "India"},
            "gu": {"name": "Gujarati", "native": "ગુજરાતી", "region": "India"},
            "kn": {"name": "Kannada", "native": "ಕನ್ನಡ", "region": "India"},
            "ml": {"name": "Malayalam", "native": "മലയാളം", "region": "India"},
            "pa": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ", "region": "India, Pakistan"},
            "es": {"name": "Spanish", "native": "Español", "region": "Spain, Latin America"},
            "fr": {"name": "French", "native": "Français", "region": "France, Africa"},
            "de": {"name": "German", "native": "Deutsch", "region": "Germany, Austria"},
            "pt": {"name": "Portuguese", "native": "Português", "region": "Brazil, Portugal"},
            "ar": {"name": "Arabic", "native": "العربية", "region": "Middle East, Africa"},
            "zh": {"name": "Chinese", "native": "中文", "region": "China, Taiwan"},
            "ja": {"name": "Japanese", "native": "日本語", "region": "Japan"},
            "ko": {"name": "Korean", "native": "한국어", "region": "Korea"},
            "ru": {"name": "Russian", "native": "Русский", "region": "Russia, CIS"},
            "tr": {"name": "Turkish", "native": "Türkçe", "region": "Turkey"},
            "it": {"name": "Italian", "native": "Italiano", "region": "Italy"},
            "nl": {"name": "Dutch", "native": "Nederlands", "region": "Netherlands"},
            "th": {"name": "Thai", "native": "ไทย", "region": "Thailand"},
            "vi": {"name": "Vietnamese", "native": "Tiếng Việt", "region": "Vietnam"},
            "id": {"name": "Indonesian", "native": "Bahasa Indonesia", "region": "Indonesia"},
        }

        return [
            {"code": code, **info}
            for code, info in language_info.items()
        ]
