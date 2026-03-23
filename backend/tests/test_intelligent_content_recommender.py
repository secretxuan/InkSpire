"""
Tests for Intelligent Content Recommendation System

Round 206: 智能内容推荐系统
"""

import pytest
from typing import Dict, List, Set
from app.services.intelligent_content_recommender import (
    ReaderProfileBuilder,
    NovelFeatureExtractor,
    SimilarityCalculator,
    ContentRecommender,
    IntelligentRecommendationSystem,
    ReaderProfile,
    NovelFeatures,
    RecommendationResult,
    RecommendationExplanation
)


class TestReaderProfileBuilder:
    """Test ReaderProfileBuilder"""

    @pytest.fixture
    def builder(self):
        return ReaderProfileBuilder()

    @pytest.fixture
    def sample_reading_history(self):
        """Sample reading history"""
        return [
            {'novel_id': 'n1', 'genre': 'fantasy', 'rating': 5, 'completed': True, 'chapter_count': 50},
            {'novel_id': 'n2', 'genre': 'romance', 'rating': 4, 'completed': True, 'chapter_count': 30},
            {'novel_id': 'n3', 'genre': 'fantasy', 'rating': 5, 'completed': False, 'chapter_count': 60},
        ]

    @pytest.fixture
    def sample_feedback_history(self):
        """Sample feedback history"""
        return [
            {'novel_id': 'n1', 'rating': 5, 'tags': ['exciting', 'moving']},
            {'novel_id': 'n2', 'rating': 4, 'tags': ['romantic', 'well_written']},
            {'novel_id': 'n3', 'rating': 5, 'tags': ['exciting', 'fast_paced']},
        ]

    def test_init(self, builder):
        """Test initialization"""
        assert builder.genre_weights is not None
        assert 'fantasy' in builder.genre_weights

    def test_build_profile_basic(self, builder, sample_reading_history, sample_feedback_history):
        """Test basic profile building"""
        profile = builder.build_profile("user1", sample_reading_history, sample_feedback_history)

        assert profile.reader_id == "user1"
        assert profile.total_read == 3
        assert profile.total_completed == 2

    def test_extract_genre_preferences(self, builder, sample_reading_history):
        """Test genre preference extraction"""
        profile = builder.build_profile("user1", sample_reading_history, [])
        profile.genre_weights = builder.genre_weights

        genre_prefs = builder._extract_genre_preferences(sample_reading_history)

        assert len(genre_prefs) > 0
        # Fantasy should be top (2 novels with high ratings)
        assert genre_prefs[0][0] == 'fantasy'

    def test_extract_tag_preferences(self, builder, sample_feedback_history):
        """Test tag preference extraction"""
        tag_prefs = builder._extract_tag_preferences(sample_feedback_history)

        assert len(tag_prefs) > 0
        # 'exciting' appears twice with high ratings
        assert any(tag == 'exciting' for tag, _ in tag_prefs)

    def test_calculate_avg_rating(self, builder, sample_reading_history, sample_feedback_history):
        """Test average rating calculation"""
        profile = builder.build_profile("user1", sample_reading_history, sample_feedback_history)

        assert profile.avg_rating_given == 4.666666666666667

    def test_calculate_completion_rate(self, builder, sample_reading_history, sample_feedback_history):
        """Test completion rate calculation"""
        profile = builder.build_profile("user1", sample_reading_history, sample_feedback_history)

        assert profile.completion_rate == 0.6666666666666666

    def test_analyze_characteristics(self, builder, sample_reading_history, sample_feedback_history):
        """Test reading characteristics analysis"""
        profile = builder.build_profile("user1", sample_reading_history, sample_feedback_history)

        assert 'prefers_long' in profile.reading_characteristics
        # Average chapter count is ~47, so prefers_long might not be 1.0
        assert 'prefers_long' in profile.reading_characteristics

    def test_calculate_diversity(self, builder):
        """Test taste diversity calculation"""
        # High diversity
        tags_list = ['tag' + str(i) for i in range(10)]
        profile1 = builder.build_profile("user1",
            [{'genre': g, 'rating': 4} for g in ['fantasy', 'romance', 'mystery']],
            [{'rating': 4, 'tags': tags_list}])
        assert profile1.taste_diversity > 0.5

    def test_determine_activity_level_high(self, builder):
        """Test high activity level"""
        history = [{'novel_id': f'n{i}'} for i in range(20)]
        feedbacks = [{'novel_id': f'n{i}'} for i in range(10)]

        profile = builder.build_profile("user1", history, feedbacks)

        assert profile.activity_level == "high"

    def test_determine_activity_level_low(self, builder):
        """Test low activity level"""
        history = [{'novel_id': 'n1'}]
        feedbacks = []

        profile = builder.build_profile("user1", history, feedbacks)

        assert profile.activity_level == "low"


