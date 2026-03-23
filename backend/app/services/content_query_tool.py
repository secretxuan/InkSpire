"""
Content Query Tool System for AI Models

This module provides a tool system that allows AI models to query
and retrieve specific content from chapters during generation.

Key features:
- Chapter content retrieval by keywords, characters, or events
- Context-aware searching for plot points
- Character activity tracking across chapters
- Temporal query support
- Relevance ranking for query results

Round 176: 模型查询工具系统
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload
import logging
import re
from collections import Counter

logger = logging.getLogger(__name__)


@dataclass
class QueryResult:
    """Result from a content query"""
    chapter_number: int
    chapter_title: Optional[str]
    relevance_score: float  # 0.0 to 1.0
    matched_content: str  # The relevant excerpt
    context: str  # Surrounding context
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Query metadata
    matched_keywords: List[str] = field(default_factory=list)
    character_mentions: List[str] = field(default_factory=list)
    temporal_markers: List[str] = field(default_factory=list)


@dataclass
class QueryContext:
    """Context for content queries"""
    novel_id: int
    current_chapter: Optional[int] = None  # Current chapter being generated
    genre: Optional[str] = None
    characters_in_scene: List[str] = field(default_factory=list)
    current_scene_type: Optional[str] = None  # "battle", "dialogue", "travel", etc.


class ContentQueryTool:
    """
    Content query tool for AI models

    Allows models to ask questions like:
    - "What happened to character X in chapter 5?"
    - "When was the artifact first mentioned?"
    - "What was the location in chapter 10?"
    - "Show me the last time character Y appeared"
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize ContentQueryTool

        Args:
            db: Database session
        """
        self.db = db

    async def query_by_keyword(
        self,
        query_context: QueryContext,
        keyword: str,
        max_results: int = 5,
        context_window: int = 200
    ) -> List[QueryResult]:
        """
        Query chapters by keyword

        Args:
            query_context: Query context
            keyword: Keyword to search for
            max_results: Maximum results to return
            context_window: Characters of context around match

        Returns:
            List of QueryResult objects
        """
        from app.models.chapter import Chapter

        # Get chapters before current chapter (for consistency)
        query = select(Chapter).where(Chapter.novel_id == query_context.novel_id)

        if query_context.current_chapter:
            query = query.where(Chapter.chapter_number < query_context.current_chapter)

        query = query.order_by(Chapter.chapter_number.desc())

        result = await self.db.execute(query)
        chapters = result.scalars().all()

        results = []

        for chapter in chapters:
            if not chapter.content:
                continue

            # Search for keyword in content
            matches = list(self._find_keyword_matches(
                chapter.content,
                keyword,
                context_window,
                chapter_number=chapter.chapter_number
            ))

            if matches:
                for match in matches:
                    # Calculate relevance score
                    relevance = self._calculate_relevance(
                        match,
                        keyword,
                        query_context
                    )

                    results.append(QueryResult(
                        chapter_number=chapter.chapter_number,
                        chapter_title=chapter.title,
                        relevance_score=relevance,
                        matched_content=match["matched_text"],
                        context=match["context"],
                        matched_keywords=match.get("keywords", []),
                        metadata={
                            "word_count": len(match["matched_text"].split()),
                            "position": match.get("position", 0)
                        }
                    ))

                    if len(results) >= max_results:
                        break

        # Sort by relevance
        results.sort(key=lambda r: r.relevance_score, reverse=True)

        return results[:max_results]

    async def query_by_character(
        self,
        query_context: QueryContext,
        character_name: str,
        action: Optional[str] = None,
        max_results: int = 5
    ) -> List[QueryResult]:
        """
        Query chapters where character appears

        Args:
            query_context: Query context
            character_name: Character name to search for
            action: Optional action filter (e.g., "fighting", "traveling")
            max_results: Maximum results

        Returns:
            List of QueryResult objects
        """
        from app.models.chapter import Chapter

        query = select(Chapter).where(Chapter.novel_id == query_context.novel_id)

        if query_context.current_chapter:
            query = query.where(Chapter.chapter_number < query_context.current_chapter)

        query = query.order_by(Chapter.chapter_number.desc())

        result = await self.db.execute(query)
        chapters = result.scalars().all()

        results = []

        for chapter in chapters:
            if not chapter.content:
                continue

            # Find character mentions
            matches = self._find_character_mentions(
                chapter.content,
                character_name,
                action=action
            )

            if matches:
                for match in matches:
                    results.append(QueryResult(
                        chapter_number=chapter.chapter_number,
                        chapter_title=chapter.title,
                        relevance_score=match.get("score", 0.7),
                        matched_content=match["excerpt"],
                        context=match.get("context", ""),
                        character_mentions=[character_name],
                        metadata=match.get("metadata", {})
                    ))

                if len(results) >= max_results:
                    break

        return results[:max_results]

    async def query_by_event(
        self,
        query_context: QueryContext,
        event_description: str,
        max_results: int = 5
    ) -> List[QueryResult]:
        """
        Query chapters by event description

        Args:
            query_context: Query context
            event_description: Event to search for
            max_results: Maximum results

        Returns:
            List of QueryResult objects
        """
        # Extract keywords from event description
        keywords = self._extract_keywords(event_description)

        from app.models.chapter import Chapter

        query = select(Chapter).where(Chapter.novel_id == query_context.novel_id)

        if query_context.current_chapter:
            query = query.where(Chapter.chapter_number < query_context.current_chapter)

        result = await self.db.execute(query)
        chapters = result.scalars().all()

        results = []

        for chapter in chapters:
            if not chapter.content:
                continue

            # Search for event-related content
            score, excerpt = self._find_event_match(
                chapter.content,
                event_description,
                keywords
            )

            if score > 0.3:  # Threshold for relevance
                results.append(QueryResult(
                    chapter_number=chapter.chapter_number,
                    chapter_title=chapter.title,
                    relevance_score=score,
                    matched_content=excerpt,
                    context=excerpt[:200],
                    metadata={"event_type": "query"}
                ))

        results.sort(key=lambda r: r.relevance_score, reverse=True)

        return results[:max_results]

    async def query_chapter_summary(
        self,
        query_context: QueryContext,
        chapter_number: int
    ) -> Optional[str]:
        """
        Get summary of a specific chapter

        Args:
            query_context: Query context
            chapter_number: Chapter number to summarize

        Returns:
            Chapter summary or None
        """
        from app.models.chapter import Chapter

        result = await self.db.execute(
            select(Chapter).where(
                and_(
                    Chapter.novel_id == query_context.novel_id,
                    Chapter.chapter_number == chapter_number
                )
            )
        )
        chapter = result.scalar_one_or_none()

        if not chapter:
            return None

        # Return stored summary if available
        if chapter.summary:
            return chapter.summary

        # Generate summary on-the-fly
        return self._generate_quick_summary(chapter.content)

    async def query_full_chapter(
        self,
        query_context: QueryContext,
        chapter_number: int,
        max_length: int = 2000
    ) -> Optional[str]:
        """
        Get full content of a chapter (truncated if needed)

        Args:
            query_context: Query context
            chapter_number: Chapter number to retrieve
            max_length: Maximum characters to return

        Returns:
            Chapter content or None
        """
        from app.models.chapter import Chapter

        result = await self.db.execute(
            select(Chapter).where(
                and_(
                    Chapter.novel_id == query_context.novel_id,
                    Chapter.chapter_number == chapter_number
                )
            )
        )
        chapter = result.scalar_one_or_none()

        if not chapter or not chapter.content:
            return None

        content = chapter.content
        if len(content) > max_length:
            content = content[:max_length] + "\n... [内容已截断]"

        return content

    async def query_character_timeline(
        self,
        query_context: QueryContext,
        character_name: str
    ) -> Dict[str, Any]:
        """
        Get character's activity timeline across chapters

        Args:
            query_context: Query context
            character_name: Character name

        Returns:
            Timeline dictionary with chapter-by-chapter activity
        """
        from app.models.chapter import Chapter

        query = select(Chapter).where(Chapter.novel_id == query_context.novel_id)

        if query_context.current_chapter:
            query = query.where(Chapter.chapter_number < query_context.current_chapter)

        query = query.order_by(Chapter.chapter_number)

        result = await self.db.execute(query)
        chapters = result.scalars().all()

        timeline = []

        for chapter in chapters:
            if not chapter.content:
                continue

            # Find character activity in this chapter
            activity = self._analyze_character_activity(
                chapter.content,
                character_name,
                chapter.chapter_number
            )

            if activity:
                timeline.append(activity)

        return {
            "character": character_name,
            "total_appearances": len(timeline),
            "timeline": timeline
        }

    async def semantic_query(
        self,
        query_context: QueryContext,
        natural_language_query: str,
        max_results: int = 5
    ) -> List[QueryResult]:
        """
        Perform semantic/natural language query

        Args:
            query_context: Query context
            natural_language_query: Natural language question
            max_results: Maximum results

        Returns:
            List of QueryResult objects
        """
        # Parse the query to determine intent
        query_type = self._classify_query(natural_language_query)

        if query_type == "character":
            # Extract character name and query
            character_name = self._extract_character_name(natural_language_query)
            if character_name:
                return await self.query_by_character(
                    query_context, character_name, max_results=max_results
                )

        elif query_type == "event":
            # Treat as event query
            return await self.query_by_event(
                query_context, natural_language_query, max_results=max_results
            )

        elif query_type == "keyword":
            # Extract main keyword
            keyword = self._extract_main_keyword(natural_language_query)
            if keyword:
                return await self.query_by_keyword(
                    query_context, keyword, max_results=max_results
                )

        # Default: keyword search with main terms
        keywords = self._extract_keywords(natural_language_query)
        if keywords:
            return await self.query_by_keyword(
                query_context, keywords[0], max_results=max_results
            )

        return []

    def _find_keyword_matches(
        self,
        content: str,
        keyword: str,
        context_window: int,
        chapter_number: int = None
    ) -> List[Dict[str, Any]]:
        """Find keyword matches with context"""
        matches = []
        content_lower = content.lower()
        keyword_lower = keyword.lower()

        start = 0
        while True:
            idx = content_lower.find(keyword_lower, start)
            if idx == -1:
                break

            # Extract context
            context_start = max(0, idx - context_window)
            context_end = min(len(content), idx + len(keyword) + context_window)

            match = {
                "position": idx,
                "matched_text": content[idx:idx + len(keyword)],
                "context": content[context_start:context_end],
                "keywords": [keyword],
                "chapter_number": chapter_number
            }

            matches.append(match)
            start = idx + len(keyword)

        return matches

    def _find_character_mentions(
        self,
        content: str,
        character_name: str,
        action: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Find character mentions with activity"""
        mentions = []

        # Split content into scenes/paragraphs
        paragraphs = content.split('\n\n')

        for i, paragraph in enumerate(paragraphs):
            if character_name in paragraph:
                # Check for action if specified
                if action and action not in paragraph:
                    continue

                # Extract excerpt
                excerpt = paragraph[:200] if len(paragraph) > 200 else paragraph

                mentions.append({
                    "excerpt": excerpt,
                    "context": paragraph[:500] if len(paragraph) > 500 else paragraph,
                    "score": 0.8 if action in paragraph else 0.7,
                    "metadata": {
                        "paragraph_index": i,
                        "has_action": action in paragraph if action else None
                    }
                })

        return mentions

    def _find_event_match(
        self,
        content: str,
        event_description: str,
        keywords: List[str]
    ) -> Tuple[float, str]:
        """Find event match and score"""
        content_lower = content.lower()
        keywords_lower = [k.lower() for k in keywords]

        # Count keyword matches
        match_count = sum(1 for kw in keywords_lower if kw in content_lower)

        if match_count == 0:
            return 0.0, ""

        # Calculate score based on keyword density
        score = min(match_count / len(keywords), 1.0)

        # Find best excerpt
        best_excerpt = ""
        best_score = 0.0

        paragraphs = content.split('\n\n')
        for para in paragraphs:
            para_score = sum(0.3 for kw in keywords_lower if kw in para.lower())
            if para_score > best_score:
                best_score = para_score
                best_excerpt = para[:200]

        return (score + best_score) / 2, best_excerpt

    def _calculate_relevance(
        self,
        match: Dict[str, Any],
        keyword: str,
        query_context: QueryContext
    ) -> float:
        """Calculate relevance score for a match"""
        score = 0.5  # Base score

        # Boost for exact match
        if keyword.lower() in match["matched_text"].lower():
            score += 0.3

        # Boost for recent chapters (closer to current)
        if query_context.current_chapter:
            chapter_diff = query_context.current_chapter - match["chapter_number"]
            if chapter_diff <= 3:
                score += 0.2

        # Boost for character relevance if character is in current scene
        if query_context.characters_in_scene:
            mentioned_chars = match.get("character_mentions", [])
            if any(c in query_context.characters_in_scene for c in mentioned_chars):
                score += 0.2

        return min(score, 1.0)

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        # Remove common stop words
        stop_words = {"的", "了", "是", "在", "和", "与", "有", "我", "他", "她", "它", "什么", "怎么"}

        words = re.findall(r'[\u4e00-\u9fa5]{2,4}', text)
        keywords = [w for w in words if w not in stop_words and len(w) >= 2]

        # Return most frequent
        counter = Counter(keywords)
        return [k for k, _ in counter.most_common(10)]

    def _classify_query(self, query: str) -> str:
        """Classify query type"""
        # Character queries
        if any(word in query for word in ["谁", "哪个角色", "人物", "主角", "配角"]):
            return "character"

        # Event queries
        if any(word in query for word in ["发生", "事件", "做了什么", "怎么了", "情节"]):
            return "event"

        # Location queries
        if any(word in query for word in ["哪里", "地点", "地方", "位置"]):
            return "keyword"

        # Time queries
        if any(word in query for word in ["什么时候", "时间", "哪一章", "第几章"]):
            return "keyword"

        # Default to keyword search
        return "keyword"

    def _extract_character_name(self, query: str) -> Optional[str]:
        """Extract character name from query"""
        # Look for common patterns
        # In production, use NER or proper Chinese word segmentation (e.g., jieba)

        # Extract Chinese characters only
        chinese_chars = re.findall(r'[\u4e00-\u9fa5]', query)
        chinese_text = ''.join(chinese_chars)

        # Filter out common non-name words
        non_names = {
            "什么", "哪个", "谁", "怎么", "为什么", "是", "在", "了", "的", "我", "他", "她",
            "做了", "进行", "出现", "发生", "完成", "开始", "结束", "通过", "由于", "因此"
        }

        # Action verbs that shouldn't be in names
        action_verbs = {"做", "了", "去", "来", "有", "是", "在", "到", "过", "着", "问", "说", "么"}

        # Try to find 2-3 character names using sliding window
        for length in [2, 3]:
            for i in range(len(chinese_text) - length + 1):
                candidate = chinese_text[i:i + length]

                if candidate in non_names:
                    continue

                # Check if candidate contains action verbs
                if any(verb in candidate for verb in action_verbs):
                    continue

                # Valid name found
                return candidate

        # Fallback: extract first 2 characters as potential name
        if len(chinese_text) >= 2:
            potential_name = chinese_text[:2]
            if potential_name not in non_names:
                return potential_name

        return None

    def _extract_main_keyword(self, query: str) -> Optional[str]:
        """Extract main keyword from query"""
        keywords = self._extract_keywords(query)
        return keywords[0] if keywords else None

    def _analyze_character_activity(
        self,
        content: str,
        character_name: str,
        chapter_number: int
    ) -> Optional[Dict[str, Any]]:
        """Analyze character activity in a chapter"""
        if character_name not in content:
            return None

        # Count mentions
        mention_count = content.count(character_name)

        # Extract activity (first mention)
        first_mention_idx = content.find(character_name)
        snippet_start = max(0, first_mention_idx - 50)
        snippet_end = min(len(content), first_mention_idx + 100)
        activity = content[snippet_start:snippet_end]

        # Detect action type
        action_type = "unknown"
        if any(word in activity for word in ["战斗", "打斗", "交手", "击"]):
            action_type = "combat"
        elif any(word in activity for word in ["对话", "说", "问", "答"]):
            action_type = "dialogue"
        elif any(word in activity for word in ["修炼", "练功", "突破"]):
            action_type = "cultivation"

        return {
            "chapter": chapter_number,
            "mention_count": mention_count,
            "first_mention": activity,
            "action_type": action_type,
            "position": first_mention_idx / len(content) if content else 0
        }

    def _generate_quick_summary(self, content: str) -> str:
        """Generate quick summary of content"""
        # Very basic summary - first and last sentences
        sentences = content.split('。')
        if len(sentences) >= 2:
            return sentences[0] + "。" + sentences[-1] + "。"
        elif sentences:
            return sentences[0] + "。"
        else:
            return content[:100] + "..."

    async def format_query_for_llm(
        self,
        query_results: List[QueryResult],
        query_type: str
    ) -> str:
        """
        Format query results for LLM consumption

        Args:
            query_results: Results from query
            query_type: Type of query performed

        Returns:
            Formatted string for LLM
        """
        if not query_results:
            return f"未找到相关内容。"

        output = [f"找到 {len(query_results)} 处相关内容：\n"]

        for i, result in enumerate(query_results[:5], 1):
            output.append(f"\n{i}. 第{result.chapter_number}章")

            if result.chapter_title:
                output.append(f"《{result.chapter_title}》")

            output.append(f"\n内容：{result.matched_content}")

            if result.context and len(result.context) > 100:
                output.append(f"\n上下文：...{result.context[-100:]}...")

            if result.relevance_score < 0.7:
                output.append(f"\n[相关度: {result.relevance_score:.1%}]")

        return "\n".join(output)

    async def suggest_query_based_on_context(
        self,
        query_context: QueryContext
    ) -> List[str]:
        """
        Suggest useful queries based on current context

        Args:
            query_context: Current generation context

        Returns:
            List of suggested query strings
        """
        suggestions = []

        # Suggest character queries if characters in scene
        if query_context.characters_in_scene:
            for char in query_context.characters_in_scene[:2]:
                suggestions.append(f"查看{char}在之前章节的活动")
                suggestions.append(f"查看{char}最后一次出现的位置")

        # Suggest timeline query if not first chapter
        if query_context.current_chapter and query_context.current_chapter > 1:
            suggestions.append(f"查看第{query_context.current_chapter - 1}章的结尾内容")
            suggestions.append(f"查看主角在第{query_context.current_chapter - 1}章的状态")

        # Suggest plot queries based on scene type
        if query_context.current_scene_type:
            if query_context.current_scene_type == "battle":
                suggestions.append("查看之前是否有相关伏笔")
            elif query_context.current_scene_type == "dialogue":
                suggestions.append("查看对话角色的关系历史")

        return suggestions
