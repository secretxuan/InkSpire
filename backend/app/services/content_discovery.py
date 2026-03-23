"""
Intelligent Content Discovery and Market Intelligence System

This system provides content discovery, market analysis, and recommendations
to help authors understand trends and make informed decisions.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
import math
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class ContentType(str, Enum):
    """Types of content for discovery"""
    NOVEL = "novel"  # Full novels
    SHORT_STORY = "short_story"  # Short stories
    SERIAL = "serial"  # Serialized fiction
    FANFICTION = "fanfiction"  # Fan fiction
    WEBNOVEL = "webnovel"  # Web novels


class TrendType(str, Enum):
    """Types of trends"""
    RISING = "rising"  # Gaining popularity
    STABLE = "stable"  # Consistent performance
    DECLINING = "declining"  # Losing popularity
    NICHE = "niche"  # Small but dedicated audience
    EMERGING = "emerging"  # New trend


class RecommendationReason(str, Enum):
    """Reasons for recommendations"""
    SIMILAR_GENRE = "similar_genre"  # Same genre
    SIMILAR_THEME = "similar_theme"  # Same themes
    SIMILAR_STYLE = "similar_style"  # Similar writing style
    MARKET_SUCCESS = "market_success"  # Successful in market
    AUTHOR_INFLUENCE = "author_influence"  # Influential author
    READER_MATCH = "reader_match"  # Matches reader preferences
    CROSS_GENRE = "cross_genre"  # Cross-genre appeal


@dataclass
class MarketTrend:
    """Market trend data"""
    trend_id: str
    genre: str
    trend_type: TrendType

    # Metrics
    popularity_score: float = 0.0  # 0-100
    growth_rate: float = 0.0  # Percentage change
    market_share: float = 0.0  # Percentage of total market

    # Details
    key_themes: List[str] = field(default_factory=list)
    popular_tropes: List[str] = field(default_factory=list)
    target_demographics: List[str] = field(default_factory=list)

    # Metadata
    period_start: date = field(default_factory=date.today)
    period_end: date = field(default_factory=date.today)
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ContentRecommendation:
    """Recommended content for author"""
    recommendation_id: str
    content_id: str
    content_type: ContentType
    title: str
    author: str

    # Relevance
    relevance_score: float = 0.0  # 0-1
    reasons: List[RecommendationReason] = field(default_factory=list)

    # Content info
    genre: str = ""
    themes: List[str] = field(default_factory=list)
    summary: str = ""

    # Performance
    rating: float = 0.0  # 0-5
    popularity: int = 0  # View/read count

    # Metadata
    recommended_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SimilarWork:
    """Similar work analysis"""
    work_id: str
    title: str
    author: str

    # Similarity
    similarity_score: float = 0.0  # 0-1
    similarity_aspects: Dict[str, float] = field(default_factory=dict)
    # aspect -> score

    # Details
    shared_genres: List[str] = field(default_factory=list)
    shared_themes: List[str] = field(default_factory=list)
    shared_tropes: List[str] = field(default_factory=list)

    # Differences
    unique_aspects: List[str] = field(default_factory=list)


@dataclass
class MarketInsight:
    """Market insight for author"""
    insight_id: str
    genre: str

    # Market position
    market_size: int = 0  # Total readers
    competition_level: str = ""  # "low", "medium", "high"

    # Opportunities
    underserved_areas: List[str] = field(default_factory=list)
    trending_topics: List[str] = field(default_factory=list)
    saturated_areas: List[str] = field(default_factory=list)

    # Recommendations
    suggested_positioning: str = ""
    target_audience: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CompetitorAnalysis:
    """Analysis of competing works"""
    analysis_id: str
    content_id: str
    genre: str

    # Competitors
    top_competitors: List[str] = field(default_factory=list)  # Content IDs

    # Comparison
    competitive_advantages: List[str] = field(default_factory=list)
    disadvantages: List[str] = field(default_factory=list)

    # Market positioning
    positioning_score: float = 0.0  # 0-1
    unique_value_proposition: str = ""

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


class TrendAnalyzer:
    """
    Analyze market trends

    Features:
    - Trend detection
    - Growth analysis
    - Market share calculation
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_trend(
        self,
        genre: str,
        historical_data: List[Dict[str, Any]],
        period_days: int = 30
    ) -> MarketTrend:
        """Analyze trend for genre"""
        trend = MarketTrend(
            trend_id=f"trend_{genre}_{random.randint(1000, 9999)}",
            genre=genre,
            trend_type=TrendType.STABLE
        )

        if not historical_data:
            return trend

        # Calculate growth rate
        if len(historical_data) >= 2:
            recent = historical_data[-1].get('popularity', 0)
            previous = historical_data[0].get('popularity', 0)

            if previous > 0:
                trend.growth_rate = ((recent - previous) / previous) * 100

                # Determine trend type
                if trend.growth_rate > 20:
                    trend.trend_type = TrendType.RISING
                elif trend.growth_rate < -10:
                    trend.trend_type = TrendType.DECLINING
                elif recent < 1000:
                    trend.trend_type = TrendType.NICHE

        # Calculate popularity score
        recent_data = historical_data[-7:] if len(historical_data) >= 7 else historical_data
        if recent_data:
            avg_popularity = sum(d.get('popularity', 0) for d in recent_data) / len(recent_data)
            trend.popularity_score = min(100, avg_popularity / 100)

        # Extract key themes from data
        all_themes = []
        for data in historical_data:
            all_themes.extend(data.get('themes', []))

        theme_counts = Counter(all_themes)
        trend.key_themes = [theme for theme, _ in theme_counts.most_common(5)]

        return trend

    async def calculate_market_share(
        self,
        genre_popularity: int,
        total_market: int
    ) -> float:
        """Calculate market share percentage"""
        if total_market == 0:
            return 0.0

        return (genre_popularity / total_market) * 100