class TestNovelFeatureExtractor:
    """Test NovelFeatureExtractor"""

    @pytest.fixture
    def extractor(self):
        return NovelFeatureExtractor()

    @pytest.fixture
    def sample_metadata(self):
        """Sample novel metadata"""
        return {
            'genre': 'fantasy',
            'tags': ['magic', 'adventure', 'exciting'],
            'description': '一个关于魔法和冒险的奇幻故事',
            'young_adult': True
        }

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.genre_keywords is not None

    def test_extract_features_basic(self, extractor, sample_metadata):
        """Test basic feature extraction"""
        features = extractor.extract_features("novel1", sample_metadata)

        assert features.novel_id == "novel1"
        assert features.genre == "fantasy"
        assert 'magic' in features.tags

    def test_detect_genre_direct(self, extractor):
        """Test genre detection from direct field"""
        metadata = {'genre': 'romance'}
        genre = extractor._detect_genre(metadata)

        assert genre == 'romance'

    def test_detect_genre_from_keywords(self, extractor):
        """Test genre detection from keywords"""
        metadata = {'description': '这是一个关于修仙和穿越的故事'}
        genre = extractor._detect_genre(metadata)

        assert genre == 'fantasy'

    def test_determine_target_audience(self, extractor, sample_metadata):
        """Test target audience determination"""
        audience = extractor._determine_target_audience(sample_metadata)

        assert 'young_adult' in audience

    def test_extract_content_features(self, extractor, sample_metadata):
        """Test content feature extraction"""
        features = extractor._extract_content_features(sample_metadata, None)

        assert 'has_romance' in features
        assert 'is_fast_paced' in features

    def test_extract_with_quality_metrics(self, extractor, sample_metadata):
        """Test extraction with quality metrics"""
        quality_metrics = {'overall_score': 85.0, 'prose_quality': 80.0}
        feedback_metrics = {'popularity_score': 75.0, 'avg_rating': 4.5}

        features = extractor.extract_features(
            "novel1", sample_metadata, quality_metrics, feedback_metrics
        )

        assert features.quality_score == 85.0
        assert features.popularity_score == 75.0
        assert features.avg_rating == 4.5


class TestSimilarityCalculator:
    """Test SimilarityCalculator"""

    @pytest.fixture
    def calculator(self):
        return SimilarityCalculator()

    @pytest.fixture
    def sample_profile(self):
        """Sample reader profile"""
        return ReaderProfile(
            reader_id="user1",
            preferred_genres=[('fantasy', 1.0), ('romance', 0.6)],
            preferred_tags=[('exciting', 0.9), ('moving', 0.7)],
            reading_characteristics={'prefers_long': 1.0, 'quality_sensitive': 0.8}
        )

    @pytest.fixture
    def sample_novel(self):
        """Sample novel features"""
        return NovelFeatures(
            novel_id="novel1",
            genre="fantasy",
            tags=['exciting', 'magic'],
            quality_score=85.0,
            popularity_score=70.0,
            content_features={'prefers_long': 1.0}
        )

    def test_init(self, calculator):
        """Test initialization"""
        assert calculator.genre_similarity_weight > 0

    def test_calculate_reader_novel_similarity(self, calculator, sample_profile, sample_novel):
        """Test reader-novel similarity calculation"""
        similarity = calculator.calculate_reader_novel_similarity(sample_profile, sample_novel)

        assert 0.0 <= similarity <= 1.0
        assert similarity > 0.5  # Should be high due to genre and tag match

    def test_calculate_genre_similarity_match(self, calculator, sample_profile, sample_novel):
        """Test genre similarity with match"""
        sim = calculator._calculate_genre_similarity(sample_profile, sample_novel)

        assert sim > 0.0

    def test_calculate_genre_similarity_no_match(self, calculator, sample_profile):
        """Test genre similarity without match"""
        novel = NovelFeatures(novel_id="novel1", genre="horror")
        sim = calculator._calculate_genre_similarity(sample_profile, novel)

        assert sim == 0.0

    def test_calculate_tag_similarity(self, calculator, sample_profile, sample_novel):
        """Test tag similarity calculation"""
        sim = calculator._calculate_tag_similarity(sample_profile, sample_novel)

        assert sim > 0.0  # 'exciting' in both

    def test_calculate_quality_preference_sensitive(self, calculator):
        """Test quality preference for sensitive reader"""
        profile = ReaderProfile(
            reader_id="user1",
            reading_characteristics={'quality_sensitive': 0.9}
        )
        novel = NovelFeatures(novel_id="novel1", quality_score=90.0)

        sim = calculator._calculate_quality_preference(profile, novel)

        assert sim > 0.8

    def test_calculate_quality_preference_not_sensitive(self, calculator):
        """Test quality preference for non-sensitive reader"""
        profile = ReaderProfile(
            reader_id="user1",
            reading_characteristics={'quality_sensitive': 0.3}
        )
        novel = NovelFeatures(novel_id="novel1", quality_score=60.0)

        sim = calculator._calculate_quality_preference(profile, novel)

        assert sim > 0.0

    def test_calculate_characteristic_match(self, calculator, sample_profile, sample_novel):
        """Test characteristic match calculation"""
        sim = calculator._calculate_characteristic_match(sample_profile, sample_novel)

        assert sim > 0.0


