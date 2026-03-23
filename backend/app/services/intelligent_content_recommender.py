"""
Intelligent Content Recommendation System

This module provides personalized novel recommendations based on
reader preferences, behavior, and content features.

Key features:
- Reader profile construction from reading history
- Novel feature extraction (genre, style, quality)
- Content-based similarity calculation
- Collaborative filtering
- Hybrid recommendation strategy
- Cold start handling
- Recommendation explanation

Round 206: 智能内容推荐系统
"""

from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from collections import defaultdict, Counter
from statistics import mean, stdev
import logging
import math

logger = logging.getLogger(__name__)


@dataclass
class ReaderProfile:
    """Reader preference profile"""
    reader_id: str

    # Genre preferences
    preferred_genres: List[Tuple[str, float]] = field(default_factory=list)  # (genre, weight)

    # Tag preferences
    preferred_tags: List[Tuple[str, float]] = field(default_factory=list)  # (tag, weight)

    # Reading behavior
    avg_rating_given: float = 0.0
    completion_rate: float = 0.0
    total_read: int = 0
    total_completed: int = 0

    # Reading characteristics
    reading_characteristics: Dict[str, float] = field(default_factory=dict)  # preference -> score

    # Taste diversity
    taste_diversity: float = 0.0  # 0-1, higher = more diverse

    # Activity level
    activity_level: str = "low"  # low, medium, high


@dataclass
class NovelFeatures:
    """Extracted features of a novel"""
    novel_id: str

    # Basic metadata
    genre: str = ""
    tags: List[str] = field(default_factory=list)

    # Quality metrics
    quality_score: float = 0.0  # From quality analysis system
    popularity_score: float = 0.0  # From feedback system

    # Content characteristics
    target_audience: List[str] = field(default_factory=list)  # young_adult, adult, etc.
    content_features: Dict[str, float] = field(default_factory=dict)  # feature -> value

    # Engagement metrics
    avg_completion_rate: float = 0.0
    avg_rating: float = 0.0

    # Reader demographics (if available)
    reader_demographics: Dict[str, float] = field(default_factory=dict)


@dataclass
class RecommendationResult:
    """Single recommendation result"""
    novel_id: str
    score: float
    reason: str
    similar_points: List[str] = field(default_factory=list)
    confidence: float = 0.0
    diversity_bonus: float = 0.0

    # Metadata
    novel_title: str = ""
    novel_genre: str = ""
    predicted_match: float = 0.0


@dataclass
class RecommendationExplanation:
    """Explanation for recommendation"""
    recommended_novels: List[RecommendationResult]
    reader_profile_summary: str
    strategy_used: str
    confidence: float


