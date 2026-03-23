"""
Excellent Writing Examples Library

This service provides a curated library of excellent writing excerpts
that serve as reference examples for AI novel generation.
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
import re
from collections import Counter

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import selectinload

from app.models.writing_example import WritingExample


@dataclass
class ExampleQuery:
    """Query parameters for searching examples"""
    genre: Optional[str] = None
    scene_type: Optional[str] = None
    techniques: Optional[List[str]] = None
    min_quality: float = 0.0
    limit: int = 10


@dataclass
class ExampleMatch:
    """Example match with relevance information"""
    example: WritingExample
    relevance_score: float
    match_reasons: List[str] = field(default_factory=list)


class WritingExampleData:
    """Writing example data (for non-database usage)"""

    def __init__(
        self,
        id: int,
        genre: str,
        scene_type: str,
        content: str,
        techniques: List[str],
        quality_score: float,
        source_novel_id: Optional[int] = None,
        source_chapter: Optional[int] = None,
        tags: Optional[List[str]] = None,
        usage_count: int = 0
    ):
        self.id = id
        self.genre = genre
        self.scene_type = scene_type
        self.content = content
        self.techniques = techniques
        self.quality_score = quality_score
        self.source_novel_id = source_novel_id
        self.source_chapter = source_chapter
        self.tags = tags or []
        self.usage_count = usage_count

    def is_valid(self) -> bool:
        """Validate example data"""
        return (
            len(self.content) >= 20 and
            self.quality_score >= 1.0 and
            self.quality_score <= 5.0 and
            len(self.techniques) > 0
        )


class ExampleLibrary:
    """
    Manages excellent writing examples library

    Features:
    - Add/remove examples
    - Query by genre, scene type, techniques
    - Find similar examples
    - Format examples for prompts
    - Track usage statistics
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_example(
        self,
        genre: str,
        scene_type: str,
        content: str,
        techniques: List[str],
        quality_score: float,
        source_novel_id: Optional[int] = None,
        source_chapter: Optional[int] = None,
        tags: Optional[List[str]] = None
    ) -> WritingExampleData:
        """
        Add a new writing example to the library

        Args:
            genre: Genre (fantasy, romance, scifi, etc.)
            scene_type: Type of scene (battle, dialogue, etc.)
            content: Example text content
            techniques: Writing techniques used
            quality_score: Quality rating (1-5)
            source_novel_id: Source novel ID
            source_chapter: Source chapter number
            tags: Optional tags for categorization

        Returns:
            Created example
        """
        # Create database record
        example = WritingExample(
            genre=genre,
            scene_type=scene_type,
            content=content,
            techniques=techniques,
            quality_score=quality_score,
            source_novel_id=source_novel_id,
            source_chapter=source_chapter,
            tags=tags or [],
            usage_count=0
        )

        self.db.add(example)
        await self.db.commit()
        await self.db.refresh(example)

        # Return as data object
        return WritingExampleData(
            id=example.id,
            genre=example.genre,
            scene_type=example.scene_type,
            content=example.content,
            techniques=example.techniques,
            quality_score=example.quality_score,
            source_novel_id=example.source_novel_id,
            source_chapter=example.source_chapter,
            tags=example.tags,
            usage_count=example.usage_count
        )

    async def query_examples(
        self,
        genre: Optional[str] = None,
        scene_type: Optional[str] = None,
        techniques: Optional[List[str]] = None,
        min_quality: float = 0.0,
        limit: int = 10
    ) -> List[WritingExampleData]:
        """
        Query examples by filters

        Args:
            genre: Filter by genre
            scene_type: Filter by scene type
            techniques: Filter by techniques
            min_quality: Minimum quality score
            limit: Max results

        Returns:
            List of matching examples
        """
        # Build query
        query = select(WritingExample)

        # Apply filters
        conditions = []

        if genre:
            conditions.append(WritingExample.genre == genre)

        if scene_type:
            conditions.append(WritingExample.scene_type == scene_type)

        if min_quality > 0:
            conditions.append(WritingExample.quality_score >= min_quality)

        if conditions:
            query = query.where(and_(*conditions))

        # Order by quality score and usage
        query = query.order_by(
            WritingExample.quality_score.desc(),
            WritingExample.usage_count.desc()
        )

        query = query.limit(limit)

        # Execute query
        result = await self.db.execute(query)
        examples = result.scalars().all()

        # Convert to data objects
        return [
            WritingExampleData(
                id=ex.id,
                genre=ex.genre,
                scene_type=ex.scene_type,
                content=ex.content,
                techniques=ex.techniques or [],
                quality_score=ex.quality_score,
                source_novel_id=ex.source_novel_id,
                source_chapter=ex.source_chapter,
                tags=ex.tags or [],
                usage_count=ex.usage_count
            )
            for ex in examples
        ]

    async def find_similar_examples(
        self,
        query_content: str,
        genre: Optional[str] = None,
        scene_type: Optional[str] = None,
        limit: int = 5
    ) -> List[ExampleMatch]:
        """
        Find examples similar to query content

        Args:
            query_content: Content to match against
            genre: Optional genre filter
            scene_type: Optional scene type filter
            limit: Max results

        Returns:
            List of matches with relevance scores
        """
        # Get candidate examples
        candidates = await self.query_examples(
            genre=genre,
            scene_type=scene_type,
            limit=limit * 3  # Get more candidates, then rank
        )

        # Calculate relevance scores
        matches = []
        for candidate in candidates:
            relevance = self._calculate_relevance(
                example=candidate,
                query_content=query_content,
                genre=genre,
                scene_type=scene_type
            )

            if relevance > 0.3:  # Minimum relevance threshold
                # Determine match reasons
                reasons = []
                if candidate.genre == genre:
                    reasons.append("Genre match")
                if candidate.scene_type == scene_type:
                    reasons.append("Scene type match")

                matches.append(ExampleMatch(
                    example=candidate,
                    relevance_score=relevance,
                    match_reasons=reasons
                ))

        # Sort by relevance
        matches.sort(key=lambda m: m.relevance_score, reverse=True)

        return matches[:limit]

    async def get_examples_for_context(
        self,
        genre: str,
        scene_type: Optional[str] = None,
        context_keywords: Optional[List[str]] = None,
        limit: int = 3
    ) -> List[ExampleMatch]:
        """
        Get relevant examples for a specific generation context

        Args:
            genre: Novel genre
            scene_type: Optional scene type
            context_keywords: Keywords from context
            limit: Max examples

        Returns:
            Relevant examples with scores
        """
        # Start with base query
        query_content = " ".join(context_keywords or [])

        # Find similar examples
        matches = await self.find_similar_examples(
            query_content=query_content,
            genre=genre,
            scene_type=scene_type,
            limit=limit
        )

        return matches

    def format_examples_for_prompt(
        self,
        examples: List[Any],
        max_examples: int = 3
    ) -> str:
        """
        Format examples for inclusion in generation prompt

        Args:
            examples: List of examples (WritingExampleData or ExampleMatch)
            max_examples: Max examples to include

        Returns:
            Formatted examples string
        """
        if not examples:
            return ""

        # Extract examples if they're wrapped in ExampleMatch
        extracted_examples = []
        for ex in examples[:max_examples]:
            if isinstance(ex, ExampleMatch):
                extracted_examples.append(ex.example)
            else:
                extracted_examples.append(ex)

        if not extracted_examples:
            return ""

        # Build formatted output
        lines = ["=== 优秀写作范例 ===\n"]

        for i, example in enumerate(extracted_examples, 1):
            lines.append(f"范例 {i}:")

            if hasattr(example, 'genre') and hasattr(example, 'scene_type'):
                lines.append(f"类型: {example.genre} - {example.scene_type}")

            if hasattr(example, 'techniques') and example.techniques:
                techniques_str = ", ".join(example.techniques)
                lines.append(f"技巧: {techniques_str}")

            if hasattr(example, 'quality_score'):
                lines.append(f"质量评分: {example.quality_score}/5.0")

            lines.append(f"内容:\n{example.content}")
            lines.append("")  # Empty line between examples

        return "\n".join(lines)

    def _calculate_relevance(
        self,
        example: Any,
        query_content: str,
        genre: Optional[str] = None,
        scene_type: Optional[str] = None
    ) -> float:
        """
        Calculate relevance score for example

        Args:
            example: Example to score
            query_content: Query content
            genre: Optional genre
            scene_type: Optional scene type

        Returns:
            Relevance score (0-1)
        """
        score = 0.0

        # Genre match (30% weight)
        if genre and example.genre == genre:
            score += 0.3

        # Scene type match (20% weight)
        if scene_type and example.scene_type == scene_type:
            score += 0.2

        # Content similarity (40% weight)
        if query_content:
            similarity = self._calculate_content_similarity(
                example.content,
                query_content
            )
            score += similarity * 0.4

        # Quality score bonus (10% weight)
        if hasattr(example, 'quality_score'):
            quality_bonus = (example.quality_score / 5.0) * 0.1
            score += quality_bonus

        return min(score, 1.0)

    def _calculate_content_similarity(self, content1: str, content2: str) -> float:
        """
        Calculate content similarity using keyword overlap

        Args:
            content1: First content
            content2: Second content

        Returns:
            Similarity score (0-1)
        """
        # Extract words (Chinese characters and English words)
        words1 = self._extract_keywords(content1)
        words2 = self._extract_keywords(content2)

        if not words1 or not words2:
            return 0.0

        # Calculate Jaccard similarity
        set1 = set(words1)
        set2 = set(words2)

        intersection = len(set1 & set2)
        union = len(set1 | set2)

        if union == 0:
            return 0.0

        return intersection / union

    def _extract_keywords(self, content: str) -> List[str]:
        """
        Extract keywords from content

        Args:
            content: Text content

        Returns:
            List of keywords
        """
        # For Chinese, extract individual characters
        # For English, extract words
        chinese_chars = re.findall(r'[\u4e00-\u9fff]', content)
        english_words = re.findall(r'\b[a-zA-Z]{3,}\b', content)

        return chinese_chars + english_words

    async def update_quality_score(
        self,
        example_id: int,
        new_score: float
    ) -> bool:
        """
        Update example quality score

        Args:
            example_id: Example ID
            new_score: New quality score (1-5)

        Returns:
            True if updated
        """
        # Find example
        result = await self.db.execute(
            select(WritingExample).where(WritingExample.id == example_id)
        )
        example = result.scalar_one_or_none()

        if not example:
            return False

        # Update score
        example.quality_score = new_score
        example.updated_at = datetime.utcnow()

        await self.db.commit()

        return True

    async def get_top_rated_examples(
        self,
        genre: Optional[str] = None,
        limit: int = 10
    ) -> List[WritingExampleData]:
        """
        Get top-rated examples

        Args:
            genre: Optional genre filter
            limit: Max results

        Returns:
            Top-rated examples
        """
        return await self.query_examples(
            genre=genre,
            min_quality=4.0,
            limit=limit
        )

    async def delete_example(self, example_id: int) -> bool:
        """
        Delete an example from the library

        Args:
            example_id: Example ID

        Returns:
            True if deleted
        """
        # Find example
        result = await self.db.execute(
            select(WritingExample).where(WritingExample.id == example_id)
        )
        example = result.scalar_one_or_none()

        if not example:
            return False

        # Delete
        await self.db.delete(example)
        await self.db.commit()

        return True

    async def increment_usage_count(self, example_id: int) -> bool:
        """
        Increment usage count for an example

        Args:
            example_id: Example ID

        Returns:
            True if updated
        """
        # Find example
        result = await self.db.execute(
            select(WritingExample).where(WritingExample.id == example_id)
        )
        example = result.scalar_one_or_none()

        if not example:
            return False

        # Increment count
        example.usage_count += 1
        await self.db.commit()

        return True
