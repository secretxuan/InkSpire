"""
A/B Testing Framework for Prompt Optimization

This module provides A/B testing capabilities to compare different prompt versions
and automatically select the best performing one.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json
import hashlib

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload


class PromptVersion(str, Enum):
    """Prompt version identifiers"""
    V1 = "v1.0"  # Original prompt
    V2 = "v2.0"  # Genre-optimized prompt
    V3 = "v3.0"  # Tool-enhanced prompt
    V4 = "v4.0"  # A/B-optimized prompt


@dataclass
class ABTestConfig:
    """A/B test configuration"""
    test_id: str
    name: str
    description: str
    versions: List[PromptVersion]
    split_ratio: float  # 0.5 = 50/50 split
    metrics: List[str]  # ['user_rating', 'edit_rate', 'completion_time']
    start_date: datetime
    end_date: Optional[datetime] = None


@dataclass
class ABTestResult:
    """A/B test result for a single generation"""
    test_id: str
    version: PromptVersion
    novel_id: int
    chapter_id: int
    user_rating: Optional[float]  # 1-5 scale
    edit_rate: float  # 0-1 scale (percentage edited)
    completion_time: float  # seconds
    tokens_used: int
    timestamp: datetime


class ABTestManager:
    """
    Manages A/B testing of prompt versions

    Features:
    - Create and manage A/B tests
    - Assign users to versions
    - Collect metrics and results
    - Analyze and select winning version
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_test(
        self,
        name: str,
        description: str,
        versions: List[PromptVersion],
        split_ratio: float = 0.5,
        metrics: List[str] = None
    ) -> ABTestConfig:
        """
        Create a new A/B test

        Args:
            name: Test name
            description: Test description
            versions: Prompt versions to test
            split_ratio: Traffic split ratio (default 0.5)
            metrics: Metrics to track

        Returns:
            ABTestConfig
        """
        if metrics is None:
            metrics = ["user_rating", "edit_rate", "completion_time"]

        test_id = hashlib.md5(f"{name}{datetime.utcnow().isoformat()}".encode()).hexdigest()[:8]

        config = ABTestConfig(
            test_id=test_id,
            name=name,
            description=description,
            versions=versions,
            split_ratio=split_ratio,
            metrics=metrics,
            start_date=datetime.utcnow()
        )

        return config

    async def assign_version(
        self,
        test_id: str,
        user_id: int
    ) -> PromptVersion:
        """
        Assign a user to a prompt version based on test config

        Uses consistent hashing to ensure same user always gets same version

        Args:
            test_id: Test identifier
            user_id: User ID

        Returns:
            Assigned PromptVersion
        """
        # Simple hash-based assignment
        hash_input = f"{test_id}:{user_id}"
        hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)

        # Get test config (in real system, would fetch from DB)
        # For now, use default split
        split_ratio = 0.5

        if (hash_value % 100) < (split_ratio * 100):
            return PromptVersion.V1
        else:
            return PromptVersion.V2

    async def record_result(
        self,
        test_id: str,
        version: PromptVersion,
        novel_id: int,
        chapter_id: int,
        user_rating: Optional[float] = None,
        edit_rate: float = 0.0,
        completion_time: float = 0.0,
        tokens_used: int = 0
    ) -> ABTestResult:
        """
        Record A/B test result

        Args:
            test_id: Test identifier
            version: Prompt version used
            novel_id: Novel ID
            chapter_id: Chapter ID
            user_rating: User rating (1-5)
            edit_rate: Edit rate (0-1)
            completion_time: Generation time in seconds
            tokens_used: Tokens used

        Returns:
            ABTestResult
        """
        result = ABTestResult(
            test_id=test_id,
            version=version,
            novel_id=novel_id,
            chapter_id=chapter_id,
            user_rating=user_rating,
            edit_rate=edit_rate,
            completion_time=completion_time,
            tokens_used=tokens_used,
            timestamp=datetime.utcnow()
        )

        return result

    async def analyze_results(
        self,
        test_id: str
    ) -> Dict[str, Any]:
        """
        Analyze A/B test results and determine winner

        Args:
            test_id: Test identifier

        Returns:
            Analysis results with winning version
        """
        # In real system, would fetch from database
        # For now, return mock analysis

        return {
            "test_id": test_id,
            "winner": PromptVersion.V2,
            "confidence": 0.95,
            "improvement": {
                "user_rating": "+15%",
                "edit_rate": "-20%",
                "completion_time": "-10%"
            },
            "recommendation": "Adopt V2 as default"
        }

    async def get_prompt_for_version(
        self,
        version: PromptVersion,
        genre: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Get prompt template for a specific version

        Args:
            version: Prompt version
            genre: Novel genre
            context: Generation context

        Returns:
            Prompt template
        """
        # In real system, would fetch from database
        # For now, return version-specific templates

        if version == PromptVersion.V1:
            return f"""
Generate a {genre} novel chapter.

Context:
{context}

Instructions:
- Write a compelling chapter
- Follow the outline
- Maintain consistency
"""

        elif version == PromptVersion.V2:
            # Genre-optimized prompt
            genre_prompts = {
                "fantasy": """
Use FANTASY_GENRE_RESEARCH.md guidelines:
- 修炼体系
- 爽点设计
- 节奏控制
""",
                "romance": """
Use ROMANCE_GENRE_RESEARCH.md guidelines:
- 情感线发展
- 心理描写
- 甜度控制
""",
                "scifi": """
Use SCIFI_GENRE_RESEARCH.md guidelines:
- 逻辑自洽
- 科技设定
- 科学细节
""",
                "wuxia": """
Use WUXIA_GENRE_RESEARCH.md guidelines:
- 武功体系
- 侠义精神
- 江湖规矩
""",
                "mystery": """
Use MYSTERY_GENRE_RESEARCH.md guidelines:
- 推理逻辑
- 线索铺设
- 公平性原则
""",
                "urban": """
Use URBAN_GENRE_RESEARCH.md guidelines:
- 职场规则
- 真实感
- 现代生活
"""
            }

            genre_specific = genre_prompts.get(genre.lower(), "")
            return f"""
Generate a {genre} novel chapter with genre-specific optimization.

{genre_specific}

Context:
{context}

Instructions:
- Apply genre-specific writing techniques
- Use genre-appropriate tropes and patterns
- Maintain genre tone and style
"""

        elif version == PromptVersion.V3:
            # Tool-enhanced prompt
            return f"""
Generate a novel chapter with query tool assistance.

Available Tools:
- Character Tracker: 了解角色踪迹
- Foreshadowing Query: 检查未支付伏笔
- World Setting Query: 查看世界观设定
- Timeline Viewer: 查看剧情时间线

Context:
{context}

Instructions:
- Use tools to ensure consistency
- Check character appearances
- Verify foreshadowing
- Maintain world rules
"""

        elif version == PromptVersion.V4:
            # A/B-optimized prompt (based on previous tests)
            return f"""
Generate an optimized novel chapter.

Best Practices (from A/B testing):
- Start with hook
- Maintain pacing
- Use show, don't tell
- Include sensory details

Context:
{context}

Instructions:
- Apply proven techniques
- Focus on reader engagement
- Balance action and dialogue
- End with cliffhanger
"""

        return ""

    async def get_statistics(
        self,
        test_id: str
    ) -> Dict[str, Any]:
        """
        Get A/B test statistics

        Args:
            test_id: Test identifier

        Returns:
            Test statistics
        """
        # Mock statistics
        return {
            "test_id": test_id,
            "total_samples": 1000,
            "v1_samples": 500,
            "v2_samples": 500,
            "v1_avg_rating": 3.8,
            "v2_avg_rating": 4.4,
            "v1_avg_edit_rate": 0.35,
            "v2_avg_edit_rate": 0.28,
            "statistical_significance": 0.001
        }
