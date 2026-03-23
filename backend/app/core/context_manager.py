"""
ContextManager - CORE INNOVATION

This module implements the chapter summary mechanism that enables unlimited novel length
by compressing each chapter into a summary (1/20 to 1/100 of original length) and using
these summaries as context for generating subsequent chapters.

Key insight: We don't need to include ALL previous chapters in context - just:
1. The full outline
2. All previous chapter summaries (cumulative, but compressed)
3. The previous chapter in full (for immediate continuity)

This allows generating novels of 1M+ words while staying within LLM context limits.
"""

from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import json
import redis.asyncio as redis

from app.models.novel import Novel
from app.models.outline import Outline
from app.models.chapter import Chapter
from app.models.character import Character, CharacterRelationship
from app.models.chapter_dependency import ChapterDependency
from app.services.llm.base import BaseLLM, GenerationConfig

# Import query tools
from app.services.character_tracker import CharacterTracker
from app.services.foreshadowing_query import ForeshadowingQuery
from app.services.world_setting_query import WorldSettingQuery
from app.services.timeline_viewer import TimelineViewer


class GenerationContext:
    """Context data for chapter generation"""

    def __init__(
        self,
        outline: str,
        previous_summaries: list[str],
        previous_chapter: Optional[str],
        current_chapter_number: int,
        total_chapters: int,
        genre: str,
        tool_context: Optional[Dict[str, Any]] = None,  # NEW: Tool context
    ):
        self.outline = outline
        self.previous_summaries = previous_summaries
        self.previous_chapter = previous_chapter
        self.current_chapter_number = current_chapter_number
        self.total_chapters = total_chapters
        self.genre = genre
        self.tool_context = tool_context or {}  # NEW: Tool context

    def to_prompt_context(self) -> str:
        """Convert context to a formatted prompt string"""
        parts = []

        # Add outline
        parts.append(f"=== NOVEL OUTLINE ===\n{self.outline}\n")

        # Add chapter number context
        parts.append(f"=== CURRENT CHAPTER ===\nChapter {self.current_chapter_number} of {self.total_chapters}\n")

        # Add previous summaries (cumulative context)
        if self.previous_summaries:
            parts.append("=== PREVIOUS CHAPTER SUMMARIES ===")
            for i, summary in enumerate(self.previous_summaries, 1):
                parts.append(f"\nChapter {i} Summary:\n{summary}\n")

        # Add previous chapter in full (for continuity)
        if self.previous_chapter:
            parts.append(f"=== PREVIOUS CHAPTER (FULL) ===\n{self.previous_chapter}\n")

        # NEW: Add tool context if available
        if self.tool_context:
            parts.append("\n=== QUERY TOOLS CONTEXT ===\n")
            parts.append(self._format_tool_context())

        return "\n".join(parts)

    def _format_tool_context(self) -> str:
        """Format tool context for prompt"""
        parts = []

        # Character tracking
        if "character_tracking" in self.tool_context:
            char_info = self.tool_context["character_tracking"]
            if char_info.get("main_characters"):
                parts.append("\n【主要角色踪迹】")
                for char_name, char_data in char_info["main_characters"].items():
                    parts.append(f"- {char_name}: 出现{char_data.get('appearances', 0)}次")
                    if char_data.get("power_level"):
                        parts.append(f"  当前等级: {char_data['power_level']}")

        # Foreshadowing
        if "foreshadowing" in self.tool_context:
            foreshadow_info = self.tool_context["foreshadowing"]
            if foreshadow_info.get("pending"):
                parts.append(f"\n【未支付伏笔】(共{len(foreshadow_info['pending'])}个)")
                for foreshadow in foreshadow_info["pending"][:3]:  # 只显示前3个
                    parts.append(f"- {foreshadow.get('description', '未知')}")
                    parts.append(f"  紧急度: {foreshadow.get('urgency', 'unknown')}")

        # World settings
        if "world_settings" in self.tool_context:
            world_info = self.tool_context["world_settings"]
            if world_info:
                parts.append("\n【世界观设定】")
                for setting_type, settings in world_info.items():
                    if isinstance(settings, dict):
                        setting_name = settings.get("name") or settings.get("title") or settings.get("system")
                        if setting_name:
                            parts.append(f"- {setting_type}: {setting_name}")
                        elif settings:
                            parts.append(f"- {setting_type}: 已定义{len(settings)}项规则")

        # Character relationships
        if "character_relationships" in self.tool_context:
            rel_info = self.tool_context["character_relationships"]
            if rel_info.get("key_relationships"):
                parts.append("\n【角色关系】")
                for rel in rel_info["key_relationships"][:5]:
                    parts.append(
                        f"- {rel.get('source', '角色A')} -{rel.get('relationship_type', '关联')}-> {rel.get('target', '角色B')} "
                        f"(强度{rel.get('intensity', 5)})"
                    )

        # Chapter dependencies
        if "chapter_dependencies" in self.tool_context:
            dep_info = self.tool_context["chapter_dependencies"]
            due = dep_info.get("due", [])
            if due:
                parts.append("\n【章节依赖（当前应处理）】")
                for dep in due[:5]:
                    parts.append(
                        f"- 第{dep.get('from_chapter')}章 -> 第{dep.get('to_chapter')}章: "
                        f"{dep.get('description', '未命名依赖')}"
                    )

        # Timeline events
        if "timeline" in self.tool_context:
            timeline_info = self.tool_context["timeline"]
            if timeline_info.get("recent_events"):
                parts.append(f"\n【近期剧情事件】")
                for event in timeline_info["recent_events"][-3:]:  # 最近3个事件
                    parts.append(f"- 第{event.get('chapter', '?')}章: {event.get('description', '未知')}")
                    parts.append(f"  类型: {event.get('event_type', 'unknown')}")

        return "\n".join(parts)


