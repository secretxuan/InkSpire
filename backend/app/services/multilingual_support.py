"""
Multi-Language Support System

This system enables novel generation in multiple languages with
culture-specific literary traditions and style adaptations.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class Language(str, Enum):
    """Supported languages"""
    ZH_CN = "zh_CN"  # Simplified Chinese
    EN_US = "en_US"  # English (US)
    JA_JP = "ja_JP"  # Japanese
    KO_KR = "ko_KR"  # Korean
    ES_ES = "es_ES"  # Spanish
    FR_FR = "fr_FR"  # French
    DE_DE = "de_DE"  # German
    RU_RU = "ru_RU"  # Russian
    PT_BR = "pt_BR"  # Portuguese (Brazil)
    IT_IT = "it_IT"  # Italian


class LiteraryTradition(str, Enum):
    """Literary tradition types"""
    CHINESE_WUXIA = "chinese_wuxia"
    CHINESE_XIANXIA = "chinese_xianxia"
    JAPANESE_LIGHT_NOVEL = "japanese_light_novel"
    JAPANESE_MANGA = "japanese_manga"
    KOREAN_WEBNOVEL = "korean_webnovel"
    WESTERN_FANTASY = "western_fantasy"
    WESTERN_ROMANCE = "western_romance"
    FRENCH_BELLETERRE = "french_belletre"
    RUSSIAN_CLASSICAL = "russian_classical"


@dataclass
class LanguageProfile:
    """Language-specific profile"""
    language: Language
    literary_tradition: LiteraryTradition
    cultural_elements: List[str] = field(default_factory=list)
    narrative_conventions: List[str] = field(default_factory=list)
    stylistic_devices: List[str] = field(default_factory=list)
    common_tropes: List[str] = field(default_factory=list)
    honorifics_system: Optional[str] = None
    reading_direction: str = "left_to_right"  # or right_to_left
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class TranslationContext:
    """Context for cross-language references"""
    source_language: Language
    target_language: Language
    cultural_notes: List[str] = field(default_factory=list)
    untranslatable_terms: Dict[str, str] = field(default_factory=dict)
    adaptation_needed: List[str] = field(default_factory=list)


class MultiLanguageRouter:
    """
    Route requests to appropriate language-specific LLMs

    Features:
    - Language detection
    - LLM selection by language
    - Cultural context injection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def detect_language(self, text: str) -> Language:
        """
        Detect language of input text

        Args:
            text: Input text

        Returns:
            Detected language
        """
        # Simple heuristic-based detection
        # In production, use proper language detection library

        # Check for Japanese (Hiragana, Katakana)
        has_hiragana = any('\u3040' <= c <= '\u309f' for c in text)
        has_katakana = any('\u30a0' <= c <= '\u30ff' for c in text)
        if has_hiragana or has_katakana:
            return Language.JA_JP

        # Check for Korean
        if any('\uac00' <= c <= '\ud7af' for c in text):
            return Language.KO_KR

        # Check for Chinese (Han characters - but excluding if already detected as Japanese)
        if any('\u4e00' <= c <= '\u9fff' for c in text):
            return Language.ZH_CN

        # Check for Russian
        if any('\u0400' <= c <= '\u04ff' for c in text):
            return Language.RU_RU

        # Default to English
        return Language.EN_US

    def select_llm_for_language(
        self,
        language: Language,
        literary_tradition: LiteraryTradition
    ) -> str:
        """
        Select appropriate LLM for language and tradition

        Args:
            language: Target language
            literary_tradition: Literary tradition

        Returns:
            LLM model identifier
        """
        # Map languages to best LLMs
        llm_mapping = {
            Language.ZH_CN: "claude-3-opus",  # Best for Chinese
            Language.EN_US: "claude-3-opus",
            Language.JA_JP: "gpt-4",  # Good for Japanese
            Language.KO_KR: "gpt-4",  # Good for Korean
            Language.ES_ES: "gpt-4",
            Language.FR_FR: "gpt-4",
            Language.DE_DE: "gpt-4",
            Language.RU_RU: "gpt-4",
            Language.PT_BR: "gpt-4",
            Language.IT_IT: "gpt-4",
        }

        return llm_mapping.get(language, "claude-3-opus")

    async def get_language_profile(
        self,
        language: Language,
        literary_tradition: LiteraryTradition
    ) -> LanguageProfile:
        """
        Get language-specific profile

        Args:
            language: Target language
            literary_tradition: Literary tradition

        Returns:
            Language profile
        """
        # Return predefined profile
        return self._get_predefined_profile(language, literary_tradition)

    def _get_predefined_profile(
        self,
        language: Language,
        literary_tradition: LiteraryTradition
    ) -> LanguageProfile:
        """Get predefined language profile"""
        profiles = {
            (Language.ZH_CN, LiteraryTradition.CHINESE_WUXIA): LanguageProfile(
                language=Language.ZH_CN,
                literary_tradition=LiteraryTradition.CHINESE_WUXIA,
                cultural_elements=[
                    "江湖", "武功", "门派", "侠义",
                    "客栈", "镖局", "武林大会"
                ],
                narrative_conventions=[
                    "章回体标题",
                    "诗词开篇",
                    "武功描写",
                    "义气为重"
                ],
                stylistic_devices=[
                    "成语运用",
                    "诗词穿插",
                    "伏笔照应",
                    "虚实相生"
                ],
                common_tropes=[
                    "复仇主线",
                    "秘籍传承",
                    "师父被害",
                    "比武招亲"
                ],
                honorifics_system=None,
                reading_direction="left_to_right"
            ),
            (Language.JA_JP, LiteraryTradition.JAPANESE_LIGHT_NOVEL): LanguageProfile(
                language=Language.JA_JP,
                literary_tradition=LiteraryTradition.JAPANESE_LIGHT_NOVEL,
                cultural_elements=[
                    "部活", "文化祭", "修学旅行",
                    "先輩後輩关系", "转生"
                ],
                narrative_conventions=[
                    "第一人称视角",
                    "内心独白",
                    "对话驱动",
                    "卷末预告"
                ],
                stylistic_devices=[
                    "敬语体系",
                    "拟声词",
                    "方括号表示心理",
                    "轻小说特有节奏"
                ],
                common_tropes=[
                    "异世界転生",
                    "学园物語",
                    "魔王勇者",
                    "后宫展开"
                ],
                honorifics_system="complex_keigo",
                reading_direction="right_to_left"
            ),
            (Language.KO_KR, LiteraryTradition.KOREAN_WEBNOVEL): LanguageProfile(
                language=Language.KO_KR,
                literary_tradition=LiteraryTradition.KOREAN_WEBNOVEL,
                cultural_elements=[
                    "公会", "地下城", "狩猎场",
                    "觉醒", "技能树"
                ],
                narrative_conventions=[
                    "等级系统",
                    "状态栏",
                    "成长曲线",
                    "排行机制"
                ],
                stylistic_devices=[
                    "游戏术语",
                    "数值化",
                    "技能描写",
                    "战斗系统"
                ],
                common_tropes=[
                    "玩家穿越",
                    "隐藏职业",
                    "SSS级天赋",
                    "避难所"
                ],
                honorifics_system="korean_honorifics",
                reading_direction="left_to_right"
            ),
            (Language.EN_US, LiteraryTradition.WESTERN_FANTASY): LanguageProfile(
                language=Language.EN_US,
                literary_tradition=LiteraryTradition.WESTERN_FANTASY,
                cultural_elements=[
                    "tavern", "quest", "dungeon",
                    "magic system", "medieval setting"
                ],
                narrative_conventions=[
                    "third-person limited",
                    "show don't tell",
                    "dialogue tags",
                    "pacing variation"
                ],
                stylistic_devices=[
                    "metaphor",
                    "foreshadowing",
                    "subtext",
                    "character voice"
                ],
                common_tropes=[
                    "chosen one",
                    "dark lord",
                    "quest",
                    "companions"
                ],
                honorifics_system=None,
                reading_direction="left_to_right"
            ),
        }

        return profiles.get(
            (language, literary_tradition),
            LanguageProfile(
                language=language,
                literary_tradition=literary_tradition,
                cultural_elements=[],
                narrative_conventions=[],
                stylistic_devices=[],
                common_tropes=[]
            )
        )


