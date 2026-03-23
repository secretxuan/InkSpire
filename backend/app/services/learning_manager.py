"""
Learning Manager Service

This module provides services for learning from user edits
and personalizing the generation experience.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc
from sqlalchemy.orm import selectinload
import logging
import re
from datetime import datetime, timedelta

from app.models.user_preference import (
    UserEdit,
    WritingStyle,
    UserPreference,
    EditPattern,
    EditType,
    GenerationQuality
)
from app.models.novel import Novel

logger = logging.getLogger(__name__)


class LearningManager:
    """
    Service for learning from user behavior and personalizing experience

    Provides functionality for:
    - Recording and analyzing user edits
    - Extracting writing style patterns
    - Adapting generation to user preferences
    - Tracking quality metrics
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize LearningManager

        Args:
            db: Database session
        """
        self.db = db

    async def record_edit(
        self,
        user_id: int,
        novel_id: int,
        chapter_id: int,
        original_text: str,
        edited_text: str,
        edit_type: EditType,
        position_in_chapter: Optional[int] = None
    ) -> UserEdit:
        """
        Record a user edit for learning

        Args:
            user_id: The user ID
            novel_id: The novel ID
            chapter_id: The chapter ID
            original_text: Original text
            edited_text: Edited text
            edit_type: Type of edit
            position_in_chapter: Position in chapter

        Returns:
            Created UserEdit object
        """
        # Calculate change magnitude
        change_magnitude = self._calculate_text_difference(original_text, edited_text)

        edit = UserEdit(
            user_id=user_id,
            novel_id=novel_id,
            chapter_id=chapter_id,
            original_text=original_text,
            edited_text=edited_text,
            edit_type=edit_type,
            position_in_chapter=position_in_chapter,
            text_length_original=len(original_text),
            text_length_edited=len(edited_text),
            change_magnitude=change_magnitude
        )

        self.db.add(edit)
        await self.db.commit()
        await self.db.refresh(edit)

        # Trigger style update periodically
        await self._maybe_update_style_profile(user_id)

        return edit

    async def analyze_edit_patterns(
        self,
        user_id: int,
        min_edits: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Analyze patterns in user edits

        Args:
            user_id: The user ID
            min_edits: Minimum number of edits to analyze

        Returns:
            List of detected patterns
        """
        edits = await self._get_user_edits(user_id, limit=100)

        if len(edits) < min_edits:
            return []

        patterns = []

        # Analyze by edit type
        edit_types = {}
        for edit in edits:
            et = edit.edit_type.value
            if et not in edit_types:
                edit_types[et] = []
            edit_types[et].append(edit)

        # Find patterns in each type
        for edit_type, type_edits in edit_types.items():
            if len(type_edits) >= 3:
                pattern = self._detect_pattern_in_edits(type_edits)
                if pattern:
                    patterns.append(pattern)

        return patterns

    async def extract_writing_style(
        self,
        user_id: int,
        min_edits: int = 20
    ) -> Optional[Dict[str, Any]]:
        """
        Extract writing style from user edits

        Args:
            user_id: The user ID
            min_edits: Minimum edits required

        Returns:
            Style profile dictionary or None
        """
        edits = await self._get_user_edits(user_id, limit=200)

        if len(edits) < min_edits:
            return None

        # Extract style features
        edited_texts = [edit.edited_text for edit in edits]

        style = {
            "sentence_length": await self._detect_sentence_length(edited_texts),
            "description_density": await self._calculate_description_density(edited_texts),
            "dialogue_ratio": await self._detect_dialogue_ratio(edited_texts),
            "vocabulary_richness": await self._calculate_vocabulary_richness(edited_texts),
            "sample_size": len(edited_texts),
            "confidence": min(len(edits) / 100.0, 1.0)  # More edits = higher confidence
        }

        return style

    async def adapt_prompt_to_style(
        self,
        user_id: int,
        base_prompt: str,
        genre: str,
        chapter_number: int = 1
    ) -> str:
        """
        Adapt generation prompt to user's writing style

        Args:
            user_id: The user ID
            base_prompt: Original prompt
            genre: Novel genre
            chapter_number: Current chapter number

        Returns:
            Adapted prompt with style instructions
        """
        style = await self.extract_writing_style(user_id, min_edits=10)

        if not style:
            return base_prompt

        # Build style instructions
        style_instructions = []

        # Sentence length
        if style["sentence_length"] == "long":
            style_instructions.append("使用较长的句子，注重细节描写和氛围营造")
        elif style["sentence_length"] == "short":
            style_instructions.append("使用简练的短句，节奏明快")

        # Description density
        if style["description_density"] > 0.6:
            style_instructions.append("增加环境描写和细节刻画，让场景更生动")
        elif style["description_density"] < 0.3:
            style_instructions.append("保持简洁，重点在情节推进")

        # Dialogue style
        if style["dialogue_ratio"] > 0.4:
            style_instructions.append("增加对话，通过对话展现人物性格和情节")

        # Combine with base prompt
        if style_instructions:
            adapted_prompt = f"""{base_prompt}

## 用户风格偏好

基于历史编辑记录，检测到以下风格偏好：
{chr(10).join([f"- {inst}" for inst in style_instructions])}

请尽量贴合这些风格特征进行创作。
"""
        else:
            adapted_prompt = base_prompt

        return adapted_prompt

    async def get_style_recommendations(
        self,
        user_id: int,
        genre: str
    ) -> List[Dict[str, Any]]:
        """
        Get style-based recommendations

        Args:
            user_id: The user ID
            genre: Novel genre

        Returns:
            List of recommendations
        """
        style = await self.extract_writing_style(user_id, min_edits=10)

        if not style:
            return []

        recommendations = []

        # Based on style analysis
        if style["description_density"] < 0.3:
            recommendations.append({
                "type": "enhancement",
                "priority": "medium",
                "suggestion": "建议增加描写细节，可以提升场景的沉浸感"
            })

        if style["vocabulary_richness"] < 0.5:
            recommendations.append({
                "type": "vocabulary",
                "priority": "low",
                "suggestion": "可以尝试使用更多样的词汇，避免重复"
            })

        return recommendations

    async def build_user_profile(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Build complete user profile

        Args:
            user_id: The user ID

        Returns:
            User profile dictionary
        """
        # Get writing style
        style = await self.extract_writing_style(user_id, min_edits=0)

        # Get user preferences
        pref_result = await self.db.execute(
            select(UserPreference).where(UserPreference.user_id == user_id)
        )
        preferences = pref_result.scalar_one_or_none()

        # Get edit patterns
        patterns = await self.analyze_edit_patterns(user_id, min_edits=0)

        # Build profile
        profile = {
            "user_id": user_id,
            "style": style or {},
            "preferences": {
                "description_level": preferences.preferred_description_level if preferences else "medium",
                "pacing": preferences.preferred_pacing if preferences else "medium",
                "dialogue_style": preferences.preferred_dialogue_style if preferences else "natural"
            } if preferences else {},
            "edit_patterns": patterns,
            "total_edits": len(await self._get_user_edits(user_id)),
            "last_updated": datetime.now().isoformat()
        }

        return profile

    async def update_user_preferences(
        self,
        user_id: int,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update user preferences

        Args:
            user_id: The user ID
            preferences: Preferences to update

        Returns:
            Updated preferences
        """
        result = await self.db.execute(
            select(UserPreference).where(UserPreference.user_id == user_id)
        )
        user_pref = result.scalar_one_or_none()

        if not user_pref:
            user_pref = UserPreference(user_id=user_id)
            self.db.add(user_pref)

        # Update fields
        for key, value in preferences.items():
            if hasattr(user_pref, key):
                setattr(user_pref, key, value)

        await self.db.commit()
        await self.db.refresh(user_pref)

        return {
            "user_id": user_id,
            "updated_fields": list(preferences.keys())
        }

    async def get_personalized_hints(
        self,
        user_id: int,
        chapter_number: int,
        genre: str
    ) -> List[str]:
        """
        Get personalized generation hints based on user behavior

        Args:
            user_id: The user ID
            chapter_number: Chapter number
            genre: Novel genre

        Returns:
            List of hints
        """
        hints = []

        # Get style-based hints
        style = await self.extract_writing_style(user_id, min_edits=5)

        if style:
            if style["description_density"] > 0.6:
                hints.append("用户偏好详细描写，请增加场景刻画")
            if style["sentence_length"] == "long":
                hints.append("用户偏好长句，注重细节展开")

        # Get pattern-based hints
        patterns = await self.analyze_edit_patterns(user_id, min_edits=5)

        for pattern in patterns:
            if pattern["type"] == "description_enhancement":
                hints.append(f"用户倾向于：{pattern['description']}")

        return hints

    async def track_generation_quality(
        self,
        user_id: int,
        novel_id: int,
        chapter_id: int,
        ai_content_ratio: float,
        edit_count: int = 0
    ) -> GenerationQuality:
        """
        Track quality of generated content

        Args:
            user_id: The user ID
            novel_id: The novel ID
            chapter_id: The chapter ID
            ai_content_ratio: Ratio of AI-generated content
            edit_count: Number of user edits

        Returns:
            GenerationQuality record
        """
        quality = GenerationQuality(
            user_id=user_id,
            novel_id=novel_id,
            chapter_id=chapter_id,
            ai_content_ratio=ai_content_ratio,
            edit_count=edit_count,
            edit_intensity=edit_count / 100.0  # Normalize
        )

        self.db.add(quality)
        await self.db.commit()
        await self.db.refresh(quality)

        return quality

    # Helper methods

    async def _get_user_edits(
        self,
        user_id: int,
        limit: int = 100
    ) -> List[UserEdit]:
        """Get user's edit history"""
        result = await self.db.execute(
            select(UserEdit)
            .where(UserEdit.user_id == user_id)
            .order_by(desc(UserEdit.created_at))
            .limit(limit)
        )
        return result.scalars().all()

    async def _maybe_update_style_profile(
        self,
        user_id: int
    ):
        """Update style profile if enough new data"""
        # Check if we have enough new edits
        recent_edits = await self._get_user_edits(user_id, limit=50)

        if len(recent_edits) >= 10:
            # Extract new style
            new_style = await self.extract_writing_style(user_id, min_edits=10)

            if new_style:
                # Update or create style record
                result = await self.db.execute(
                    select(WritingStyle).where(WritingStyle.user_id == user_id)
                )
                style_record = result.scalar_one_or_none()

                if style_record:
                    # Update existing
                    style_record.characteristics = new_style
                    style_record.sample_size += len(recent_edits)
                    style_record.last_updated = datetime.now()
                else:
                    # Create new
                    style_record = WritingStyle(
                        user_id=user_id,
                        characteristics=new_style,
                        sample_size=len(recent_edits),
                        confidence_score=new_style.get("confidence", 0.5)
                    )
                    self.db.add(style_record)

                await self.db.commit()

    def _calculate_text_difference(self, text1: str, text2: str) -> float:
        """Calculate difference between two texts (0-1)"""
        if not text1 or not text2:
            return 0.0

        # Simple word-level difference
        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1 & words2
        union = words1 | words2

        if not union:
            return 0.0

        return 1.0 - (len(intersection) / len(union))

    def _detect_pattern_in_edits(self, edits: List[UserEdit]) -> Optional[Dict[str, Any]]:
        """Detect common pattern in edits"""
        if len(edits) < 3:
            return None

        # Analyze edit characteristics
        avg_length_increase = 0
        description_count = 0

        for edit in edits:
            length_diff = edit.text_length_edited - edit.text_length_original
            avg_length_increase += length_diff

            # Check for description additions
            desc_keywords = ["描写", "刻画", "展现", "呈现", "仿佛", "犹如"]
            if any(kw in edit.edited_text for kw in desc_keywords):
                description_count += 1

        avg_length_increase /= len(edits)

        # Determine pattern type
        if description_count >= len(edits) * 0.6:
            return {
                "type": "description_enhancement",
                "description": "用户倾向于增加描写性内容",
                "frequency": len(edits),
                "confidence": min(description_count / len(edits), 1.0)
            }

        if avg_length_increase > 10:
            return {
                "type": "elaboration",
                "description": "用户倾向于扩写内容",
                "frequency": len(edits),
                "confidence": 0.7
            }

        return None

    async def _detect_sentence_length(self, texts: List[str]) -> str:
        """Detect preferred sentence length"""
        total_sentences = 0
        long_sentences = 0
        short_sentences = 0

        for text in texts:
            sentences = re.split(r'[。！？]', text)
            for sentence in sentences:
                if len(sentence.strip()) > 0:
                    total_sentences += 1
                    if len(sentence) > 30:
                        long_sentences += 1
                    else:
                        short_sentences += 1

        if total_sentences == 0:
            return "medium"

        long_ratio = long_sentences / total_sentences

        if long_ratio > 0.6:
            return "long"
        elif long_ratio < 0.3:
            return "short"
        else:
            return "medium"

    async def _calculate_description_density(self, texts: List[str]) -> float:
        """Calculate description density (0-1)"""
        if not texts:
            return 0.5

        total_words = 0
        desc_words = 0

        desc_keywords = [
            "描写", "刻画", "展现", "呈现", "仿佛", "犹如", "宛如",
            "美丽", "壮观", "精致", "细腻", "生动", "逼真"
        ]

        for text in texts:
            words = text.split()
            total_words += len(words)

            for word in words:
                if any(kw in word for kw in desc_keywords):
                    desc_words += 1

        if total_words == 0:
            return 0.0

        return min(desc_words / total_words * 5, 1.0)  # Normalize

    async def _detect_dialogue_ratio(self, texts: List[str]) -> float:
        """Detect dialogue ratio (0-1)"""
        if not texts:
            return 0.0

        total_chars = 0
        dialogue_chars = 0

        for text in texts:
            total_chars += len(text)

            # Count dialogue (rough estimation)
            dialogue_matches = re.findall(r'["「『].*?["」』]', text)
            for match in dialogue_matches:
                dialogue_chars += len(match)

        if total_chars == 0:
            return 0.0

        return dialogue_chars / total_chars

    async def _calculate_vocabulary_richness(self, texts: List[str]) -> float:
        """Calculate vocabulary richness (0-1)"""
        if not texts:
            return 0.5

        all_words = set()
        total_words = 0

        for text in texts:
            words = text.split()
            all_words.update(words)
            total_words += len(words)

        if total_words == 0:
            return 0.0

        # Richness = unique words / total words
        return min(len(all_words) / total_words, 1.0)
