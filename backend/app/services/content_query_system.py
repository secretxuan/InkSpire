"""
Intelligent Content Retrieval and Query Tool System

This module provides tools for AI models to query and retrieve specific content
from previous chapters during novel generation, ensuring consistency and cohesion.

Key features:
- Chapter content semantic indexing
- Character appearance tracking
- Scene description retrieval
- Foreshadowing/payoff tracking
- World-building setting queries
- Timeline event queries
- Semantic similarity search
- Dynamic context building for generation

Round 192: 智能内容检索与查询工具系统
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, Counter

logger = logging.getLogger(__name__)


class QueryType(str, Enum):
    """Types of queries"""
    CHARACTER = "character"  # Query by character name
    LOCATION = "location"  # Query by location
    ITEM = "item"  # Query by item/object
    EVENT = "event"  # Query by event
    TIME = "time"  # Query by timeline
    SEMANTIC = "semantic"  # Semantic search
    FORESHADOWING = "foreshadowing"  # Query foreshadowing/payoff


@dataclass
class ContentIndex:
    """Index of chapter content"""
    chapter_number: int
    content: str

    # Extracted elements
    characters: Set[str] = field(default_factory=set)
    locations: Set[str] = field(default_factory=set)
    items: Set[str] = field(default_factory=set)
    events: List[str] = field(default_factory=list)

    # Semantic keywords
    keywords: List[str] = field(default_factory=list)

    # Metadata
    word_count: int = 0
    indexed_at: datetime = field(default_factory=datetime.now)


@dataclass
class QueryResult:
    """Result of a content query"""
    query_type: QueryType
    query_term: str

    # Matching chapters
    matching_chapters: List[int] = field(default_factory=list)

    # Relevant content snippets
    snippets: List[str] = field(default_factory=list)

    # Context
    full_context: str = ""

    # Relevance score
    relevance_score: float = 0.0

    # Metadata
    result_count: int = 0
    queried_at: datetime = field(default_factory=datetime.now)


@dataclass
class CharacterRecord:
    """Record of character appearances"""
    character_name: str
    character_id: str

    # Appearances
    appearances: Dict[int, List[str]] = field(default_factory=dict)  # chapter -> content snippets

    # Tracking
    first_appearance: int = 0
    last_appearance: int = 0
    total_appearances: int = 0

    # Character traits mentioned
    traits: List[str] = field(default_factory=list)

    # Relationships
    relationships: Set[str] = field(default_factory=set)


@dataclass
class ForeshadowingRecord:
    """Record of foreshadowing elements"""
    element_id: str
    description: str
    planted_chapter: int
    planting_content: str

    # Payoff tracking
    paid_off: bool = False
    payoff_chapter: Optional[int] = None
    payoff_content: str = ""

    # Keywords for matching
    keywords: List[str] = field(default_factory=list)


class ChapterContentIndexer:
    """
    Index chapter content for efficient querying

    Creates semantic indexes of chapters to enable fast,
    accurate content retrieval during generation.
    """

    def __init__(self):
        """Initialize ChapterContentIndexer"""
        self.chapter_indexes: Dict[int, ContentIndex] = {}
        self.character_records: Dict[str, CharacterRecord] = {}
        self.foreshadowing_records: List[ForeshadowingRecord] = []

        # Patterns for extraction
        self.character_pattern = r'([\u4e00-\u9fa5]{2,4})'  # Chinese names
        self.location_pattern = r'([\u4e00-\u9fa5]{2,4})(山|河|城|国|森林|平原|宫殿)'

    def index_chapter(
        self,
        chapter_number: int,
        content: str
    ) -> ContentIndex:
        """
        Create index for a chapter

        Args:
            chapter_number: Chapter number
            content: Chapter content

        Returns:
            ContentIndex
        """
        index = ContentIndex(
            chapter_number=chapter_number,
            content=content,
            word_count=len(content)
        )

        # Extract characters
        index.characters = self._extract_characters(content)

        # Extract locations
        index.locations = self._extract_locations(content)

        # Extract events (simplified)
        index.events = self._extract_events(content)

        # Extract keywords
        index.keywords = self._extract_keywords(content)

        # Store index
        self.chapter_indexes[chapter_number] = index

        # Update character records
        self._update_character_records(chapter_number, content, index.characters)

        logger.info(f"Indexed chapter {chapter_number}: {len(index.characters)} characters, {len(index.locations)} locations")

        return index

    def _extract_characters(self, content: str) -> Set[str]:
        """Extract character names from content"""
        # Simplified: extract common Chinese name patterns
        potential_names = set(re.findall(self.character_pattern, content))

        # Filter out common non-name words
        common_words = {"这个", "那个", "什么", "怎么", "为什么", "因为", "所以",
                       "但是", "如果", "虽然", "然后", "接着", "于是"}

        return potential_names - common_words

    def _extract_locations(self, content: str) -> Set[str]:
        """Extract location names from content"""
        matches = re.findall(self.location_pattern, content)
        return {f"{name}{type_}" for name, type_ in matches}

    def _extract_events(self, content: str) -> List[str]:
        """Extract significant events from content"""
        events = []

        # Look for action/sentence patterns that suggest events
        event_indicators = ["突然", "忽然", "意外", "终于", "决定", "发现"]

        sentences = re.split(r'[。！？.!?]', content)
        for sentence in sentences:
            if any(indicator in sentence for indicator in event_indicators):
                if len(sentence.strip()) > 5:  # Not too short
                    events.append(sentence.strip())

        return events[:5]  # Limit to top 5 events

    def _extract_keywords(self, content: str) -> List[str]:
        """Extract important keywords from content"""
        # Simple keyword extraction: frequent meaningful words
        words = re.findall(r'([\u4e00-\u9fa5]{2,4})', content)
        word_freq = Counter(words)

        # Filter out common stopwords and get top keywords
        stopwords = {"一个", "这个", "那个", "什么", "怎么", "可以", "已经"}

        keywords = [
            word for word, count in word_freq.most_common(20)
            if word not in stopwords and count > 1
        ]

        return keywords

    def _update_character_records(
        self,
        chapter_number: int,
        content: str,
        characters: Set[str]
    ):
        """Update character appearance records"""
        for character_name in characters:
            if character_name not in self.character_records:
                record = CharacterRecord(
                    character_name=character_name,
                    character_id=f"char_{character_name}",
                    first_appearance=chapter_number
                )
                self.character_records[character_name] = record

            record = self.character_records[character_name]
            record.last_appearance = chapter_number
            record.total_appearances += 1

            # Store content snippets where character appears
            if chapter_number not in record.appearances:
                record.appearances[chapter_number] = []

            # Extract sentences containing this character
            sentences = re.split(r'[。！？.!?]', content)
            for sentence in sentences:
                if character_name in sentence:
                    record.appearances[chapter_number].append(sentence.strip())


class NovelQueryTool:
    """
    Query tool for novel content

    Enables AI models to query specific content from previous chapters
    during generation to ensure consistency and cohesion.
    """

    def __init__(self, indexer: ChapterContentIndexer):
        """Initialize NovelQueryTool"""
        self.indexer = indexer

    def query_character(
        self,
        character_name: str,
        max_results: int = 5
    ) -> QueryResult:
        """
        Query all appearances of a character

        Args:
            character_name: Character name to search for
            max_results: Maximum number of results

        Returns:
            QueryResult with character appearances
        """
        if character_name not in self.indexer.character_records:
            return QueryResult(
                query_type=QueryType.CHARACTER,
                query_term=character_name,
                relevance_score=0.0,
                result_count=0
            )

        record = self.indexer.character_records[character_name]

        # Collect snippets from appearances
        all_snippets = []
        matching_chapters = []

        for chapter_num in sorted(record.appearances.keys()):
            snippets = record.appearances[chapter_num]
            all_snippets.extend(snippets[:3])  # Top 3 snippets per chapter
            matching_chapters.append(chapter_num)

        # Build full context
        full_context = "\n".join(all_snippets[:max_results])

        return QueryResult(
            query_type=QueryType.CHARACTER,
            query_term=character_name,
            matching_chapters=matching_chapters,
            snippets=all_snippets[:max_results],
            full_context=full_context,
            relevance_score=1.0,  # Exact match
            result_count=len(all_snippets)
        )

    def query_location(
        self,
        location_name: str,
        max_results: int = 5
    ) -> QueryResult:
        """
        Query content related to a location

        Args:
            location_name: Location name to search for
            max_results: Maximum number of results

        Returns:
            QueryResult with location references
        """
        matching_chapters = []
        all_snippets = []

        for chapter_num, index in self.indexer.chapter_indexes.items():
            if location_name in index.locations or location_name in index.content:
                matching_chapters.append(chapter_num)

                # Extract relevant sentences
                sentences = re.split(r'[。！？.!?]', index.content)
                for sentence in sentences:
                    if location_name in sentence:
                        all_snippets.append(sentence.strip())

        full_context = "\n".join(all_snippets[:max_results])

        return QueryResult(
            query_type=QueryType.LOCATION,
            query_term=location_name,
            matching_chapters=matching_chapters,
            snippets=all_snippets[:max_results],
            full_context=full_context,
            relevance_score=0.8 if matching_chapters else 0.0,
            result_count=len(all_snippets)
        )

    def query_semantic(
        self,
        query_text: str,
        max_results: int = 5
    ) -> QueryResult:
        """
        Semantic search for content similar to query

        Args:
            query_text: Query text
            max_results: Maximum number of results

        Returns:
            QueryResult with semantically similar content
        """
        # Extract keywords from query
        query_keywords = set(re.findall(r'([\u4e00-\u9fa5]{2,4})', query_text))

        # Find matching chapters based on keyword overlap
        chapter_scores = {}
        all_snippets = []

        for chapter_num, index in self.indexer.chapter_indexes.items():
            index_keywords = set(index.keywords)
            overlap = query_keywords & index_keywords

            if overlap:
                score = len(overlap) / len(query_keywords)
                chapter_scores[chapter_num] = score

                # Extract relevant snippets
                sentences = re.split(r'[。！？.!?]', index.content)
                for sentence in sentences:
                    if any(keyword in sentence for keyword in overlap):
                        all_snippets.append((chapter_num, sentence.strip(), score))

        # Sort by relevance
        all_snippets.sort(key=lambda x: x[2], reverse=True)

        matching_chapters = sorted(chapter_scores.keys(), key=lambda x: chapter_scores[x], reverse=True)
        top_snippets = [snippet for _, snippet, _ in all_snippets[:max_results]]

        full_context = "\n".join(top_snippets)

        return QueryResult(
            query_type=QueryType.SEMANTIC,
            query_term=query_text,
            matching_chapters=matching_chapters[:max_results],
            snippets=top_snippets,
            full_context=full_context,
            relevance_score=chapter_scores.get(matching_chapters[0], 0.0) if matching_chapters else 0.0,
            result_count=len(top_snippets)
        )

    def query_foreshadowing(
        self,
        keyword: str,
        max_results: int = 5
    ) -> QueryResult:
        """
        Query foreshadowing elements by keyword

        Args:
            keyword: Keyword to search for
            max_results: Maximum number of results

        Returns:
            QueryResult with foreshadowing references
        """
        matching_records = []

        for record in self.indexer.foreshadowing_records:
            if keyword in record.keywords or keyword in record.description:
                matching_records.append(record)

        snippets = [
            f"第{record.planted_chapter}章: {record.planting_content}"
            for record in matching_records[:max_results]
        ]

        full_context = "\n".join(snippets)

        return QueryResult(
            query_type=QueryType.FORESHADOWING,
            query_term=keyword,
            matching_chapters=[record.planted_chapter for record in matching_records],
            snippets=snippets,
            full_context=full_context,
            relevance_score=0.9 if matching_records else 0.0,
            result_count=len(matching_records)
        )


class ContextBuilder:
    """
    Dynamic context builder for generation

    Builds appropriate context for chapter generation by
    querying relevant content from previous chapters.
    """

    def __init__(self, indexer: ChapterContentIndexer, query_tool: NovelQueryTool):
        """Initialize ContextBuilder"""
        self.indexer = indexer
        self.query_tool = query_tool

    def build_context_for_chapter(
        self,
        chapter_number: int,
        main_characters: List[str],
        query_requirements: Dict[str, Any] = None
    ) -> str:
        """
        Build context for generating a chapter

        Args:
            chapter_number: Chapter being generated
            main_characters: Main characters in this chapter
            query_requirements: Specific query requirements

        Returns:
            Context string for generation
        """
        context_parts = []

        # Add character context
        if main_characters:
            context_parts.append("# Character Context:\n")
            for character_name in main_characters:
                result = self.query_tool.query_character(character_name)
                if result.result_count > 0:
                    context_parts.append(f"## {character_name}:\n")
                    context_parts.append(result.full_context[:500])  # Limit length
                    context_parts.append("\n")

        # Add custom query requirements
        if query_requirements:
            context_parts.append("# Relevant Context:\n")

            if "locations" in query_requirements:
                for location in query_requirements["locations"]:
                    result = self.query_tool.query_location(location)
                    if result.result_count > 0:
                        context_parts.append(f"## Location: {location}\n")
                        context_parts.append(result.full_context[:300])
                        context_parts.append("\n")

            if "semantic_query" in query_requirements:
                result = self.query_tool.query_semantic(query_requirements["semantic_query"])
                if result.result_count > 0:
                    context_parts.append(f"## Related Content:\n")
                    context_parts.append(result.full_context[:300])
                    context_parts.append("\n")

        return "\n".join(context_parts)