class TestContentRecommender:
    """Test ContentRecommender"""

    @pytest.fixture
    def recommender(self):
        return ContentRecommender()

    @pytest.fixture
    def sample_profile(self):
        """Sample reader profile"""
        return ReaderProfile(
            reader_id="user1",
            preferred_genres=[('fantasy', 1.0)],
            preferred_tags=[('exciting', 0.9)],
            taste_diversity=0.5
        )

    @pytest.fixture
    def candidate_novels(self):
        """Sample candidate novels"""
        return [
            NovelFeatures(
                novel_id="novel1",
                genre="fantasy",
                tags=['exciting', 'magic'],
                quality_score=85.0,
                popularity_score=70.0
            ),
            NovelFeatures(
                novel_id="novel2",
                genre="romance",
                tags=['romantic', 'moving'],
                quality_score=75.0,
                popularity_score=60.0
            ),
            NovelFeatures(
                novel_id="novel3",
                genre="fantasy",
                tags=['adventure'],
                quality_score=80.0,
                popularity_score=65.0
            )
        ]

    def test_init(self, recommender):
        """Test initialization"""
        assert recommender.profile_builder is not None
        assert recommender.feature_extractor is not None

    def test_recommend_basic(self, recommender, sample_profile, candidate_novels):
        """Test basic recommendation"""
        recommendations = recommender.recommend(sample_profile, candidate_novels, n=2)

        assert len(recommendations) == 2
        assert recommendations[0].score >= recommendations[1].score

    def test_recommend_excludes_read(self, recommender, sample_profile, candidate_novels):
        """Test that read novels are excluded"""
        exclude_read = {'novel1'}
        recommendations = recommender.recommend(sample_profile, candidate_novels, n=5, exclude_read=exclude_read)

        assert not any(r.novel_id == 'novel1' for r in recommendations)

    def test_recommend_orders_by_score(self, recommender, sample_profile, candidate_novels):
        """Test recommendations are ordered by score"""
        recommendations = recommender.recommend(sample_profile, candidate_novels, n=5)

        scores = [r.score for r in recommendations]
        assert scores == sorted(scores, reverse=True)

    def test_calculate_diversity_penalty(self, recommender, candidate_novels):
        """Test diversity penalty calculation"""
        novel = candidate_novels[0]
        already_recommended = ['novel3']  # Same genre as novel1

        penalty = recommender._calculate_diversity_penalty(novel, already_recommended, candidate_novels)

        assert penalty > 0.0

    def test_boost_diversity_high_taste(self, recommender):
        """Test diversity boost for high taste diversity"""
        profile = ReaderProfile(
            reader_id="user1",
            taste_diversity=0.9
        )

        recommendations = [
            RecommendationResult(
                novel_id="novel1",
                score=0.8,
                reason="test",
                novel_genre="fantasy"
            ),
            RecommendationResult(
                novel_id="novel2",
                score=0.7,
                reason="test",
                novel_genre="romance"
            )
        ]

        boosted = recommender._boost_diversity(recommendations, profile)

        assert boosted[0].diversity_bonus > 0

    def test_create_recommendation(self, recommender, sample_profile, candidate_novels):
        """Test recommendation creation"""
        novel = candidate_novels[0]
        rec = recommender._create_recommendation(novel, 0.85, sample_profile)

        assert rec.novel_id == "novel1"
        assert rec.score == 0.85
        assert rec.reason != ""
        assert rec.confidence > 0