class ContentRecommender:
    """
    Recommend content based on various factors

    Features:
    - Similarity-based recommendations
    - Collaborative filtering
    - Content-based filtering
    - Hybrid approaches
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def recommend_content(
        self,
        author_genres: List[str],
        author_themes: List[str],
        author_preferences: Dict[str, Any],
        available_content: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[ContentRecommendation]:
        """Recommend content for author"""
        recommendations = []

        for content in available_content:
            # Calculate relevance score
            relevance = await self._calculate_relevance(
                author_genres=author_genres,
                author_themes=author_themes,
                author_preferences=author_preferences,
                content=content
            )

            if relevance > 0.3:  # Minimum threshold
                reasons = await self._determine_reasons(
                    author_genres=author_genres,
                    author_themes=author_themes,
                    content=content
                )

                rec = ContentRecommendation(
                    recommendation_id=f"rec_{random.randint(1000, 9999)}",
                    content_id=str(content.get('id', '')),
                    content_type=ContentType.NOVEL,
                    title=content.get('title', ''),
                    author=content.get('author', ''),
                    relevance_score=relevance,
                    reasons=reasons,
                    genre=content.get('genre', ''),
                    themes=content.get('themes', []),
                    summary=content.get('summary', ''),
                    rating=content.get('rating', 0.0),
                    popularity=content.get('popularity', 0)
                )

                recommendations.append(rec)

        # Sort by relevance and return top
        recommendations.sort(key=lambda r: r.relevance_score, reverse=True)
        return recommendations[:limit]

    async def _calculate_relevance(
        self,
        author_genres: List[str],
        author_themes: List[str],
        author_preferences: Dict[str, Any],
        content: Dict[str, Any]
    ) -> float:
        """Calculate content relevance score (0-1)"""
        score = 0.0

        # Genre match (40% weight)
        content_genre = content.get('genre', '')
        if content_genre in author_genres:
            score += 0.4

        # Theme match (30% weight)
        content_themes = content.get('themes', [])
        theme_overlap = set(author_themes) & set(content_themes)
        if author_themes:
            theme_score = len(theme_overlap) / len(author_themes)
            score += theme_score * 0.3

        # Rating bonus (15% weight)
        rating = content.get('rating', 0.0)
        if rating > 0:
            score += (rating / 5.0) * 0.15

        # Popularity bonus (15% weight)
        popularity = content.get('popularity', 0)
        if popularity > 10000:
            score += 0.15
        elif popularity > 5000:
            success_score = popularity / 10000 * 0.15
            score += success_score

        return min(1.0, score)

    async def _determine_reasons(
        self,
        author_genres: List[str],
        author_themes: List[str],
        content: Dict[str, Any]
    ) -> List[RecommendationReason]:
        """Determine reasons for recommendation"""
        reasons = []

        # Check genre
        if content.get('genre') in author_genres:
            reasons.append(RecommendationReason.SIMILAR_GENRE)

        # Check themes
        content_themes = content.get('themes', [])
        if set(author_themes) & set(content_themes):
            reasons.append(RecommendationReason.SIMILAR_THEME)

        # Check market success
        if content.get('popularity', 0) > 10000:
            reasons.append(RecommendationReason.MARKET_SUCCESS)

        # Check rating
        if content.get('rating', 0.0) >= 4.5:
            reasons.append(RecommendationReason.MARKET_SUCCESS)

        return reasons


class SimilarityAnalyzer:
    """
    Analyze content similarity

    Features:
    - Genre similarity
    - Theme similarity
    - Style similarity
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_similar_works(
        self,
        target_work: Dict[str, Any],
        candidate_works: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[SimilarWork]:
        """Find works similar to target"""
        similar_works = []

        for candidate in candidate_works:
            if candidate.get('id') == target_work.get('id'):
                continue  # Skip self

            similarity = await self._calculate_similarity(target_work, candidate)

            if similarity > 0.3:  # Minimum threshold
                aspects = await self._analyze_similarity_aspects(target_work, candidate)

                work = SimilarWork(
                    work_id=str(candidate.get('id', '')),
                    title=candidate.get('title', ''),
                    author=candidate.get('author', ''),
                    similarity_score=similarity,
                    similarity_aspects=aspects,
                    shared_genres=await self._get_shared_genres(target_work, candidate),
                    shared_themes=await self._get_shared_themes(target_work, candidate),
                    shared_tropes=await self._get_shared_tropes(target_work, candidate),
                    unique_aspects=await self._get_unique_aspects(target_work, candidate)
                )

                similar_works.append(work)

        # Sort by similarity
        similar_works.sort(key=lambda w: w.similarity_score, reverse=True)
        return similar_works[:limit]

    async def _calculate_similarity(
        self,
        work_a: Dict[str, Any],
        work_b: Dict[str, Any]
    ) -> float:
        """Calculate overall similarity score (0-1)"""
        similarity = 0.0

        # Genre match (30%)
        if work_a.get('genre') == work_b.get('genre'):
            similarity += 0.3

        # Theme overlap (40%)
        themes_a = set(work_a.get('themes', []))
        themes_b = set(work_b.get('themes', []))

        if themes_a or themes_b:
            theme_overlap = len(themes_a & themes_b) / len(themes_a | themes_b)
            similarity += theme_overlap * 0.4

        # Style similarity (30% - simplified)
        # In production, would use more sophisticated NLP
        style_match = 0.0
        if work_a.get('narrative_style') == work_b.get('narrative_style'):
            style_match = 0.3
        elif work_a.get('pacing') == work_b.get('pacing'):
            style_match = 0.15

        similarity += style_match

        return min(1.0, similarity)

    async def _analyze_similarity_aspects(
        self,
        work_a: Dict[str, Any],
        work_b: Dict[str, Any]
    ) -> Dict[str, float]:
        """Analyze similarity by aspect"""
        aspects = {}

        # Genre
        if work_a.get('genre') == work_b.get('genre'):
            aspects['genre'] = 1.0
        else:
            aspects['genre'] = 0.0

        # Themes
        themes_a = set(work_a.get('themes', []))
        themes_b = set(work_b.get('themes', []))

        if themes_a or themes_b:
            aspects['themes'] = len(themes_a & themes_b) / len(themes_a | themes_b)
        else:
            aspects['themes'] = 0.0

        # Pacing
        if work_a.get('pacing') == work_b.get('pacing'):
            aspects['pacing'] = 1.0
        else:
            aspects['pacing'] = 0.0

        return aspects

    async def _get_shared_genres(
        self,
        work_a: Dict[str, Any],
        work_b: Dict[str, Any]
    ) -> List[str]:
        """Get shared genres"""
        genre_a = work_a.get('genre', '')
        genre_b = work_b.get('genre', '')

        return [genre_a] if genre_a == genre_b else []

    async def _get_shared_themes(
        self,
        work_a: Dict[str, Any],
        work_b: Dict[str, Any]
    ) -> List[str]:
        """Get shared themes"""
        themes_a = set(work_a.get('themes', []))
        themes_b = set(work_b.get('themes', []))

        return list(themes_a & themes_b)

    async def _get_shared_tropes(
        self,
        work_a: Dict[str, Any],
        work_b: Dict[str, Any]
    ) -> List[str]:
        """Get shared tropes"""
        tropes_a = set(work_a.get('tropes', []))
        tropes_b = set(work_b.get('tropes', []))

        return list(tropes_a & tropes_b)

    async def _get_unique_aspects(
        self,
        work_a: Dict[str, Any],
        work_b: Dict[str, Any]
    ) -> List[str]:
        """Get aspects unique to work_a"""
        unique = []

        themes_a = set(work_a.get('themes', []))
        themes_b = set(work_b.get('themes', []))

        unique_themes = themes_a - themes_b
        if unique_themes:
            unique.extend([f"Theme: {theme}" for theme in unique_themes])

        tropes_a = set(work_a.get('tropes', []))
        tropes_b = set(work_b.get('tropes', []))

        unique_tropes = tropes_a - tropes_b
        if unique_tropes:
            unique.extend([f"Trope: {trope}" for trope in unique_tropes])

        return unique


class MarketInsightGenerator:
    """
    Generate market insights

    Features:
    - Market sizing
    - Competition analysis
    - Opportunity identification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_insights(
        self,
        genre: str,
        market_data: List[Dict[str, Any]],
        competitor_data: List[Dict[str, Any]]
    ) -> MarketInsight:
        """Generate market insights"""
        insight = MarketInsight(
            insight_id=f"insight_{genre}_{random.randint(1000, 9999)}",
            genre=genre
        )

        # Calculate market size
        insight.market_size = sum(d.get('readers', 0) for d in market_data)

        # Determine competition level
        competitor_count = len(competitor_data)
        if competitor_count < 50:
            insight.competition_level = "low"
        elif competitor_count < 200:
            insight.competition_level = "medium"
        else:
            insight.competition_level = "high"

        # Find underserved areas (themes with low competition)
        theme_counts = Counter()
        for comp in competitor_data:
            for theme in comp.get('themes', []):
                theme_counts[theme] += 1

        # Themes with few competitors are underserved
        underserved = [theme for theme, count in theme_counts.items() if count < 10]
        insight.underserved_areas = underserved[:5]

        # Find trending topics (frequent themes in recent successful works)
        successful_works = [w for w in competitor_data if w.get('rating', 0) >= 4.0]
        trending_themes = Counter()
        for work in successful_works:
            for theme in work.get('themes', []):
                trending_themes[theme] += 1

        insight.trending_topics = [theme for theme, _ in trending_themes.most_common(5)]

        # Find saturated areas (themes with many competitors)
        saturated = [theme for theme, count in theme_counts.most_common(5) if count >= 50]
        insight.saturated_areas = saturated

        # Generate positioning recommendation
        if underserved:
            insight.suggested_positioning = f"Focus on underserved themes: {', '.join(underserved[:3])}"
        elif trending_themes:
            insight.suggested_positioning = f"Leverage trending themes: {', '.join(insight.trending_topics[:3])}"

        # Target audience based on genre
        genre_audiences = {
            "fantasy": "Young adults interested in magic and worldbuilding",
            "romance": "Adults seeking emotional connections",
            "sci-fi": "Tech enthusiasts and future thinkers",
            "mystery": "Puzzle solvers and detective story fans",
            "horror": "Thrill seekers and supernatural enthusiasts"
        }

        insight.target_audience = genre_audiences.get(genre.lower(), "General fiction readers")

        return insight


class CompetitorAnalyzer:
    """
    Analyze competitive landscape

    Features:
    - Competitor identification
    - Strength/weakness analysis
    - Positioning assessment
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_competitors(
        self,
        content_id: str,
        content_data: Dict[str, Any],
        competitor_data: List[Dict[str, Any]]
    ) -> CompetitorAnalysis:
        """Analyze competitive position"""
        analysis = CompetitorAnalysis(
            analysis_id=f"comp_analysis_{content_id}",
            content_id=content_id,
            genre=content_data.get('genre', '')
        )

        # Identify top competitors (highest rated/most popular)
        competitors = sorted(
            competitor_data,
            key=lambda c: (c.get('rating', 0) * c.get('popularity', 1)),
            reverse=True
        )

        analysis.top_competitors = [str(c.get('id', '')) for c in competitors[:10]]

        # Analyze competitive advantages
        advantages = []
        disadvantages = []

        # Check if content has unique themes
        content_themes = set(content_data.get('themes', []))
        all_competitor_themes = set()
        for comp in competitor_data:
            all_competitor_themes.update(comp.get('themes', []))

        unique_themes = content_themes - all_competitor_themes
        if unique_themes:
            advantages.append(f"Unique themes: {', '.join(unique_themes)}")

        # Check rating compared to competitors
        avg_competitor_rating = sum(c.get('rating', 0) for c in competitor_data) / max(1, len(competitor_data))
        content_rating = content_data.get('rating', 0)

        if content_rating > avg_competitor_rating:
            advantages.append(f"Above-average rating ({content_rating:.1f} vs {avg_competitor_rating:.1f})")
        else:
            disadvantages.append(f"Below-average rating ({content_rating:.1f} vs {avg_competitor_rating:.1f})")

        # Check popularity
        content_popularity = content_data.get('popularity', 0)
        avg_popularity = sum(c.get('popularity', 0) for c in competitor_data) / max(1, len(competitor_data))

        if content_popularity > avg_popularity:
            advantages.append("High popularity")
        else:
            disadvantages.append("Below-average popularity")

        analysis.competitive_advantages = advantages
        analysis.disadvantages = disadvantages

        # Calculate positioning score
        positioning_score = 0.5  # Base score

        if advantages:
            positioning_score += len(advantages) * 0.1
        if disadvantages:
            positioning_score -= len(disadvantages) * 0.1

        analysis.positioning_score = max(0.0, min(1.0, positioning_score))

        # Generate unique value proposition
        if unique_themes:
            analysis.unique_value_proposition = f"Offers unique perspective on {', '.join(list(unique_themes)[:2])}"
        elif content_rating > avg_competitor_rating:
            analysis.unique_value_proposition = f"High-quality content with {content_rating:.1f} star rating"
        else:
            analysis.unique_value_proposition = f"Competitive {content_data.get('genre', '')} content"

        return analysis


class ContentDiscoverySystem:
    """
    Main content discovery and market intelligence system

    Features:
    - Trend analysis
    - Content recommendations
    - Similarity analysis
    - Market insights
    - Competitor analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.trend_analyzer = TrendAnalyzer(db)
        self.recommender = ContentRecommender(db)
        self.similarity_analyzer = SimilarityAnalyzer(db)
        self.insight_generator = MarketInsightGenerator(db)
        self.competitor_analyzer = CompetitorAnalyzer(db)

    async def analyze_genre_trends(
        self,
        genre: str,
        historical_data: List[Dict[str, Any]],
        period_days: int = 30
    ) -> MarketTrend:
        """Analyze trends for genre"""
        return await self.trend_analyzer.analyze_trend(
            genre=genre,
            historical_data=historical_data,
            period_days=period_days
        )

    async def recommend_content(
        self,
        author_genres: List[str],
        author_themes: List[str],
        author_preferences: Dict[str, Any],
        available_content: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[ContentRecommendation]:
        """Get content recommendations"""
        return await self.recommender.recommend_content(
            author_genres=author_genres,
            author_themes=author_themes,
            author_preferences=author_preferences,
            available_content=available_content,
            limit=limit
        )

    async def find_similar_works(
        self,
        target_work: Dict[str, Any],
        candidate_works: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[SimilarWork]:
        """Find works similar to target"""
        return await self.similarity_analyzer.find_similar_works(
            target_work=target_work,
            candidate_works=candidate_works,
            limit=limit
        )

    async def generate_market_insights(
        self,
        genre: str,
        market_data: List[Dict[str, Any]],
        competitor_data: List[Dict[str, Any]]
    ) -> MarketInsight:
        """Generate market insights"""
        return await self.insight_generator.generate_insights(
            genre=genre,
            market_data=market_data,
            competitor_data=competitor_data
        )

    async def analyze_competitors(
        self,
        content_id: str,
        content_data: Dict[str, Any],
        competitor_data: List[Dict[str, Any]]
    ) -> CompetitorAnalysis:
        """Analyze competitive position"""
        return await self.competitor_analyzer.analyze_competitors(
            content_id=content_id,
            content_data=content_data,
            competitor_data=competitor_data
        )