class ContextManager:
    """
    CORE INNOVATION: Manages chapter summaries and context building

    This class implements the key innovation that enables unlimited novel generation:
    - Each chapter is summarized to 1/20-1/100 of its original length
    - Summaries preserve: foreshadowing, suspense, character changes, key plot points
    - Context for chapter N = outline + all summaries + chapter N-1 (full)
    """

    def __init__(self, db: AsyncSession, redis_client: Optional[redis.Redis] = None):
        self.db = db
        self.redis = redis_client

    async def build_context_for_chapter(
        self,
        novel_id: int,
        chapter_number: int,
        llm: BaseLLM,
        genre: Optional[str] = None
    ) -> GenerationContext:
        """
        Build context for generating chapter N

        Context includes:
        1. Full novel outline
        2. All previous chapter summaries (chapters 1 to N-1)
        3. Previous chapter (N-1) full content
        4. Genre information

        Args:
            novel_id: The novel ID
            chapter_number: The chapter number to generate (1-indexed)
            llm: LLM instance for generating summaries if needed
            genre: Optional genre override

        Returns:
            GenerationContext with all necessary context

        Raises:
            ValueError: If novel or outline not found
        """
        # Fetch novel with outline
        result = await self.db.execute(
            select(Novel)
            .options(selectinload(Novel.outline))
            .where(Novel.id == novel_id)
        )
        novel = result.scalar_one_or_none()

        if not novel:
            raise ValueError(f"Novel with ID {novel_id} not found")

        if not novel.outline:
            raise ValueError(f"Novel {novel_id} has no outline")

        # Get genre from novel or parameter
        genre = genre or novel.genre or "general fiction"

        # Get outline content
        outline_content = novel.outline.content

        # Get all previous chapters (1 to chapter_number - 1)
        result = await self.db.execute(
            select(Chapter)
            .where(Chapter.novel_id == novel_id)
            .where(Chapter.chapter_number < chapter_number)
            .where(Chapter.status == "completed")
            .order_by(Chapter.chapter_number)
        )
        previous_chapters = result.scalars().all()

        # Extract summaries and previous chapter
        previous_summaries = []
        previous_chapter_content = None

        for chapter in previous_chapters:
            # If summary exists, use it; otherwise generate it
            if chapter.summary:
                summary = chapter.summary
            else:
                # Generate summary on-the-fly if missing
                summary = await self.generate_summary(
                    chapter.content,
                    genre,
                    llm
                )
                # Save the summary
                await self.save_summary(chapter.id, summary)

            previous_summaries.append(summary)

            # Keep track of the immediately previous chapter
            if chapter.chapter_number == chapter_number - 1:
                previous_chapter_content = chapter.content

        # === NEW: Query tools integration ===
        # Initialize query tools
        character_tracker = CharacterTracker(self.db)
        foreshadowing_query = ForeshadowingQuery(self.db)
        world_setting_query = WorldSettingQuery(self.db)
        timeline_viewer = TimelineViewer(self.db)

        # Collect tool-enhanced context
        tool_context = await self._collect_tool_context(
            novel_id=novel_id,
            chapter_number=chapter_number,
            genre=genre,
            character_tracker=character_tracker,
            foreshadowing_query=foreshadowing_query,
            world_setting_query=world_setting_query,
            timeline_viewer=timeline_viewer
        )

        return GenerationContext(
            outline=outline_content,
            previous_summaries=previous_summaries,
            previous_chapter=previous_chapter_content,
            current_chapter_number=chapter_number,
            total_chapters=novel.outline.total_chapters,
            genre=genre,
            tool_context=tool_context,  # NEW: Add tool context
        )

    async def generate_summary(
        self,
        chapter_content: str,
        genre: str,
        llm: BaseLLM
    ) -> str:
        """
        Generate a compressed summary of a chapter (1/20 to 1/100 of original length)

        Summary must preserve:
        - Foreshadowing and suspense elements
        - Character changes and development
        - Key plot points and revelations
        - Important relationships and conflicts
        - Clues and mysteries

        Args:
            chapter_content: The full chapter content
            genre: The genre of the novel
            llm: LLM instance to use for summarization

        Returns:
            Compressed chapter summary

        Raises:
            ValueError: If chapter content is empty
        """
        if not chapter_content:
            raise ValueError("Chapter content is empty")

        # Calculate target summary length (1/20 to 1/100 of original)
        content_length = len(chapter_content)
        min_target = max(content_length // 100, 100)  # At least 100 chars
        max_target = min(content_length // 20, 5000)  # At most 5000 chars
        target_length = (min_target + max_target) // 2

        # Build summarization prompt
        system_prompt = f"""You are an expert literary analyst specializing in {genre} fiction.
Your task is to create a comprehensive yet concise chapter summary that captures ALL essential elements."""

        user_prompt = f"""Create a detailed summary of the following chapter from a {genre} novel.

The summary should be approximately {target_length} characters long.

CRITICAL - You MUST preserve and include:
1. All foreshadowing and suspense elements
2. Character changes, emotional states, and development
3. Key plot points, revelations, and turning points
4. Important relationships, conflicts, and their evolution
5. Clues, mysteries, and any information vital to future chapters
6. Setting changes and atmospheric elements
7. Any dialogue or events that have future implications

The summary will be used as context for generating future chapters, so missing information will create plot holes.

Chapter to summarize:
{chapter_content}

Summary:"""

        # Generate summary
        config = GenerationConfig(
            model=llm.DEFAULT_MODEL if hasattr(llm, 'DEFAULT_MODEL') else "claude-3-5-sonnet-20241022",
            temperature=0.3,  # Lower temperature for consistent summaries
            max_tokens=max_target // 4 + 500,  # Rough token estimate
        )

        try:
            response = await llm.generate(
                prompt=user_prompt,
                config=config,
                system_prompt=system_prompt
            )
            return response.content.strip()
        except Exception as e:
            raise Exception(f"Failed to generate chapter summary: {str(e)}")

    async def save_summary(self, chapter_id: int, summary: str):
        """
        Save chapter summary to database and cache to Redis

        Args:
            chapter_id: The chapter ID
            summary: The summary text
        """
        # Update in database
        result = await self.db.execute(
            select(Chapter).where(Chapter.id == chapter_id)
        )
        chapter = result.scalar_one_or_none()

        if chapter:
            chapter.summary = summary
            await self.db.commit()

        # Cache to Redis (24h TTL)
        if self.redis:
            cache_key = f"chapter:summary:{chapter_id}"
            try:
                await self.redis.setex(cache_key, 86400, summary)
            except Exception as e:
                # Log Redis cache failure but don't break the flow
                import logging
                logging.getLogger(__name__).warning(f"Failed to cache summary to Redis: {e}")

    async def get_cached_summary(self, chapter_id: int) -> Optional[str]:
        """
        Get chapter summary from Redis cache

        Args:
            chapter_id: The chapter ID

        Returns:
            Summary text if cached, None otherwise
        """
        if not self.redis:
            return None

        cache_key = f"chapter:summary:{chapter_id}"
        try:
            cached = await self.redis.get(cache_key)
            if cached:
                return cached.decode("utf-8")
        except Exception as e:
            # Log Redis cache failure but don't break the flow
            import logging
            logging.getLogger(__name__).warning(f"Failed to get cached summary from Redis: {e}")

        return None

    async def validate_summary_quality(
        self,
        chapter_content: str,
        summary: str,
        genre: str
    ) -> dict[str, bool]:
        """
        Validate that a summary meets quality standards

        Args:
            chapter_content: Original chapter content
            summary: Generated summary
            genre: Novel genre

        Returns:
            Dictionary with validation results
        """
        content_length = len(chapter_content)
        summary_length = len(summary)

        # Check compression ratio (should be roughly 1/20 to 1/100)
        compression_ratio = summary_length / content_length if content_length > 0 else 0
        # Relaxed validation: accept 1/200 to 1/10 as reasonable range
        valid_compression = 1/200 <= compression_ratio <= 1/10

        # Check minimum and maximum lengths (more flexible)
        min_length = max(content_length // 200, 50)  # At least 50 chars
        max_length = min(content_length // 10, 5000)  # At most 1/10 or 5000 chars
        valid_length = min_length <= summary_length <= max_length

        # Check that summary is not too short
        not_too_short = summary_length >= 50

        # Check that summary captures key elements (basic heuristic)
        has_content = len(summary.strip()) > 20

        return {
            "valid_compression": valid_compression,
            "valid_length": valid_length,
            "not_too_short": not_too_short,
            "has_content": has_content,
            "compression_ratio": compression_ratio,
            "summary_length": summary_length,
            "content_length": content_length,
        }

    async def _collect_tool_context(
        self,
        novel_id: int,
        chapter_number: int,
        genre: str,
        character_tracker: CharacterTracker,
        foreshadowing_query: ForeshadowingQuery,
        world_setting_query: WorldSettingQuery,
        timeline_viewer: TimelineViewer
    ) -> Dict[str, Any]:
        """
        Collect enhanced context from query tools

        Args:
            novel_id: The novel ID
            chapter_number: Current chapter number
            genre: Novel genre
            character_tracker: Character tracker instance
            foreshadowing_query: Foreshadowing query instance
            world_setting_query: World setting query instance
            timeline_viewer: Timeline viewer instance

        Returns:
            Dictionary containing tool-collected context
        """
        tool_context = {}

        try:
            # 1. Character tracking - Get main characters info
            # Only run if we have previous chapters
            if chapter_number > 1:
                start_chapter = max(1, chapter_number - 10)  # Last 10 chapters
                try:
                    # Try to get character appearances for common character names
                    # This is a simplified approach - in production would extract names from outline
                    appearances = await character_tracker.track_character_appearances(
                        novel_id=novel_id,
                        character_name="",  # Empty = track all
                        start_chapter=start_chapter,
                        end_chapter=chapter_number - 1
                    )

                    # Aggregate character info
                    char_info = {}
                    for appearance in appearances[:5]:  # Top 5 characters
                        char_name = appearance.character_name or "Unknown"
                        char_info[char_name] = {
                            "appearances": len(appearance.scenes) if appearance.scenes else 0,
                            "power_level": appearance.power_level,
                            "emotions": list(set(appearance.emotions)) if appearance.emotions else []
                        }

                    if char_info:
                        tool_context["character_tracking"] = {
                            "main_characters": char_info
                        }
                except Exception as e:
                    # Don't break generation if tool fails
                    import logging
                    logging.getLogger(__name__).warning(f"Character tracking failed: {e}")

            # 2. Foreshadowing - Get pending foreshadowings
            try:
                foreshadowing_ctx = await foreshadowing_query.get_foreshadowing_context(
                    novel_id=novel_id,
                    current_chapter=chapter_number,
                    min_urgency="medium"
                )

                pending = foreshadowing_ctx.pending
                if pending:
                    tool_context["foreshadowing"] = {
                        "pending": [
                            {
                                "description": fs.get("description") or "未命名伏笔",
                                "urgency": fs.get("urgency", "medium"),
                                "planted_chapter": fs.get("planted_chapter")
                            }
                            for fs in pending[:5]  # Top 5
                        ],
                        "total_count": len(pending)
                    }
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Foreshadowing query failed: {e}")

            # 2.5 Character relationships - current relationship graph
            try:
                rel_result = await self.db.execute(
                    select(CharacterRelationship)
                    .where(CharacterRelationship.novel_id == novel_id)
                    .order_by(CharacterRelationship.updated_at.desc())
                    .limit(20)
                )
                rel_rows = rel_result.scalars().all()
                if rel_rows:
                    char_ids = {
                        rel.character_id for rel in rel_rows
                    } | {
                        rel.related_character_id for rel in rel_rows
                    }
                    char_result = await self.db.execute(
                        select(Character).where(Character.id.in_(char_ids))
                    )
                    char_map = {c.id: c.name for c in char_result.scalars().all()}

                    tool_context["character_relationships"] = {
                        "key_relationships": [
                            {
                                "source": char_map.get(rel.character_id, f"#{rel.character_id}"),
                                "target": char_map.get(rel.related_character_id, f"#{rel.related_character_id}"),
                                "relationship_type": rel.relationship_type,
                                "intensity": rel.intensity,
                                "status": rel.status,
                            }
                            for rel in rel_rows[:8]
                        ]
                    }
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Character relationship query failed: {e}")

            # 3. World settings - Get relevant settings
            try:
                # Query cultivation system (if fantasy/wuxia)
                if genre in ["fantasy", "wuxia", "xianxia"]:
                    cultivation_rules = await world_setting_query.query_world_rules(
                        novel_id=novel_id,
                        rule_type="cultivation"
                    )
                    if cultivation_rules:
                        if "world_settings" not in tool_context:
                            tool_context["world_settings"] = {}
                        tool_context["world_settings"]["cultivation"] = cultivation_rules

                # Query organizations (sects, clans, etc.)
                org_rules = await world_setting_query.query_world_rules(
                    novel_id=novel_id,
                    rule_type="organization"
                )
                if org_rules:
                    if "world_settings" not in tool_context:
                        tool_context["world_settings"] = {}
                    tool_context["world_settings"]["organization"] = org_rules
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"World setting query failed: {e}")

            # 3.5 Chapter dependencies - unresolved dependencies due soon
            try:
                dep_result = await self.db.execute(
                    select(ChapterDependency)
                    .where(ChapterDependency.novel_id == novel_id)
                    .where(ChapterDependency.is_resolved.is_(False))
                    .where(ChapterDependency.from_chapter < chapter_number)
                    .order_by(ChapterDependency.to_chapter.asc())
                    .limit(20)
                )
                dep_rows = dep_result.scalars().all()
                if dep_rows:
                    due = [d for d in dep_rows if d.to_chapter <= chapter_number]
                    upcoming = [d for d in dep_rows if d.to_chapter > chapter_number]
                    tool_context["chapter_dependencies"] = {
                        "due": [
                            {
                                "from_chapter": d.from_chapter,
                                "to_chapter": d.to_chapter,
                                "description": d.description,
                                "dependency_type": d.dependency_type.value if hasattr(d.dependency_type, "value") else str(d.dependency_type),
                            }
                            for d in due[:8]
                        ],
                        "upcoming": [
                            {
                                "from_chapter": d.from_chapter,
                                "to_chapter": d.to_chapter,
                                "description": d.description,
                                "dependency_type": d.dependency_type.value if hasattr(d.dependency_type, "value") else str(d.dependency_type),
                            }
                            for d in upcoming[:8]
                        ],
                    }
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Chapter dependency query failed: {e}")

            # 4. Timeline - Get recent events
            try:
                start_chapter = max(1, chapter_number - 5)
                timeline = await timeline_viewer.get_timeline_view(
                    novel_id=novel_id,
                    start_chapter=start_chapter,
                    end_chapter=chapter_number - 1
                )

                # Extract recent events
                recent_events = [
                    {
                        "chapter": event.chapter,
                        "description": event.description,
                        "event_type": event.event_type,
                        "significance": event.significance
                    }
                    for event in timeline.events[-5:]  # Last 5 events
                ]

                if recent_events:
                    tool_context["timeline"] = {
                        "recent_events": recent_events,
                        "total_events": len(timeline.events)
                    }
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Timeline query failed: {e}")

        except Exception as e:
            # Don't break generation if tools fail
            import logging
            logging.getLogger(__name__).error(f"Tool context collection failed: {e}")

        return tool_context