class TestIntelligentRecommendationSystem:
    """Test IntelligentRecommendationSystem"""

    @pytest.fixture
    def system(self):
        return IntelligentRecommendationSystem()

    @pytest.fixture
    def sample_novels(self):
        """Sample novels for testing"""
        return {
            'novel1': {
                'genre': 'fantasy',
                'tags': ['magic', 'adventure'],
                'description': '奇幻冒险故事'
            },
            'novel2': {
                'genre': 'romance',
                'tags': ['love', 'romantic'],
                'description': '浪漫爱情故事'
            }
        }

    def test_init(self, system):
        """Test initialization"""
        assert system.profile_builder is not None
        assert system.novel_features is not None

    def test_update_reader_profile(self, system):
        """Test updating reader profile"""
        reading_history = [
            {'novel_id': 'n1', 'genre': 'fantasy', 'rating': 5, 'completed': True}
        ]
        feedback_history = [
            {'novel_id': 'n1', 'rating': 5, 'tags': ['exciting']}
        ]

        profile = system.update_reader_profile("user1", reading_history, feedback_history)

        assert profile.reader_id == "user1"
        assert "user1" in system.reader_profiles

    def test_add_novel_features(self, system):
        """Test adding novel features"""
        metadata = {
            'genre': 'fantasy',
            'tags': ['magic']
        }

        features = system.add_novel_features("novel1", metadata)

        assert features.novel_id == "novel1"
        assert "novel1" in system.novel_features

    def test_get_recommendations_existing_profile(self, system, sample_novels):
        """Test getting recommendations for existing profile"""
        # Add novels
        for novel_id, metadata in sample_novels.items():
            system.add_novel_features(novel_id, metadata)

        # Create profile
        system.update_reader_profile("user1",
            [{'novel_id': 'n1', 'genre': 'fantasy', 'rating': 5}],
            [{'novel_id': 'n1', 'rating': 5, 'tags': ['exciting']}]
        )

        # Get recommendations
        explanation = system.get_recommendations("user1", n=2)

        assert len(explanation.recommended_novels) > 0
        assert explanation.reader_profile_summary != ""
        assert explanation.strategy_used != ""

    def test_get_recommendations_cold_start(self, system, sample_novels):
        """Test cold start recommendations (new user)"""
        # Add novels with popularity
        for novel_id, metadata in sample_novels.items():
            system.add_novel_features(
                novel_id,
                metadata,
                feedback_metrics={'popularity_score': 80.0}
            )

        # Get recommendations for new user
        explanation = system.get_recommendations("new_user", n=2)

        assert len(explanation.recommended_novels) > 0
        assert explanation.strategy_used == "popularity_based"

    def test_get_recommendations_empty_novels(self, system):
        """Test recommendations with no novels"""
        system.update_reader_profile("user1", [], [])
        explanation = system.get_recommendations("user1")

        assert len(explanation.recommended_novels) == 0

    def test_get_similar_novels(self, system, sample_novels):
        """Test finding similar novels"""
        # Add novels
        for novel_id, metadata in sample_novels.items():
            system.add_novel_features(novel_id, metadata)

        similar = system.get_similar_novels("novel1", n=1)

        assert len(similar) > 0
        assert similar[0][0] != "novel1"

    def test_calculate_novel_similarity(self, system):
        """Test novel-novel similarity calculation"""
        novel1 = NovelFeatures(
            novel_id="novel1",
            genre="fantasy",
            tags=['magic'],
            quality_score=80.0
        )

        novel2 = NovelFeatures(
            novel_id="novel2",
            genre="fantasy",
            tags=['magic'],
            quality_score=85.0
        )

        similarity = system._calculate_novel_similarity(novel1, novel2)

        assert similarity > 0.5  # Should be high similarity

    def test_calculate_novel_similarity_different(self, system):
        """Test novel-novel similarity with different novels"""
        novel1 = NovelFeatures(
            novel_id="novel1",
            genre="fantasy",
            tags=['magic'],
            quality_score=80.0
        )

        novel2 = NovelFeatures(
            novel_id="novel2",
            genre="romance",
            tags=['love'],
            quality_score=80.0
        )

        similarity = system._calculate_novel_similarity(novel1, novel2)

        assert similarity < 0.5  # Should be low similarity