class ReaderProfileBuilder:
    """Build reader profiles from reading history"""

    def __init__(self):
        """Initialize ReaderProfileBuilder"""
        self.genre_weights = {
            'fantasy': 1.0,
            'romance': 1.0,
            'mystery': 1.0,
            'scifi': 1.0,
            'historical': 1.0,
            'contemporary': 1.0,
            'thriller': 1.0,
            'horror': 1.0
        }

    def build_profile(
        self,
        reader_id: str,
        reading_history: List[Dict[str, Any]],
        feedback_history: List[Dict[str, Any]]
    ) -> ReaderProfile:
        """Build comprehensive reader profile"""
        # Extract genre preferences
        genre_prefs = self._extract_genre_preferences(reading_history)

        # Extract tag preferences
        tag_prefs = self._extract_tag_preferences(feedback_history)

        # Calculate reading behavior
        ratings = [f.get('rating', 0) for f in feedback_history if f.get('rating', 0) > 0]
        avg_rating = mean(ratings) if ratings else 0.0

        completed = sum(1 for h in reading_history if h.get('completed', False))
        total = len(reading_history)
        completion_rate = completed / total if total > 0 else 0.0

        # Analyze reading characteristics
        characteristics = self._analyze_characteristics(reading_history, feedback_history)

        # Calculate taste diversity
        diversity = self._calculate_diversity(genre_prefs, tag_prefs)

        # Determine activity level
        activity = self._determine_activity_level(total, len(feedback_history))

        return ReaderProfile(
            reader_id=reader_id,
            preferred_genres=genre_prefs,
            preferred_tags=tag_prefs,
            avg_rating_given=avg_rating,
            completion_rate=completion_rate,
            total_read=total,
            total_completed=completed,
            reading_characteristics=characteristics,
            taste_diversity=diversity,
            activity_level=activity
        )

    def _extract_genre_preferences(self, history: List[Dict]) -> List[Tuple[str, float]]:
        """Extract genre preferences from reading history"""
        genre_scores = defaultdict(float)
        genre_counts = defaultdict(int)

        for item in history:
            genre = item.get('genre', '')
            rating = item.get('rating', 0)
            completed = item.get('completed', False)

            if genre:
                # Weight by rating and completion
                weight = 1.0
                if rating > 0:
                    weight *= (rating / 5.0)
                if completed:
                    weight *= 1.5

                genre_scores[genre] += weight
                genre_counts[genre] += 1

        # Normalize scores
        if genre_scores:
            max_score = max(genre_scores.values())
            normalized = [(g, s / max_score) for g, s in genre_scores.items()]
            normalized.sort(key=lambda x: x[1], reverse=True)
            return normalized[:5]  # Top 5 genres

        return []

    def _extract_tag_preferences(self, feedbacks: List[Dict]) -> List[Tuple[str, float]]:
        """Extract tag preferences from feedbacks"""
        tag_scores = defaultdict(float)

        for feedback in feedbacks:
            rating = feedback.get('rating', 0)
            tags = feedback.get('tags', [])

            if rating > 0:
                for tag in tags:
                    # Higher rated novels contribute more to tag preference
                    tag_scores[tag] += (rating / 5.0)

        if tag_scores:
            max_score = max(tag_scores.values())
            normalized = [(t, s / max_score) for t, s in tag_scores.items()]
            normalized.sort(key=lambda x: x[1], reverse=True)
            return normalized[:10]  # Top 10 tags

        return []

    def _analyze_characteristics(
        self,
        history: List[Dict],
        feedbacks: List[Dict]
    ) -> Dict[str, float]:
        """Analyze reading characteristics"""
        characteristics = {}

        # Preference for long/short novels
        lengths = [h.get('chapter_count', 0) for h in history if h.get('chapter_count', 0) > 0]
        if lengths:
            avg_length = mean(lengths)
            characteristics['prefers_long'] = 1.0 if avg_length > 50 else 0.0
            characteristics['prefers_short'] = 1.0 if avg_length < 20 else 0.0

        # Preference for fast/slow pacing
        pacing_tags = ['fast_paced', 'slow_paced']
        for tag in pacing_tags:
            count = sum(1 for f in feedbacks if tag in f.get('tags', []))
            characteristics[f'prefers_{tag}'] = count / len(feedbacks) if feedbacks else 0.0

        # Quality sensitivity
        ratings = [f.get('rating', 0) for f in feedbacks if f.get('rating', 0) > 0]
        if ratings:
            rating_std = stdev(ratings) if len(ratings) > 1 else 0.0
            # Low std dev = consistent ratings = quality sensitive
            characteristics['quality_sensitive'] = max(0.0, 1.0 - rating_std)

        return characteristics

    def _calculate_diversity(
        self,
        genre_prefs: List[Tuple[str, float]],
        tag_prefs: List[Tuple[str, float]]
    ) -> float:
        """Calculate taste diversity"""
        # More genres and tags with significant weights = higher diversity
        significant_genres = sum(1 for _, w in genre_prefs if w > 0.3)
        significant_tags = sum(1 for _, w in tag_prefs if w > 0.3)

        # Normalize to 0-1
        diversity = min(1.0, (significant_genres + significant_tags) / 10.0)
        return diversity

    def _determine_activity_level(self, read_count: int, feedback_count: int) -> str:
        """Determine reader activity level"""
        total_activity = read_count + feedback_count

        if total_activity >= 20:
            return "high"
        elif total_activity >= 5:
            return "medium"
        else:
            return "low"