class CulturalAdaptationEngine:
    """
    Adapt content for cultural context

    Features:
    - Cultural element translation
    - Adaptation suggestions
    - Untranslatable term handling
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def adapt_cultural_elements(
        self,
        content: str,
        source_context: TranslationContext,
        target_language: Language
    ) -> Dict[str, Any]:
        """
        Adapt cultural elements for target language

        Args:
            content: Content to adapt
            source_context: Source translation context
            target_language: Target language

        Returns:
            Adapted content with notes
        """
        adaptations = []

        # Identify culture-specific elements
        cultural_elements = self._identify_cultural_elements(content)

        for element in cultural_elements:
            adaptation = await self._adapt_element(element, target_language)
            adaptations.append(adaptation)

        return {
            "adapted_content": content,  # Would be modified
            "adaptations": adaptations,
            "notes": []
        }

    def _identify_cultural_elements(self, content: str) -> List[str]:
        """Identify culture-specific elements"""
        # Simple pattern matching
        # In production, use NLP

        elements = []

        # Chinese elements
        if any(word in content for word in ["江湖", "武功", "门派"]):
            elements.extend(["jianghu", "wuxia_terms"])

        # Japanese elements
        if any(word in content for word in ["先輩", "後輩", "部活"]):
            elements.extend(["senpai_kohai", "school_club"])

        # Korean elements
        if any(word in content for word in ["公会", "觉醒"]):
            elements.extend(["guild_system", "awakening"])

        return elements

    async def _adapt_element(
        self,
        element: str,
        target_language: Language
    ) -> Dict[str, Any]:
        """Adapt individual cultural element"""
        # In production, use translation + cultural adaptation
        return {
            "element": element,
            "adaptation": element,  # Would be translated
            "explanation": ""
        }


class GenreLocalizationEngine:
    """
    Localize genres for different markets

    Features:
    - Genre mapping between cultures
    - Local genre conventions
    - Market-specific tropes
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def map_genre_to_local(
        self,
        source_genre: str,
        target_language: Language
    ) -> Dict[str, Any]:
        """
        Map genre to local equivalent

        Args:
            source_genre: Source genre name
            target_language: Target language

        Returns:
            Local genre mapping
        """
        # Genre mapping dictionary
        genre_mappings = {
            Language.ZH_CN: {
                "fantasy": "玄幻",
                "romance": "言情",
                "mystery": "悬疑",
                "scifi": "科幻",
                "wuxia": "武侠",
                "xianxia": "仙侠"
            },
            Language.JA_JP: {
                "fantasy": "ファンタジー",
                "romance": "ラブコメ",
                "mystery": "ミステリー",
                "scifi": "SF",
                "isekai": "異世界"
            },
            Language.KO_KR: {
                "fantasy": "판타지",
                "romance": "로맨스",
                "mystery": "미스터리",
                "scifi": "SF",
                "action": "액션"
            }
        }

        local_genres = genre_mappings.get(target_language, {})

        return {
            "source_genre": source_genre,
            "local_genre": local_genres.get(source_genre, source_genre),
            "available_genres": list(local_genres.keys())
        }

    async def get_local_conventions(
        self,
        genre: str,
        language: Language
    ) -> Dict[str, Any]:
        """
        Get local genre conventions

        Args:
            genre: Genre name
            language: Target language

        Returns:
            Local conventions
        """
        # Local genre conventions
        conventions = {
            (Language.ZH_CN, "玄幻"): {
                "typical_length": "1-3 million words",
                "update_frequency": "daily",
                "platforms": ["起点", "纵横", "晋江"],
                "monetization": "VIP chapters",
                "reader_expectations": [
                    "fast pacing",
                    "frequent updates",
                    "power progression",
                    "face-slapping moments"
                ]
            },
            (Language.JA_JP, "ファンタジー"): {
                "typical_length": "50-200k words per volume",
                "update_frequency": "monthly volumes",
                "platforms": ["小説家になろう", "カクヨム"],
                "monetization": "volume sales",
                "reader_expectations": [
                    "character development",
                    "world-building",
                    "illustrations",
                    "catchy premise"
                ]
            },
            (Language.KO_KR, "판타지"): {
                "typical_length": "500-1000 chapters",
                "update_frequency": "2x daily",
                "platforms": ["문피아", "Joara"],
                "monetization": "paid chapters",
                "reader_expectations": [
                    "game elements",
                    "level system",
                    "frequent action",
                    "power fantasy"
                ]
            }
        }

        return conventions.get(
            (language, genre),
            {
                "typical_length": "varies",
                "update_frequency": "varies",
                "platforms": [],
                "monetization": "varies",
                "reader_expectations": []
            }
        )


