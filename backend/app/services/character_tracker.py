"""
Character Appearance Tracker Service

This module enables LLMs to query character appearances and activities
across chapters to ensure consistency and proper character development.

Key features:
- Track which chapters a character appears in
- Extract character actions and dialogue
- Monitor relationship development
- Track power progression (for cultivation novels)
- Provide character summaries
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import re
import logging
from dataclasses import dataclass, field
from datetime import datetime

from app.models.chapter import Chapter
from app.models.novel import Novel
from app.models.character import Character, CharacterRelationship


logger = logging.getLogger(__name__)


@dataclass
class CharacterScene:
    """A scene where the character appears"""
    content: str
    action: str  #出场, 战斗, 对话, 修炼, etc.
    dialogue_count: int = 0
    emotion: str = "平静"  # 自信, 愤怒, 悲伤, etc.


@dataclass
class CharacterAppearance:
    """Character appearance in a chapter"""
    chapter_number: int
    chapter_title: str
    character_name: str = ""
    scenes: List[Dict[str, Any]] = field(default_factory=list)
    relationships_developed: List[str] = field(default_factory=list)
    power_level: Optional[str] = None  # For cultivation novels
    personality_traits: List[str] = field(default_factory=list)
    location: Optional[str] = None


class CharacterTracker:
    """
    Character appearance and activity tracker

    Enables querying character activities across chapters:
    - Which chapters they appear in
    - What they did in each chapter
    - How their relationships developed
    - Power/ability progression
    - Personality consistency
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize CharacterTracker

        Args:
            db: Database session
        """
        self.db = db

    @staticmethod
    def _chapter_no(chapter: Chapter) -> int:
        """Support both ORM field `chapter_number` and legacy/mock field `number`."""
        chapter_number = getattr(chapter, "chapter_number", None)
        if isinstance(chapter_number, int):
            return chapter_number
        legacy_number = getattr(chapter, "number", None)
        if isinstance(legacy_number, int):
            return legacy_number
        return 0

    async def _list_character_names(self, novel_id: int, limit: int = 8) -> List[str]:
        """Get candidate character names from structured character table."""
        query = (
            select(Character)
            .where(Character.novel_id == novel_id)
            .order_by(Character.id)
            .limit(limit)
        )
        result = await self.db.execute(query)
        return [c.name for c in result.scalars().all() if c.name]

    async def track_character_appearances(
        self,
        novel_id: int,
        character_name: str,
        start_chapter: Optional[int] = None,
        end_chapter: Optional[int] = None
    ) -> List[CharacterAppearance]:
        """
        Track all appearances of a character

        Args:
            novel_id: The novel ID
            character_name: Character name to track
            start_chapter: Optional start chapter (inclusive)
            end_chapter: Optional end chapter (inclusive)

        Returns:
            List of character appearances across chapters
        """
        # Empty name means "track top known characters" for context aggregation.
        if not character_name:
            names = await self._list_character_names(novel_id=novel_id)
            combined: List[CharacterAppearance] = []
            for name in names:
                entries = await self.track_character_appearances(
                    novel_id=novel_id,
                    character_name=name,
                    start_chapter=start_chapter,
                    end_chapter=end_chapter,
                )
                combined.extend(entries)
            return combined

        # Get chapters
        chapters = await self._get_novel_chapters(
            novel_id=novel_id,
            start_chapter=start_chapter,
            end_chapter=end_chapter
        )

        appearances = []

        for chapter in chapters:
            # Check if character appears in this chapter
            if character_name not in chapter.content:
                continue

            # Extract scenes with this character
            scenes = await self._extract_scenes(
                content=chapter.content,
                character_name=character_name
            )

            if not scenes:
                continue

            # Extract relationships
            relationships = await self._extract_relationships(
                content=chapter.content,
                character_name=character_name
            )

            # Detect power level (for cultivation novels)
            power_level = await self._detect_power_level(
                content=chapter.content,
                character_name=character_name
            )

            # Detect location
            location = await self._detect_location(
                content=chapter.content,
                character_name=character_name
            )

            appearance = CharacterAppearance(
                character_name=character_name,
                chapter_number=self._chapter_no(chapter),
                chapter_title=chapter.title or f"第{self._chapter_no(chapter)}章",
                scenes=scenes,
                relationships_developed=relationships,
                power_level=power_level,
                location=location
            )

            appearances.append(appearance)

        logger.info(f"Found {len(appearances)} appearances for {character_name}")

        return appearances

    async def get_character_summary(
        self,
        novel_id: int,
        character_name: str
    ) -> Dict[str, Any]:
        """
        Get comprehensive character summary

        Args:
            novel_id: The novel ID
            character_name: Character name

        Returns:
            Character summary with statistics
        """
        appearances = await self.track_character_appearances(
            novel_id=novel_id,
            character_name=character_name
        )

        if not appearances:
            return {
                "character_name": character_name,
                "total_appearances": 0,
                "message": "Character not found in novel"
            }

        # Extract unique relationships
        all_relationships = set()
        for appearance in appearances:
            all_relationships.update(appearance.relationships_developed)

        # Extract power progression
        power_progression = []
        for appearance in appearances:
            if appearance.power_level:
                power_progression.append({
                    "chapter": appearance.chapter_number,
                    "level": appearance.power_level
                })

        # Count total actions
        total_actions = sum(len(appearance.scenes) for appearance in appearances)

        return {
            "character_name": character_name,
            "total_appearances": len(appearances),
            "first_appearance": {
                "chapter": appearances[0].chapter_number,
                "title": appearances[0].chapter_title
            },
            "last_appearance": {
                "chapter": appearances[-1].chapter_number,
                "title": appearances[-1].chapter_title
            },
            "total_actions": total_actions,
            "relationship_network": list(all_relationships),
            "power_progression": power_progression,
            "appearances": [a.__dict__ for a in appearances]
        }

    async def _get_novel_chapters(
        self,
        novel_id: int,
        start_chapter: Optional[int] = None,
        end_chapter: Optional[int] = None
    ) -> List[Chapter]:
        """Get chapters from database"""
        query = select(Chapter).where(Chapter.novel_id == novel_id)

        if start_chapter is not None:
            query = query.where(Chapter.chapter_number >= start_chapter)

        if end_chapter is not None:
            query = query.where(Chapter.chapter_number <= end_chapter)

        query = query.order_by(Chapter.chapter_number)

        result = await self.db.execute(query)
        chapters = result.scalars().all()

        # Log for debugging
        logger.info(f"Retrieved {len(chapters)} chapters for novel {novel_id} "
                   f"(start={start_chapter}, end={end_chapter})")

        return chapters

    async def _extract_scenes(
        self,
        content: str,
        character_name: str
    ) -> List[Dict[str, Any]]:
        """
        Extract scenes where character appears

        Strategy:
        1. Split content into paragraphs
        2. Find paragraphs containing character name
        3. Extract context around those paragraphs
        4. Classify scene type (action, dialogue, etc.)
        5. Detect emotion
        """
        scenes = []
        paragraphs = content.split('\n')

        for i, paragraph in enumerate(paragraphs):
            if character_name not in paragraph:
                continue

            # Extract context (previous and next paragraphs)
            context_start = max(0, i - 1)
            context_end = min(len(paragraphs), i + 2)
            context = '\n'.join(paragraphs[context_start:context_end])

            # Detect action type
            action = await self._classify_action(context, character_name)

            # Count dialogue
            dialogue_count = await self._count_dialogue(context, character_name)

            # Detect emotion
            emotion = await self._detect_emotion(context, character_name)

            scenes.append({
                "content": context.strip(),
                "action": action,
                "dialogue_count": dialogue_count,
                "emotion": emotion
            })

        return scenes

    async def _classify_action(
        self,
        content: str,
        character_name: str
    ) -> str:
        """Classify the type of action in the scene"""
        action_keywords = {
            "战斗": ["拔剑", "出招", "剑气", "战", "击败", "受伤", "闪避"],
            "对话": ["说", "道", "问", "答", "道", "说道"],
            "修炼": ["修炼", "突破", "炼气", "打坐", "运转", "吸收"],
            "出场": ["走出", "来到", "出现", "现身"],
            "移动": ["飞", "赶路", "来到", "前往"],
            "思考": ["心中", "暗想", "沉思", "思量"],
            "描写": ["身穿", "长相", "神态", "目光"]
        }

        max_matches = 0
        best_action = "其他"

        for action, keywords in action_keywords.items():
            matches = sum(1 for kw in keywords if kw in content)
            if matches > max_matches:
                max_matches = matches
                best_action = action

        return best_action

    async def _count_dialogue(
        self,
        content: str,
        character_name: str
    ) -> int:
        """Count how many times character speaks"""
        count = 0

        # Pattern 1: character_name + speech verb + quote
        # Example: 李云说道："你好"
        speech_verbs = r'(说道|道|问|答|喝|喊|怒喝|笑道|问道|答道|点头|拱手|抱拳|沉声|淡然|冷笑|嘿嘿|嘿道)'
        pattern1 = rf'{character_name}[^"\"\'』」」]{{0,5}}{speech_verbs}[^"\"\'』」」]{{0,3}}["|\"|\'|『|「]'
        matches1 = re.findall(pattern1, content)
        count += len(matches1)

        # Pattern 2: quote + speech tag + character_name
        # Example: "你好，"李云说道
        pattern2 = rf'["|\"|\'|『|「][^"\"\'』」」]+["|\"|\'|』|」][^"\"\'』」」]{0,10}{character_name}'
        matches2 = re.findall(pattern2, content)
        count += len(matches2)

        # Pattern 3: character_name directly followed by quote (with optional punctuation)
        # Example: 李云："你好"
        pattern3 = rf'{character_name}[:：]["|\"|\'|『|「]'
        matches3 = re.findall(pattern3, content)
        count += len(matches3)

        return min(count, 20)  # Cap at 20 to avoid overcounting

    async def _detect_emotion(
        self,
        scene: str,
        character_name: str
    ) -> str:
        """Detect character's emotional state in the scene"""
        emotion_keywords = {
            "自信": ["自信", "信心", "定能", "必然"],
            "豪迈": ["豪气", "长啸", "大笑", "仰天"],
            "愤怒": ["怒", "咬牙", "愤怒", "恨"],
            "悲伤": ["悲伤", "痛苦", "泪", "痛哭"],
            "兴奋": ["兴奋", "激动", "欣喜"],
            "恐惧": ["恐惧", "害怕", "颤抖"],
            "冷静": ["冷静", "淡然", "平静"],
            "疑惑": ["疑惑", "不解", "奇怪", "疑惑"]
        }

        max_matches = 0
        best_emotion = "平静"

        for emotion, keywords in emotion_keywords.items():
            matches = sum(1 for kw in keywords if kw in scene)
            if matches > max_matches:
                max_matches = matches
                best_emotion = emotion

        return best_emotion

    async def _extract_relationships(
        self,
        content: str,
        character_name: str
    ) -> List[str]:
        """
        Extract other characters mentioned in relation to this character

        Strategy:
        1. Find sentences with character name
        2. Look for other character names (2-3 chars)
        3. Look for relationship indicators (师兄, 师父, etc.)
        4. Extract character names
        """
        relationships = []

        # Common relationship titles
        relationship_titles = [
            "师兄", "师弟", "师姐", "师妹",
            "师父", "师傅", "师尊", "长老",
            "宗主", "掌门", "寨主", "帮主",
            "道友", "前辈", "后辈"
        ]

        # Find sentences with character name
        sentences = re.split(r'[。！？]', content)

        for sentence in sentences:
            if character_name not in sentence:
                continue

            # Look for direct name mentions first (pattern: "李云看着张三")
            # Find 2-3 character words that are likely names
            # Note: Use {{ and }} to escape braces in f-strings for regex quantifiers
            name_pattern = rf'{character_name}[看着对对向走向来到]{{1,3}}([\u4e00-\u9fa5]{{2,3}})'
            name_matches = re.findall(name_pattern, sentence)
            for match in name_matches:
                if match not in relationships:
                    # Filter out common non-name words
                    if match not in ["前方", "远处", "周围", "天空", "地面", "手中", "身上"]:
                        relationships.append(match)

            # Look for other names near relationship titles
            for title in relationship_titles:
                if title in sentence:
                    # Try to extract name before the title
                    # Pattern: "张师兄" -> extract "张"
                    pattern = rf'([\u4e00-\u9fa5]{{1,3}}){title}'
                    matches = re.findall(pattern, sentence)
                    for match in matches:
                        if match != character_name and match not in relationships:
                            # Filter out common non-name words
                            if match not in ["这位", "那个", "一个", "只见", "听到", "心中"]:
                                # Check if there's a longer name (2-3 chars) before this title
                                # by looking for pattern like "张三师兄" -> extract "张三"
                                long_pattern = rf'([\u4e00-\u9fa5]{{2,3}}){title}'
                                long_matches = re.findall(long_pattern, sentence)
                                if long_matches and long_matches[0] != character_name:
                                    relationships.append(long_matches[0])
                                else:
                                    relationships.append(match)

                # Also check for "张三师兄" pattern (name before title)
                title_pattern = rf'{character_name}.*?([\u4e00-\u9fa5]{{2,3}}){title}'
                title_matches = re.findall(title_pattern, sentence)
                for match in title_matches:
                    if match not in relationships and match not in ["这位", "那个", "一个"]:
                        relationships.append(match)

        return relationships

    async def _detect_power_level(
        self,
        content: str,
        character_name: str
    ) -> Optional[str]:
        """
        Detect character's cultivation level (for cultivation novels)

        Returns:
            Power level string or None
        """
        # Common cultivation level names
        cultivation_levels = [
            "炼气期", "筑基期", "金丹期", "元婴期",
            "化神期", "炼虚期", "合体期", "大乘期", "渡劫期",
            "凝气", "先天", "金丹", "元婴", "化神"
        ]

        # Look for character name near cultivation level
        for level in cultivation_levels:
            if level in content:
                # Check if it's related to our character
                context_window = 20
                level_index = content.find(level)

                # Get context around the level mention
                start = max(0, level_index - context_window)
                end = min(len(content), level_index + context_window)
                context = content[start:end]

                if character_name in context:
                    # Try to extract specific layer (e.g., 炼气期三层)
                    layer_pattern = rf'{level}([一二三四五六七八九十百千万\d]+)[层阶段期]'
                    layer_match = re.search(layer_pattern, content)

                    if layer_match:
                        return f"{level}{layer_match.group(1)}层"

                    return level

        return None

    async def _detect_location(
        self,
        content: str,
        character_name: str
    ) -> Optional[str]:
        """
        Detect where the character is in this scene

        Returns:
            Location string or None
        """
        # Common location indicators
        location_patterns = [
            r'在([\u4e00-\u9fa5]{2,6})(山|峰|谷|洞|殿|阁|楼|城|镇|村|寨|宗门|门派)',
            r'进入([\u4e00-\u9fa5]{2,10})',
            r'来到([\u4e00-\u9fa5]{2,10})',
            r'([\u4e00-\u9fa5]{2,10})中'
        ]

        for pattern in location_patterns:
            matches = re.findall(pattern, content)
            if matches:
                for match in matches:
                    if isinstance(match, tuple):
                        location = match[0]
                    else:
                        location = match

                    # Check if it's near character name
                    if character_name in content:
                        return location

        return None