class NovelFeatureExtractor:
    """Extract features from novels"""

    def __init__(self):
        """Initialize NovelFeatureExtractor"""
        self.genre_keywords = {
            'fantasy': ['魔法', '奇幻', '异世界', '修仙', '穿越'],
            'romance': ['爱情', '言情', '恋爱', '情感'],
            'mystery': ['悬疑', '推理', '侦探', '解谜'],
            'scifi': ['科幻', '未来', '科技', '太空'],
            'historical': ['历史', '古代', '朝代', '古风'],
            'contemporary': ['现代', '都市', '现实'],
            'thriller': ['惊悚', '紧张', '刺激'],
            'horror': ['恐怖', '鬼怪', '惊悚']
        }

    def extract_features(
        self,
        novel_id: str,
        metadata: Dict[str, Any],
        quality_metrics: Optional[Dict[str, float]] = None,
        feedback_metrics: Optional[Dict[str, float]] = None
    ) -> NovelFeatures:
        """Extract comprehensive novel features"""
        # Extract genre
        genre = self._detect_genre(metadata)

        # Extract tags
        tags = metadata.get('tags', [])

        # Quality score
        quality_score = quality_metrics.get('overall_score', 0.0) if quality_metrics else 0.0

        # Popularity score
        popularity_score = feedback_metrics.get('popularity_score', 0.0) if feedback_metrics else 0.0

        # Target audience
        target_audience = self._determine_target_audience(metadata)

        # Content features
        content_features = self._extract_content_features(metadata, quality_metrics)

        # Engagement metrics
        avg_completion = feedback_metrics.get('avg_completion_rate', 0.0) if feedback_metrics else 0.0
        avg_rating = feedback_metrics.get('avg_rating', 0.0) if feedback_metrics else 0.0

        return NovelFeatures(
            novel_id=novel_id,
            genre=genre,
            tags=tags,
            quality_score=quality_score,
            popularity_score=popularity_score,
            target_audience=target_audience,
            content_features=content_features,
            avg_completion_rate=avg_completion,
            avg_rating=avg_rating
        )

    def _detect_genre(self, metadata: Dict) -> str:
        """Detect genre from metadata"""
        # Direct genre field
        if 'genre' in metadata:
            return metadata['genre']

        # Detect from keywords
        description = metadata.get('description', '')
        for genre, keywords in self.genre_keywords.items():
            if any(kw in description for kw in keywords):
                return genre

        return 'general'

    def _determine_target_audience(self, metadata: Dict) -> List[str]:
        """Determine target audience"""
        audience = []

        # From metadata
        if metadata.get('young_adult'):
            audience.append('young_adult')
        if metadata.get('adult'):
            audience.append('adult')

        # From content
        tags = metadata.get('tags', [])
        if any(tag in tags for tag in ['校园', '青春', '成长']):
            audience.append('young_adult')
        if any(tag in tags for tag in ['职场', '成熟', '复杂']):
            audience.append('adult')

        return audience if audience else ['general']

    def _extract_content_features(
        self,
        metadata: Dict,
        quality_metrics: Optional[Dict[str, float]]
    ) -> Dict[str, float]:
        """Extract content features"""
        features = {}

        tags = metadata.get('tags', [])

        # Feature flags based on tags
        feature_tags = {
            'has_romance': 'romantic',
            'is_fast_paced': 'fast_paced',
            'is_slow_paced': 'slow_paced',
            'is_character_driven': 'character_driven',
            'is_plot_driven': 'plot_driven',
            'has_cliffhangers': 'cliffhanger',
            'is_emotional': 'emotional'
        }

        for feature, tag in feature_tags.items():
            features[feature] = 1.0 if tag in tags else 0.0

        # Quality-based features
        if quality_metrics:
            features['high_quality'] = 1.0 if quality_metrics.get('overall_score', 0) >= 80 else 0.0
            features['well_written'] = quality_metrics.get('prose_quality', 0) / 100.0

        return features


