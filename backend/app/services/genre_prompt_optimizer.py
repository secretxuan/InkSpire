"""
Genre-Specific Prompt Optimization System

This module provides genre-specific prompt optimization for different novel genres,
ensuring that generated content matches genre conventions and reader expectations.

Key features:
- Automatic genre detection and analysis
- Genre-specific prompt templates
- Writing style adaptation
- Genre trope and pattern libraries
- A/B testing for prompt effectiveness
- User feedback collection and analysis
- Dynamic prompt optimization

Round 193: 题材特定提示词优化系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class NovelGenre(str, Enum):
    """Novel genres"""
    FANTASY_CULTIVATION = "fantasy_cultivation"  # 玄幻修仙
    URBAN_ROMANCE = "urban_romance"  # 都市言情
    SCIFI_FUTURE = "scifi_future"  # 科幻未来
    MYSTERY_SUSPENSE = "mystery_suspense"  # 悬疑推理
    HISTORICAL_FICTION = "historical_fiction"  # 历史架空
    WUXIA_MARTIAL = "wuxia_martial"  # 武侠
    URBAN_FANTASY = "urban_fantasy"  # 都市异能
    HORROR_THRILLER = "horror_thriller"  # 恐怖惊悚


class GenreFeature(str, Enum):
    """Genre-specific features"""
    POWER_SYSTEM = "power_system"  # 力量体系
    ROMANCE_PROGRESSION = "romance_progression"  # 情感进展
    TECHNOLOGY_LEVEL = "technology_level"  # 科技水平
    MYSTERY_PLOT = "mystery_plot"  # 悬疑情节
    HISTORICAL_SETTING = "historical_setting"  # 历史背景
    MARTIAL_ARTS = "martial_arts"  # 武功设定
    SUPERNATURAL = "supernatural"  # 超自然元素
    HORROR_ELEMENTS = "horror_elements"  # 恐怖元素


@dataclass
class GenreProfile:
    """Profile of a novel genre"""
    genre: NovelGenre
    name: str
    description: str

    # Key features
    core_features: List[GenreFeature] = field(default_factory=list)

    # Writing style characteristics
    narrative_style: str = ""  # 叙事风格
    pacing_preference: str = ""  # 节奏偏好
    language_style: str = ""  # 语言风格

    # Common tropes and patterns
    common_tropes: List[str] = field(default_factory=list)
    forbidden_patterns: List[str] = field(default_factory=list)

    # Reader expectations
    reader_expectations: List[str] = field(default_factory=list)

    # Quality metrics
    quality_standards: Dict[str, str] = field(default_factory=dict)


@dataclass
class GenrePromptTemplate:
    """Prompt template for a genre"""
    genre: NovelGenre

    # System prompt
    system_prompt: str = ""

    # Chapter generation prompts
    outline_prompt: str = ""
    chapter_prompt: str = ""

    # Style guidelines
    style_guidelines: List[str] = field(default_factory=list)

    # Examples
    positive_examples: List[str] = field(default_factory=list)
    negative_examples: List[str] = field(default_factory=list)

    # Metadata
    version: str = "1.0"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class GenreAnalysisResult:
    """Result of genre analysis"""
    detected_genre: NovelGenre
    confidence: float  # 0-1

    # Feature scores
    feature_scores: Dict[GenreFeature, float] = field(default_factory=dict)

    # Writing characteristics
    writing_style: str = ""
    tone: str = ""

    # Recommendations
    suggested_genre: Optional[NovelGenre] = None
    hybrid_genres: List[NovelGenre] = field(default_factory=list)


class GenreAnalyzer:
    """
    Analyze novel content to determine genre and characteristics

    Identifies genre based on content analysis and feature detection.
    """

    def __init__(self):
        """Initialize GenreAnalyzer"""
        # Genre keyword patterns
        self.genre_keywords = {
            NovelGenre.FANTASY_CULTIVATION: [
                "修仙", "修真", "炼气", "筑基", "金丹", "元婴", "化神",
                "功法", "灵气", "境界", "渡劫", "飞升", "门派", "宗门"
            ],
            NovelGenre.URBAN_ROMANCE: [
                "总裁", "豪门", "爱情", "分手", "复合", "表白", "求婚",
                "办公室", "职场", "都市", "恋情", "甜宠", "虐恋"
            ],
            NovelGenre.SCIFI_FUTURE: [
                "科技", "未来", "人工智能", "机器人", "太空", "星际",
                "飞船", "激光", "克隆", "基因", "虚拟现实", "赛博朋克"
            ],
            NovelGenre.MYSTERY_SUSPENSE: [
                "谋杀", "案件", "推理", "线索", "凶手", "真相", "侦探",
                "悬疑", "破案", "犯罪", "阴谋", "反转"
            ],
            NovelGenre.HISTORICAL_FICTION: [
                "古代", "朝代", "皇帝", "大臣", "将军", "战争", "宫廷",
                "历史", "穿越", "架空", "古风", "文言"
            ],
            NovelGenre.WUXIA_MARTIAL: [
                "武功", "内力", "轻功", "武林", "江湖", "侠客", "掌门",
                "剑法", "拳法", "暗器", "秘籍", "门派", "恩怨"
            ],
            NovelGenre.URBAN_FANTASY: [
                "异能", "觉醒", "系统", "重生", "穿越", "都市修真",
                "隐藏", "特殊", "能力", "组织", "任务"
            ],
            NovelGenre.HORROR_THRILLER: [
                "恐怖", "惊悚", "鬼魂", "诅咒", "灵异", "凶杀", "血腥",
                "恐惧", "噩梦", "诡异", "阴森", "厉鬼"
            ]
        }

    def analyze_genre(
        self,
        content: str,
        outline: Optional[str] = None
    ) -> GenreAnalysisResult:
        """
        Analyze genre from content

        Args:
            content: Novel content
            outline: Novel outline (optional)

        Returns:
            GenreAnalysisResult
        """
        combined_text = content
        if outline:
            combined_text += " " + outline

        # Score each genre
        genre_scores = {}
        for genre, keywords in self.genre_keywords.items():
            score = 0
            for keyword in keywords:
                score += combined_text.count(keyword)
            genre_scores[genre] = score

        # Find highest scoring genre
        if genre_scores:
            max_score = max(genre_scores.values())
            detected_genre = max(genre_scores, key=genre_scores.get)

            # Calculate confidence
            total_score = sum(genre_scores.values())
            confidence = max_score / total_score if total_score > 0 else 0.0

            # Check for hybrid genres (multiple high scores)
            hybrid_genres = []
            for genre, score in genre_scores.items():
                if score >= max_score * 0.5 and genre != detected_genre:
                    hybrid_genres.append(genre)

            # Detect features
            feature_scores = self._detect_features(combined_text, detected_genre)

            # Analyze writing style
            writing_style, tone = self._analyze_writing_style(combined_text)

            return GenreAnalysisResult(
                detected_genre=detected_genre,
                confidence=confidence,
                feature_scores=feature_scores,
                writing_style=writing_style,
                tone=tone,
                hybrid_genres=hybrid_genres
            )
        else:
            # Default to fantasy cultivation if no clear signals
            return GenreAnalysisResult(
                detected_genre=NovelGenre.FANTASY_CULTIVATION,
                confidence=0.0,
                writing_style="unknown",
                tone="neutral"
            )

    def _detect_features(
        self,
        text: str,
        genre: NovelGenre
    ) -> Dict[GenreFeature, float]:
        """Detect genre-specific features"""
        feature_scores = {}

        if genre == NovelGenre.FANTASY_CULTIVATION:
            feature_scores[GenreFeature.POWER_SYSTEM] = self._score_power_system(text)
            feature_scores[GenreFeature.SUPERNATURAL] = self._score_supernatural(text)

        elif genre == NovelGenre.URBAN_ROMANCE:
            feature_scores[GenreFeature.ROMANCE_PROGRESSION] = self._score_romance(text)

        elif genre == NovelGenre.SCIFI_FUTURE:
            feature_scores[GenreFeature.TECHNOLOGY_LEVEL] = self._score_technology(text)

        elif genre == NovelGenre.MYSTERY_SUSPENSE:
            feature_scores[GenreFeature.MYSTERY_PLOT] = self._score_mystery(text)

        return feature_scores

    def _score_power_system(self, text: str) -> float:
        """Score power system elements"""
        power_keywords = ["炼气", "筑基", "金丹", "境界", "突破"]
        score = sum(text.count(kw) for kw in power_keywords)
        return min(1.0, score / 10.0)

    def _score_supernatural(self, text: str) -> float:
        """Score supernatural elements"""
        supernatural_keywords = ["灵气", "法术", "神通", "妖兽"]
        score = sum(text.count(kw) for kw in supernatural_keywords)
        return min(1.0, score / 10.0)

    def _score_romance(self, text: str) -> float:
        """Score romance elements"""
        romance_keywords = ["爱情", "喜欢", "表白", "结婚", "分手"]
        score = sum(text.count(kw) for kw in romance_keywords)
        return min(1.0, score / 10.0)

    def _score_technology(self, text: str) -> float:
        """Score technology elements"""
        tech_keywords = ["科技", "人工智能", "机器人", "飞船"]
        score = sum(text.count(kw) for kw in tech_keywords)
        return min(1.0, score / 10.0)

    def _score_mystery(self, text: str) -> float:
        """Score mystery elements"""
        mystery_keywords = ["线索", "凶手", "真相", "案件"]
        score = sum(text.count(kw) for kw in mystery_keywords)
        return min(1.0, score / 10.0)

    def _analyze_writing_style(self, text: str) -> Tuple[str, str]:
        """Analyze writing style and tone"""
        # Simple heuristic analysis
        if "道" in text or "曰" in text or "吾" in text:
            style = "classical"
        elif "哈哈" in text or "嘿嘿" in text:
            style = "casual"
        else:
            style = "modern"

        if "恐怖" in text or "惊悚" in text or "诡异" in text:
            tone = "dark"
        elif "轻松" in text or "愉快" in text or "幽默" in text:
            tone = "lighthearted"
        else:
            tone = "neutral"

        return style, tone


class GenrePromptLibrary:
    """
    Library of genre-specific prompt templates

    Stores and manages prompt templates for different genres.
    """

    def __init__(self):
        """Initialize GenrePromptLibrary"""
        self.templates: Dict[NovelGenre, GenrePromptTemplate] = {}
        self._initialize_default_templates()

    def _initialize_default_templates(self):
        """Initialize default genre templates"""
        # Fantasy Cultivation Template
        self.templates[NovelGenre.FANTASY_CULTIVATION] = GenrePromptTemplate(
            genre=NovelGenre.FANTASY_CULTIVATION,
            system_prompt="你是一位专业的玄幻修仙小说作家，擅长创作引人入胜的修仙世界。",
            outline_prompt="创作一个详细的玄幻修仙小说大纲，包含：\n1. 主角背景和金手指\n2. 修炼等级体系\n3. 主要地图和势力分布\n4. 核心冲突和主线剧情\n5. 重要的伏笔和转折点",
            chapter_prompt="创作一章修仙小说，注意：\n1. 修炼过程的描写要细致入微\n2. 战斗场面要精彩刺激\n3. 境界突破要有震撼感\n4. 保持力量体系的严谨性\n5. 适当添加伏笔为后续剧情铺垫",
            style_guidelines=[
                "注重修炼等级的严谨性",
                "功法招式的描述要具体生动",
                "战斗场面要有画面感",
                "境界突破要体现艰难和收获",
                "世界观设定要宏大且一致"
            ],
            positive_examples=[
                "张三运转周天，灵气在经脉中流转，丹田中的真元渐渐凝聚。",
                "这一剑刺出，剑气纵横三千里，震惊了在场的所有修士。"
            ],
            negative_examples=[
                "张三变强了。",
                "他打赢了敌人。"
            ]
        )

        # Urban Romance Template
        self.templates[NovelGenre.URBAN_ROMANCE] = GenrePromptTemplate(
            genre=NovelGenre.URBAN_ROMANCE,
            system_prompt="你是一位专业的都市言情小说作家，擅长创作感人的现代爱情故事。",
            outline_prompt="创作一个都市言情小说大纲，包含：\n1. 男女主角的身份背景\n2. 相遇和初识的情节\n3. 感情发展的关键节点\n4. 主要冲突和阻碍\n5. 最终的情感走向",
            chapter_prompt="创作一章都市言情小说，注意：\n1. 情感描写要细腻真实\n2. 职场环境要贴近现实\n3. 人物对话要有都市感\n4. 虐甜文要甜而不腻\n5. 情感推进要有合理节奏",
            style_guidelines=[
                "情感描写要细腻入微",
                "都市生活要贴近现实",
                "人物对话要有现代感",
                "情感发展要符合逻辑",
                "避免过度戏剧化"
            ],
            positive_examples=[
                "她的心不由自主地加快了跳动，脸颊染上了一层绯红。",
                "他看着她的眼睛，仿佛看到了整个世界。"
            ],
            negative_examples=[
                "他们相爱了。",
                "很甜蜜的结局。"
            ]
        )

        # Sci-Fi Template
        self.templates[NovelGenre.SCIFI_FUTURE] = GenrePromptTemplate(
            genre=NovelGenre.SCIFI_FUTURE,
            system_prompt="你是一位专业的科幻小说作家，擅长构建令人惊叹的未来世界。",
            outline_prompt="创作一个科幻小说大纲，包含：\n1. 未来世界的基本设定\n2. 核心科技或概念\n3. 主要角色和他们的动机\n4. 探索的核心问题\n5. 科技对人类社会的影响",
            chapter_prompt="创作一章科幻小说，注意：\n1. 科技概念要科学严谨\n2. 未来世界的设定要详细具体\n3. 探讨科技与人性/社会的关系\n4. 保持逻辑的严密性\n5. 适当添加哲学思考",
            style_guidelines=[
                "科技设定要严谨合理",
                "未来世界要具体可感",
                "注重科学逻辑",
                "探讨科技伦理",
                "平衡硬科幻与可读性"
            ],
            positive_examples=[
                "量子计算机的运算速度突破极限，人工智能觉醒了自我意识。",
                "在这个星际殖民的时代，人类不得不面对外星文明的挑战。"
            ],
            negative_examples=[
                "科技很发达。",
                "未来世界很先进。"
            ]
        )

    def get_template(self, genre: NovelGenre) -> Optional[GenrePromptTemplate]:
        """Get prompt template for genre"""
        return self.templates.get(genre)

    def add_template(self, template: GenrePromptTemplate):
        """Add or update a prompt template"""
        self.templates[template.genre] = template

    def list_genres(self) -> List[NovelGenre]:
        """List all available genres"""
        return list(self.templates.keys())


class GenrePromptOptimizer:
    """
    Optimize prompts based on genre and feedback

    Dynamically adjusts and optimizes prompts for different genres
    based on analysis and user feedback.
    """

    def __init__(self, library: GenrePromptLibrary, analyzer: GenreAnalyzer):
        """Initialize GenrePromptOptimizer"""
        self.library = library
        self.analyzer = analyzer

        # Feedback storage
        self.feedback_history: Dict[str, List[Dict]] = defaultdict(list)

        # Performance metrics
        self.performance_metrics: Dict[str, Dict] = defaultdict(dict)

    def optimize_prompt_for_genre(
        self,
        genre: NovelGenre,
        content_sample: str,
        feedback: Optional[str] = None
    ) -> GenrePromptTemplate:
        """
        Optimize prompt for specific genre

        Args:
            genre: Target genre
            content_sample: Sample content to analyze
            feedback: User feedback (optional)

        Returns:
            Optimized GenrePromptTemplate
        """
        # Get base template
        template = self.library.get_template(genre)
        if not template:
            # Create default template if not exists
            template = GenrePromptTemplate(genre=genre)
            self.library.add_template(template)

        # Analyze content
        analysis = self.analyzer.analyze_genre(content_sample)

        # Adjust prompt based on analysis
        optimized = self._adjust_prompt_based_on_analysis(template, analysis)

        # Apply feedback if provided
        if feedback:
            optimized = self._apply_feedback(optimized, feedback)

        # Update version
        optimized.updated_at = datetime.now()

        return optimized

    def _adjust_prompt_based_on_analysis(
        self,
        template: GenrePromptTemplate,
        analysis: GenreAnalysisResult
    ) -> GenrePromptTemplate:
        """Adjust prompt based on content analysis"""
        # Create modified copy
        adjusted = GenrePromptTemplate(
            genre=template.genre,
            system_prompt=template.system_prompt,
            outline_prompt=template.outline_prompt,
            chapter_prompt=template.chapter_prompt,
            style_guidelines=template.style_guidelines.copy(),
            positive_examples=template.positive_examples.copy(),
            negative_examples=template.negative_examples.copy()
        )

        # Add genre-specific adjustments
        if analysis.detected_genre == NovelGenre.FANTASY_CULTIVATION:
            if GenreFeature.POWER_SYSTEM in analysis.feature_scores:
                if analysis.feature_scores[GenreFeature.POWER_SYSTEM] < 0.3:
                    adjusted.style_guidelines.append(
                        "需要加强力量体系的描写，添加更多修炼细节"
                    )

        elif analysis.detected_genre == NovelGenre.URBAN_ROMANCE:
            if GenreFeature.ROMANCE_PROGRESSION in analysis.feature_scores:
                if analysis.feature_scores[GenreFeature.ROMANCE_PROGRESSION] < 0.3:
                    adjusted.style_guidelines.append(
                        "需要加强情感线的描写，增加情感互动的细节"
                    )

        return adjusted

    def _apply_feedback(
        self,
        template: GenrePromptTemplate,
        feedback: str
    ) -> GenrePromptTemplate:
        """Apply user feedback to template"""
        # Store feedback
        self.feedback_history[template.genre.value].append({
            "feedback": feedback,
            "timestamp": datetime.now()
        })

        # Simple feedback analysis
        feedback_lower = feedback.lower()

        if "战斗" in feedback_lower or "打斗" in feedback_lower:
            template.style_guidelines.append("加强战斗场面的描写")

        if "情感" in feedback_lower:
            template.style_guidelines.append("深化情感线的描写")

        if "节奏" in feedback_lower:
            template.style_guidelines.append("注意叙事节奏的把控")

        return template

    def get_optimized_system_prompt(
        self,
        genre: NovelGenre
    ) -> str:
        """
        Get optimized system prompt for genre

        Args:
            genre: Target genre

        Returns:
            Optimized system prompt string
        """
        template = self.library.get_template(genre)
        if template:
            return template.system_prompt
        else:
            # Return generic prompt
            return "你是一位专业的小说作家，擅长创作引人入胜的故事。"

    def get_optimized_chapter_prompt(
        self,
        genre: NovelGenre,
        chapter_number: int,
        context: Dict[str, Any] = None
    ) -> str:
        """
        Get optimized chapter generation prompt for genre

        Args:
            genre: Target genre
            chapter_number: Chapter number
            context: Additional context

        Returns:
            Optimized chapter prompt
        """
        template = self.library.get_template(genre)
        if template:
            prompt = template.chapter_prompt

            # Add chapter-specific instructions
            if chapter_number == 1:
                prompt += "\n\n这是第一章，要开篇精彩，快速吸引读者。"
            elif chapter_number % 10 == 0:
                prompt += "\n\n这是一个重要章节（第10章倍数），建议安排情节高潮或转折。"

            # Add context if provided
            if context:
                if "main_characters" in context:
                    prompt += f"\n\n本章主要角色：{', '.join(context['main_characters'])}"
                if "key_events" in context:
                    prompt += f"\n\n本章关键事件：{context['key_events']}"

            return prompt
        else:
            return "创作一章小说，注意情节连贯，人物生动。"