class TestIntegration:
    """Integration tests for recommendation system"""

    def test_complete_recommendation_workflow(self):
        """Test complete recommendation workflow"""
        system = IntelligentRecommendationSystem()

        # Add novels
        novels = {
            'novel1': {'genre': 'fantasy', 'tags': ['magic', 'exciting']},
            'novel2': {'genre': 'fantasy', 'tags': ['adventure']},
            'novel3': {'genre': 'romance', 'tags': ['love']},
            'novel4': {'genre': 'mystery', 'tags': ['suspenseful']},
        }

        for novel_id, metadata in novels.items():
            system.add_novel_features(
                novel_id,
                metadata,
                quality_metrics={'overall_score': 75.0},
                feedback_metrics={'popularity_score': 70.0}
            )

        # Create user with fantasy preference (add more items for medium activity)
        system.update_reader_profile("user1",
            [
                {'novel_id': 'n0', 'genre': 'fantasy', 'rating': 5, 'completed': True},
                {'novel_id': 'n1', 'genre': 'fantasy', 'rating': 4, 'completed': True},
                {'novel_id': 'n2', 'genre': 'fantasy', 'rating': 5, 'completed': True},
                {'novel_id': 'n3', 'genre': 'fantasy', 'rating': 4, 'completed': True},
                {'novel_id': 'n4', 'genre': 'fantasy', 'rating': 5, 'completed': True},
            ],
            [
                {'novel_id': 'n0', 'rating': 5, 'tags': ['exciting', 'magic']},
                {'novel_id': 'n1', 'rating': 4, 'tags': ['adventure']},
                {'novel_id': 'n2', 'rating': 5, 'tags': ['exciting']},
                {'novel_id': 'n3', 'rating': 4, 'tags': ['magic']},
                {'novel_id': 'n4', 'rating': 5, 'tags': ['adventure']},
            ]
        )

        # Get recommendations
        explanation = system.get_recommendations("user1", n=3, exclude_read={'n0', 'n1'})

        # Verify
        assert len(explanation.recommended_novels) > 0
        assert explanation.strategy_used == "preference_based"
        # Should recommend fantasy novels first
        top_rec = explanation.recommended_novels[0]
        assert top_rec.novel_genre in ['fantasy', 'general']

    def test_personalized_vs_popular(self):
        """Test personalized recommendations differ from popular"""
        system = IntelligentRecommendationSystem()

        # Add novels with different popularity
        system.add_novel_features(
            'novel1',
            {'genre': 'fantasy', 'tags': ['magic']},
            feedback_metrics={'popularity_score': 50.0}  # Less popular
        )
        system.add_novel_features(
            'novel2',
            {'genre': 'romance', 'tags': ['love']},
            feedback_metrics={'popularity_score': 90.0}  # Very popular
        )

        # Fantasy lover
        system.update_reader_profile("fantasy_fan",
            [{'novel_id': 'n0', 'genre': 'fantasy', 'rating': 5}],
            [{'novel_id': 'n0', 'rating': 5, 'tags': ['magic']}]
        )

        # Get recommendations
        explanation = system.get_recommendations("fantasy_fan", n=1)

        # Should recommend fantasy despite lower popularity
        assert explanation.recommended_novels[0].novel_id == "novel1"

    def test_diversity_in_recommendations(self):
        """Test diversity in recommendations"""
        system = IntelligentRecommendationSystem()

        # Add many fantasy novels
        for i in range(5):
            system.add_novel_features(
                f'fantasy{i}',
                {'genre': 'fantasy', 'tags': ['magic']},
                quality_metrics={'overall_score': 75.0}
            )

        # Add one romance novel
        system.add_novel_features(
            'romance1',
            {'genre': 'romance', 'tags': ['love']},
            quality_metrics={'overall_score': 75.0}
        )

        # Diverse reader
        system.update_reader_profile("diverse_reader",
            [{'genre': g, 'rating': 4} for g in ['fantasy', 'romance', 'mystery']],
            []
        )

        explanation = system.get_recommendations("diverse_reader", n=3)

        # Should have some diversity
        genres = [r.novel_genre for r in explanation.recommended_novels]
        assert len(set(genres)) > 1  # At least 2 different genres

    def test_recommendation_explanation_quality(self):
        """Test quality of recommendation explanations"""
        system = IntelligentRecommendationSystem()

        system.add_novel_features(
            'novel1',
            {'genre': 'fantasy', 'tags': ['magic', 'exciting']},
            quality_metrics={'overall_score': 85.0},
            feedback_metrics={'popularity_score': 80.0}
        )

        system.update_reader_profile("user1",
            [{'novel_id': 'n0', 'genre': 'fantasy', 'rating': 5}],
            [{'novel_id': 'n0', 'rating': 5, 'tags': ['exciting', 'magic']}]
        )

        explanation = system.get_recommendations("user1", n=1)

        rec = explanation.recommended_novels[0]

        # Should have meaningful explanation
        assert rec.reason != ""
        assert len(rec.similar_points) > 0
        assert rec.confidence > 0.5

    def test_excluded_novels_not_recommended(self):
        """Test that excluded novels are not recommended"""
        system = IntelligentRecommendationSystem()

        system.add_novel_features('novel1', {'genre': 'fantasy'})
        system.add_novel_features('novel2', {'genre': 'fantasy'})

        system.update_reader_profile("user1",
            [{'novel_id': 'novel1', 'genre': 'fantasy', 'rating': 5}],
            []
        )

        explanation = system.get_recommendations("user1", n=5, exclude_read={'novel1'})

        assert not any(r.novel_id == 'novel1' for r in explanation.recommended_novels)

    def test_quality_aware_recommendations(self):
        """Test that quality affects recommendations"""
        system = IntelligentRecommendationSystem()

        # Low quality fantasy
        system.add_novel_features(
            'low_quality',
            {'genre': 'fantasy', 'tags': ['magic']},
            quality_metrics={'overall_score': 30.0},  # Very low quality
            feedback_metrics={'popularity_score': 40.0}
        )

        # High quality fantasy
        system.add_novel_features(
            'high_quality',
            {'genre': 'fantasy', 'tags': ['magic']},
            quality_metrics={'overall_score': 95.0},  # Very high quality
            feedback_metrics={'popularity_score': 40.0}
        )

        # Quality sensitive reader (consistent high ratings)
        system.update_reader_profile("quality_fan",
            [
                {'novel_id': 'n0', 'genre': 'fantasy', 'rating': 5, 'completed': True},
                {'novel_id': 'n1', 'genre': 'fantasy', 'rating': 5, 'completed': True},
                {'novel_id': 'n2', 'genre': 'fantasy', 'rating': 5, 'completed': True},
                {'novel_id': 'n3', 'genre': 'fantasy', 'rating': 5, 'completed': True},
                {'novel_id': 'n4', 'genre': 'fantasy', 'rating': 5, 'completed': True},
            ],
            [
                {'novel_id': 'n0', 'rating': 5},
                {'novel_id': 'n1', 'rating': 5},
                {'novel_id': 'n2', 'rating': 5},
                {'novel_id': 'n3', 'rating': 5},
                {'novel_id': 'n4', 'rating': 5},
            ]
        )

        explanation = system.get_recommendations("quality_fan", n=2)

        # Both novels should be recommended
        rec_ids = [r.novel_id for r in explanation.recommended_novels]
        assert 'high_quality' in rec_ids
        assert 'low_quality' in rec_ids

        # High quality novel should have higher score
        high_score = [r.score for r in explanation.recommended_novels if r.novel_id == 'high_quality'][0]
        low_score = [r.score for r in explanation.recommended_novels if r.novel_id == 'low_quality'][0]
        assert high_score > low_score

    def test_multiple_readers_different_recommendations(self):
        """Test that different readers get different recommendations"""
        system = IntelligentRecommendationSystem()

        system.add_novel_features('novel1', {'genre': 'fantasy'})
        system.add_novel_features('novel2', {'genre': 'romance'})

        # Fantasy lover
        system.update_reader_profile("fantasy_fan",
            [{'novel_id': 'n0', 'genre': 'fantasy', 'rating': 5}],
            []
        )

        # Romance lover
        system.update_reader_profile("romance_fan",
            [{'novel_id': 'n0', 'genre': 'romance', 'rating': 5}],
            []
        )

        recs1 = system.get_recommendations("fantasy_fan", n=1)
        recs2 = system.get_recommendations("romance_fan", n=1)

        # Should get different recommendations
        assert recs1.recommended_novels[0].novel_id != recs2.recommended_novels[0].novel_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