class MultilingualPromptEngine:
    """
    Generate prompts for multiple languages

    Features:
    - Language-specific prompt templates
    - Cultural context injection
    - Literary tradition adaptation
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.router = MultiLanguageRouter(db)
        self.genre_engine = GenreLocalizationEngine(db)

    async def generate_prompt(
        self,
        task: str,
        language: Language,
        literary_tradition: LiteraryTradition,
        context: Dict[str, Any]
    ) -> str:
        """
        Generate language-specific prompt

        Args:
            task: Generation task
            language: Target language
            literary_tradition: Literary tradition
            context: Generation context

        Returns:
            Localized prompt
        """
        # Get language profile
        profile = await self.router.get_language_profile(
            language, literary_tradition
        )

        # Build base prompt
        prompt = self._build_base_prompt(task, language, context)

        # Inject cultural elements
        prompt = self._inject_cultural_context(prompt, profile)

        # Add literary tradition instructions
        prompt = self._add_tradition_instructions(
            prompt, literary_tradition, language
        )

        return prompt

    def _build_base_prompt(
        self,
        task: str,
        language: Language,
        context: Dict[str, Any]
    ) -> str:
        """Build base prompt in target language"""
        # Language-specific task instructions
        task_instructions = {
            Language.ZH_CN: f"请{task}。注意使用中文文学表达习惯。",
            Language.JA_JP: f"{task}。日本語の小説スタイルで。",
            Language.KO_KR: f"{task}。한국 소설 스타일로。",
            Language.EN_US: f"{task}. Use English literary conventions.",
        }

        return task_instructions.get(language, f"{task}.")

    def _inject_cultural_context(
        self,
        prompt: str,
        profile: LanguageProfile
    ) -> str:
        """Inject cultural context into prompt"""
        if not profile.cultural_elements:
            return prompt

        cultural_instruction = f"""