class SimilarityCalculator:
    """Calculate similarity between readers and novels"""

    def __init__(self):
        """Initialize SimilarityCalculator"""
        self.genre_similarity_weight = 0.3
        self.tag_similarity_weight = 0.3
        self.quality_weight = 0.2
        self.popularity_weight = 0.1
        self.characteristic_weight = 0.1

    def calculate_reader_novel_similarity(
        self,
        profile: ReaderProfile,
        novel: NovelFeatures
    ) -> float:
        """Calculate similarity score between reader and novel"""
        # Genre similarity
        genre_sim = self._calculate_genre_similarity(profile, novel)

        # Tag similarity
        tag_sim = self._calculate_tag_similarity(profile, novel)

        # Quality preference
        quality_sim = self._calculate_quality_preference(profile, novel)

        # Popularity preference
        popularity_sim = self._calculate_popularity_preference(profile, novel)

        # Characteristic match
        characteristic_sim = self._calculate_characteristic_match(profile, novel)

        # Weighted sum
        similarity = (
            genre_sim * self.genre_similarity_weight +
            tag_sim * self.tag_similarity_weight +
            quality_sim * self.quality_weight +
            popularity_sim * self.popularity_weight +
            characteristic_sim * self.characteristic_weight
        )

        return similarity

    def _calculate_genre_similarity(self, profile: ReaderProfile, novel: NovelFeatures) -> float:
        """Calculate genre similarity"""
        if not profile.preferred_genres:
            return 0.5  # Neutral for new readers

        # Check if novel genre matches preferred genres
        for genre, weight in profile.preferred_genres:
            if genre == novel.genre:
                return weight

        return 0.0

    def _calculate_tag_similarity(self, profile: ReaderProfile, novel: NovelFeatures) -> float:
        """Calculate tag similarity"""
        if not profile.preferred_tags or not novel.tags:
            return 0.0

        # Calculate overlap
        preferred_tags = set(tag for tag, _ in profile.preferred_tags)
        novel_tags = set(novel.tags)

        if not preferred_tags or not novel_tags:
            return 0.0

        # Jaccard similarity
        intersection = preferred_tags & novel_tags
        union = preferred_tags | novel_tags

        if not union:
            return 0.0

        return len(intersection) / len(union)

    def _calculate_quality_preference(self, profile: ReaderProfile, novel: NovelFeatures) -> float:
        """Calculate quality preference match"""
        # Quality sensitive readers prefer high quality
        if profile.reading_characteristics.get('quality_sensitive', 0) > 0.7:
            return novel.quality_score / 100.0

        # Others are more lenient
        return min(1.0, novel.quality_score / 60.0)

    def _calculate_popularity_preference(self, profile: ReaderProfile, novel: NovelFeatures) -> float:
        """Calculate popularity preference"""
        # Assume most readers prefer popular novels
        return min(1.0, novel.popularity_score / 50.0)

    def _calculate_characteristic_match(self, profile: ReaderProfile, novel: NovelFeatures) -> float:
        """Calculate characteristic match"""
        if not profile.reading_characteristics or not novel.content_features:
            return 0.5

        matches = 0
        total = 0

        for char, pref_value in profile.reading_characteristics.items():
            if char in novel.content_features:
                novel_value = novel.content_features[char]
                # Both prefer and have = match
                if pref_value > 0.5 and novel_value > 0.5:
                    matches += 1
                total += 1

        return matches / total if total > 0 else 0.5