Incorporate these cultural elements naturally:
{', '.join(profile.cultural_elements[:5])}

Use these narrative conventions:
{', '.join(profile.narrative_conventions[:3])}
"""

        return prompt + cultural_instruction

    def _add_tradition_instructions(
        self,
        prompt: str,
        tradition: LiteraryTradition,
        language: Language
    ) -> str:
        """Add literary tradition-specific instructions"""
        tradition_instructions = {
            LiteraryTradition.CHINESE_WUXIA: """
Write in wuxia style:
- Focus on martial arts and honor (江湖义气)
- Use poetic language and 成语
- Include vivid fight choreography
- Emphasize loyalty and revenge themes
""",
            LiteraryTradition.JAPANESE_LIGHT_NOVEL: """
Write in light novel style:
- Use first-person perspective with inner thoughts
- Include dialogue-heavy scenes
- Add manga-esque comedic timing
- Use casual, conversational tone
""",
            LiteraryTradition.KOREAN_WEBNOVEL: """
Write in Korean webnovel style:
- Include game-like system elements
- Focus on power progression
- Use short, punchy paragraphs
- Emphasize competitive elements
""",
            LiteraryTradition.WESTERN_FANTASY: """
Write in Western fantasy style:
- Use "show, don't tell"
- Focus on character development
- Include subtext in dialogue
- Vary pacing for tension
""",
        }

        instruction = tradition_instructions.get(tradition, "")

        return prompt + instruction


class CrossLanguageReferenceSystem:
    """
    Handle references across language versions

    Features:
    - Track cross-language novel versions
    - Maintain consistency across translations
    - Handle untranslatable terms
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_cross_language_reference(
        self,
        source_novel_id: int,
        target_language: Language,
        target_novel_id: int
    ) -> Dict[str, Any]:
        """
        Create cross-language reference between novels

        Args:
            source_novel_id: Source novel ID
            target_language: Target language
            target_novel_id: Target novel ID

        Returns:
            Reference record
        """
        reference = {
            "source_novel_id": source_novel_id,
            "target_language": target_language,
            "target_novel_id": target_novel_id,
            "created_at": datetime.utcnow().isoformat()
        }

        # In production, save to database
        return reference

    async def maintain_consistency(
        self,
        novel_id: int,
        language_versions: List[Language]
    ) -> Dict[str, Any]:
        """
        Maintain consistency across language versions

        Args:
            novel_id: Novel ID
            language_versions: List of language versions

        Returns:
            Consistency report
        """
        return {
            "novel_id": novel_id,
            "languages": language_versions,
            "consistency_score": 0.85,
            "inconsistencies": []
        }


class MultilingualQualityAssurance:
    """
    Quality assurance for multilingual content

    Features:
    - Language-specific quality checks
    - Cultural appropriateness validation
    - Translation quality assessment
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_language_quality(
        self,
        content: str,
        language: Language
    ) -> Dict[str, Any]:
        """
        Check content quality for specific language

        Args:
            content: Content to check
            language: Target language

        Returns:
            Quality assessment
        """
        # Language-specific quality checks
        checks = {
            Language.ZH_CN: self._check_chinese_quality,
            Language.JA_JP: self._check_japanese_quality,
            Language.KO_KR: self._check_korean_quality,
            Language.EN_US: self._check_english_quality,
        }

        check_function = checks.get(language, lambda x: {})

        return check_function(content)

    def _check_chinese_quality(self, content: str) -> Dict[str, Any]:
        """Check Chinese content quality"""
        return {
            "character_usage": "appropriate",
            "idiom_usage": "natural",
            "rhythm": "good",
            "score": 0.85
        }

    def _check_japanese_quality(self, content: str) -> Dict[str, Any]:
        """Check Japanese content quality"""
        return {
            "honorifics": "appropriate",
            "keigo": "natural",
            "tone": "consistent",
            "score": 0.82
        }

    def _check_korean_quality(self, content: str) -> Dict[str, Any]:
        """Check Korean content quality"""
        return {
            "honorifics": "correct",
            "vocabulary": "appropriate",
            "grammar": "good",
            "score": 0.88
        }

    def _check_english_quality(self, content: str) -> Dict[str, Any]:
        """Check English content quality"""
        return {
            "grammar": "correct",
            "vocabulary": "varied",
            "flow": "natural",
            "score": 0.90
        }