class ContentRecommender:
    """Core recommendation engine"""

    def __init__(self):
        """Initialize ContentRecommender"""
        self.profile_builder = ReaderProfileBuilder()
        self.feature_extractor = NovelFeatureExtractor()
        self.similarity_calculator = SimilarityCalculator()

    def recommend(
        self,
        reader_profile: ReaderProfile,
        candidate_novels: List[NovelFeatures],
        n: int = 10,
        exclude_read: Optional[Set[str]] = None
    ) -> List[RecommendationResult]:
        """Generate personalized recommendations"""
        exclude_read = exclude_read or set()

        # Calculate similarity for each novel
        scored_novels = []
        for novel in candidate_novels:
            if novel.novel_id in exclude_read:
                continue

            similarity = self.similarity_calculator.calculate_reader_novel_similarity(
                reader_profile, novel
            )

            # Apply diversity penalty for similar recommendations
            diversity_penalty = self._calculate_diversity_penalty(
                novel, [r.novel_id for r in scored_novels], candidate_novels
            )

            final_score = similarity - diversity_penalty

            # Generate recommendation
            result = self._create_recommendation(
                novel, final_score, reader_profile
            )

            scored_novels.append(result)

        # Sort by score
        scored_novels.sort(key=lambda r: r.score, reverse=True)

        # Apply diversity boost for top N
        scored_novels = self._boost_diversity(scored_novels, reader_profile)

        return scored_novels[:n]

    def _calculate_diversity_penalty(
        self,
        novel: NovelFeatures,
        already_recommended: List[str],
        all_novels: List[NovelFeatures]
    ) -> float:
        """Calculate penalty for lack of diversity"""
        if not already_recommended:
            return 0.0

        # Find features of already recommended novels
        recommended_genres = set()
        for n in all_novels:
            if n.novel_id in already_recommended:
                recommended_genres.add(n.genre)

        # Penalize if same genre as already recommended
        if novel.genre in recommended_genres:
            return 0.1

        return 0.0

    def _boost_diversity(
        self,
        recommendations: List[RecommendationResult],
        profile: ReaderProfile
    ) -> List[RecommendationResult]:
        """Boost diverse recommendations"""
        if profile.taste_diversity > 0.7:
            # High diversity readers: boost different genres in top results
            seen_genres = set()
            for rec in recommendations:
                if rec.novel_genre not in seen_genres:
                    rec.diversity_bonus = 0.05
                    rec.score += rec.diversity_bonus
                    seen_genres.add(rec.novel_genre)

        return recommendations

    def _create_recommendation(
        self,
        novel: NovelFeatures,
        score: float,
        profile: ReaderProfile
    ) -> RecommendationResult:
        """Create recommendation result with explanation"""
        # Generate reason
        reason_parts = []
        similar_points = []

        # Genre match
        if profile.preferred_genres:
            top_genre = profile.preferred_genres[0][0]
            if top_genre == novel.genre:
                reason_parts.append(f"符合您对{top_genre}的偏好")
                similar_points.append(f"属于您喜欢的{top_genre}类型")

        # Tag match
        if profile.preferred_tags and novel.tags:
            preferred_tags = set(tag for tag, _ in profile.preferred_tags[:5])
            common_tags = preferred_tags & set(novel.tags)
            if common_tags:
                reason_parts.append(f"包含您喜欢的标签: {', '.join(list(common_tags)[:3])}")
                similar_points.extend([f"有{tag}元素" for tag in list(common_tags)[:2]])

        # Quality
        if novel.quality_score >= 80:
            reason_parts.append("高质量作品")
            similar_points.append("评分很高")

        # Popularity
        if novel.popularity_score >= 70:
            reason_parts.append("读者好评如潮")
            similar_points.append("很受欢迎")

        reason = "；".join(reason_parts) if reason_parts else "为您推荐"

        # Calculate confidence
        confidence = min(1.0, score + 0.2)

        return RecommendationResult(
            novel_id=novel.novel_id,
            score=score,
            reason=reason,
            similar_points=similar_points,
            confidence=confidence,
            novel_genre=novel.genre,
            predicted_match=score
        )


class IntelligentRecommendationSystem:
    """Main recommendation system"""

    def __init__(self):
        """Initialize IntelligentRecommendationSystem"""
        self.profile_builder = ReaderProfileBuilder()
        self.feature_extractor = NovelFeatureExtractor()
        self.recommender = ContentRecommender()

        # Storage
        self.reader_profiles: Dict[str, ReaderProfile] = {}
        self.novel_features: Dict[str, NovelFeatures] = {}

    def update_reader_profile(
        self,
        reader_id: str,
        reading_history: List[Dict[str, Any]],
        feedback_history: List[Dict[str, Any]]
    ) -> ReaderProfile:
        """Update or create reader profile"""
        profile = self.profile_builder.build_profile(
            reader_id, reading_history, feedback_history
        )
        self.reader_profiles[reader_id] = profile
        return profile

    def add_novel_features(
        self,
        novel_id: str,
        metadata: Dict[str, Any],
        quality_metrics: Optional[Dict[str, float]] = None,
        feedback_metrics: Optional[Dict[str, float]] = None
    ) -> NovelFeatures:
        """Add or update novel features"""
        features = self.feature_extractor.extract_features(
            novel_id, metadata, quality_metrics, feedback_metrics
        )
        self.novel_features[novel_id] = features
        return features

    def get_recommendations(
        self,
        reader_id: str,
        n: int = 10,
        exclude_read: Optional[Set[str]] = None
    ) -> RecommendationExplanation:
        """Get personalized recommendations for reader"""
        # Get or create profile
        profile = self.reader_profiles.get(reader_id)
        if not profile:
            # Cold start: return popular novels
            return self._cold_start_recommendations(n)

        # Get candidates
        candidates = list(self.novel_features.values())
        if not candidates:
            return self._empty_recommendations()

        # Generate recommendations
        recommendations = self.recommender.recommend(
            profile, candidates, n, exclude_read
        )

        # Create explanation
        explanation = self._create_explanation(recommendations, profile)

        return explanation

    def get_similar_novels(
        self,
        novel_id: str,
        n: int = 5
    ) -> List[Tuple[str, float]]:
        """Find novels similar to given novel"""
        if novel_id not in self.novel_features:
            return []

        target = self.novel_features[novel_id]
        candidates = [n for n in self.novel_features.values() if n.novel_id != novel_id]

        # Calculate similarities
        similarities = []
        for candidate in candidates:
            sim = self._calculate_novel_similarity(target, candidate)
            similarities.append((candidate.novel_id, sim))

        # Sort and return top N
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:n]

    def _calculate_novel_similarity(
        self,
        novel1: NovelFeatures,
        novel2: NovelFeatures
    ) -> float:
        """Calculate similarity between two novels"""
        # Genre match
        genre_match = 1.0 if novel1.genre == novel2.genre else 0.0

        # Tag overlap
        if novel1.tags and novel2.tags:
            tags1 = set(novel1.tags)
            tags2 = set(novel2.tags)
            intersection = tags1 & tags2
            union = tags1 | tags2
            tag_overlap = len(intersection) / len(union) if union else 0.0
        else:
            tag_overlap = 0.0

        # Quality similarity
        quality_diff = abs(novel1.quality_score - novel2.quality_score) / 100.0
        quality_sim = 1.0 - quality_diff

        # Weighted combination
        similarity = (
            genre_match * 0.4 +
            tag_overlap * 0.4 +
            quality_sim * 0.2
        )

        return similarity

    def _cold_start_recommendations(self, n: int) -> RecommendationExplanation:
        """Generate cold start recommendations (new users)"""
        # Return most popular novels
        popular_novels = sorted(
            self.novel_features.items(),
            key=lambda x: x[1].popularity_score,
            reverse=True
        )[:n]

        recommendations = [
            RecommendationResult(
                novel_id=novel_id,
                score=features.popularity_score / 100.0,
                reason="热门推荐",
                similar_points=["受欢迎的作品"],
                confidence=0.5
            )
            for novel_id, features in popular_novels
        ]

        return RecommendationExplanation(
            recommended_novels=recommendations,
            reader_profile_summary="新用户，基于热门度推荐",
            strategy_used="popularity_based",
            confidence=0.5
        )

    def _empty_recommendations(self) -> RecommendationExplanation:
        """Return empty recommendations"""
        return RecommendationExplanation(
            recommended_novels=[],
            reader_profile_summary="暂无推荐",
            strategy_used="none",
            confidence=0.0
        )

    def _create_explanation(
        self,
        recommendations: List[RecommendationResult],
        profile: ReaderProfile
    ) -> RecommendationExplanation:
        """Create recommendation explanation"""
        # Profile summary
        if profile.preferred_genres:
            top_genres = ', '.join([g for g, _ in profile.preferred_genres[:3]])
            summary = f"您偏好{top_genres}类作品"
        else:
            summary = "基于您的阅读历史推荐"

        # Determine strategy
        if profile.activity_level == "low":
            strategy = "exploration_based"
        elif profile.taste_diversity > 0.7:
            strategy = "diversity_focused"
        else:
            strategy = "preference_based"

        # Overall confidence
        avg_confidence = mean([r.confidence for r in recommendations]) if recommendations else 0.0

        return RecommendationExplanation(
            recommended_novels=recommendations,
            reader_profile_summary=summary,
            strategy_used=strategy,
            confidence=avg_confidence
        )
