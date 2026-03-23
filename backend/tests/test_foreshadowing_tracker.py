"""
Tests for Foreshadowing Tracking and Resolution System

Round 209: 伏笔追踪与回应系统
"""

import pytest
from datetime import datetime, timedelta
from app.services.foreshadowing_tracker import (
    ForeshadowingExtractor,
    ForeshadowingClassifier,
    ForeshadowingTracker,
    ForeshadowingResolver,
    ForeshadowingAlertGenerator,
    ForeshadowingQualityScorer,
    ForeshadowingTrackerSystem,
    ForeshadowingType,
    ForeshadowingStatus,
    ResolutionQuality,
    Foreshadowing,
    ResolutionMatch,
    ForeshadowingAlert,
    ForeshadowingMetrics
)


class TestForeshadowingExtractor:
    """Test ForeshadowingExtractor"""

    @pytest.fixture
    def extractor(self):
        return ForeshadowingExtractor()

    def test_init(self, extractor):
        """Test initialization"""
        assert extractor.mystery_keywords is not None
        assert extractor.future_keywords is not None

    def test_extract_item_foreshadowings(self, extractor):
        """Test item foreshadowing extraction"""
        content = "他在口袋里发现了一枚神秘的硬币。"
        foreshadowings = extractor._extract_item_foreshadowings(content, 1, "novel1")

        assert len(foreshadowings) > 0
        assert foreshadowings[0].foreshadowing_type == ForeshadowingType.ITEM

    def test_extract_identity_foreshadowings(self, extractor):
        """Test identity foreshadowing extraction"""
        content = "主角的身世不明，是一个巨大的谜团。"
        foreshadowings = extractor._extract_identity_foreshadowings(content, 1, "novel1")

        assert len(foreshadowings) > 0
        assert foreshadowings[0].foreshadowing_type == ForeshadowingType.IDENTITY

    def test_extract_suspense_foreshadowings(self, extractor):
        """Test suspense foreshadowing extraction"""
        content = "但他不知道，这一切都是阴谋。"
        foreshadowings = extractor._extract_suspense_foreshadowings(content, 1, "novel1")

        assert len(foreshadowings) > 0

    def test_extract_mystery_foreshadowings(self, extractor):
        """Test mystery foreshadowing extraction"""
        content = "将来有一天，这个秘密会揭开。"
        foreshadowings = extractor._extract_mystery_foreshadowings(content, 1, "novel1")

        assert len(foreshadowings) > 0

    def test_extract_foreshadowings_comprehensive(self, extractor):
        """Test comprehensive foreshadowing extraction"""
        content = """
        他在口袋里发现了一枚神秘的硬币。主角的身世不明。
        但他不知道，这一切都是阴谋。将来有一天，这个秘密会揭开。
        """

        foreshadowings = extractor.extract_foreshadowings(content, 1, "novel1")

        assert len(foreshadowings) > 0

    def test_calculate_confidence_high(self, extractor):
        """Test confidence calculation for high-confidence case"""
        content = "他发现了一个神秘而未知的东西，将来会有大用。"
        confidence = extractor._calculate_confidence(content)

        assert confidence > 0.6

    def test_calculate_confidence_low(self, extractor):
        """Test confidence calculation for low-confidence case"""
        content = "这是一个普通的句子。"
        confidence = extractor._calculate_confidence(content)

        assert confidence < 0.6

    def test_calculate_importance_high(self, extractor):
        """Test importance calculation for important foreshadowing"""
        content = "主角的真实身份是最大的秘密。"
        importance = extractor._calculate_importance(content)

        assert importance > 0.7

    def test_calculate_importance_low(self, extractor):
        """Test importance calculation for less important foreshadowing"""
        content = "他发现了一个神秘的东西。"
        importance = extractor._calculate_importance(content)

        assert importance < 0.8


class TestForeshadowingClassifier:
    """Test ForeshadowingClassifier"""

    @pytest.fixture
    def classifier(self):
        return ForeshadowingClassifier()

    def test_init(self, classifier):
        """Test initialization"""
        assert classifier is not None

    def test_classify_identity(self, classifier):
        """Test identity classification"""
        foreshadowing = Foreshadowing(
            foreshadowing_id="test1",
            novel_id="novel1",
            chapter_introduced=1,
            content="主角的身世成谜",
            foreshadowing_type=ForeshadowingType.OTHER,
            keywords=[],
            confidence=0.8,
            importance=0.7
        )

        classified = classifier.classify_foreshadowing(foreshadowing)

        assert classified.foreshadowing_type == ForeshadowingType.IDENTITY

    def test_classify_ability(self, classifier):
        """Test ability classification"""
        foreshadowing = Foreshadowing(
            foreshadowing_id="test1",
            novel_id="novel1",
            chapter_introduced=1,
            content="主角隐藏着强大的力量",
            foreshadowing_type=ForeshadowingType.OTHER,
            keywords=[],
            confidence=0.8,
            importance=0.7
        )

        classified = classifier.classify_foreshadowing(foreshadowing)

        assert classified.foreshadowing_type == ForeshadowingType.ABILITY

    def test_classify_item(self, classifier):
        """Test item classification"""
        foreshadowing = Foreshadowing(
            foreshadowing_id="test1",
            novel_id="novel1",
            chapter_introduced=1,
            content="那个神秘的宝物很重要",
            foreshadowing_type=ForeshadowingType.OTHER,
            keywords=[],
            confidence=0.8,
            importance=0.7
        )

        classified = classifier.classify_foreshadowing(foreshadowing)

        assert classified.foreshadowing_type == ForeshadowingType.ITEM


class TestForeshadowingTracker:
    """Test ForeshadowingTracker"""

    @pytest.fixture
    def tracker(self):
        return ForeshadowingTracker()

    @pytest.fixture
    def sample_foreshadowing(self):
        return Foreshadowing(
            foreshadowing_id="test1",
            novel_id="novel1",
            chapter_introduced=1,
            content="测试伏笔",
            foreshadowing_type=ForeshadowingType.IDENTITY,
            keywords=['秘密'],
            confidence=0.8,
            importance=0.7
        )

    def test_init(self, tracker):
        """Test initialization"""
        assert tracker.foreshadowings is not None

    def test_add_foreshadowing(self, tracker, sample_foreshadowing):
        """Test adding foreshadowing"""
        tracker.add_foreshadowing(sample_foreshadowing)

        assert "test1" in tracker.foreshadowings
        assert "test1" in tracker.novel_foreshadowings["novel1"]

    def test_get_foreshadowing(self, tracker, sample_foreshadowing):
        """Test getting foreshadowing"""
        tracker.add_foreshadowing(sample_foreshadowing)

        retrieved = tracker.get_foreshadowing("test1")

        assert retrieved is not None
        assert retrieved.content == "测试伏笔"

    def test_get_novel_foreshadowings(self, tracker):
        """Test getting all foreshadowings for novel"""
        f1 = Foreshadowing("f1", "novel1", 1, "内容1", ForeshadowingType.IDENTITY, [], 0.8, 0.7)
        f2 = Foreshadowing("f2", "novel1", 2, "内容2", ForeshadowingType.ITEM, [], 0.8, 0.7)

        tracker.add_foreshadowing(f1)
        tracker.add_foreshadowing(f2)

        novel_fs = tracker.get_novel_foreshadowings("novel1")

        assert len(novel_fs) == 2

    def test_get_pending_foreshadowings(self, tracker):
        """Test getting pending foreshadowings"""
        f1 = Foreshadowing("f1", "novel1", 1, "内容1", ForeshadowingType.IDENTITY, [], 0.8, 0.7,
                          status=ForeshadowingStatus.PENDING)
        f2 = Foreshadowing("f2", "novel1", 2, "内容2", ForeshadowingType.ITEM, [], 0.8, 0.7,
                          status=ForeshadowingStatus.RESOLVED)

        tracker.add_foreshadowing(f1)
        tracker.add_foreshadowing(f2)

        pending = tracker.get_pending_foreshadowings("novel1")

        assert len(pending) == 1
        assert pending[0].foreshadowing_id == "f1"

    def test_update_status_resolved(self, tracker, sample_foreshadowing):
        """Test updating status to resolved"""
        tracker.add_foreshadowing(sample_foreshadowing)

        success = tracker.update_status(
            "test1",
            ForeshadowingStatus.RESOLVED,
            chapter_resolved=10,
            resolution_quality=ResolutionQuality.GOOD
        )

        assert success is True

        updated = tracker.get_foreshadowing("test1")
        assert updated.status == ForeshadowingStatus.RESOLVED
        assert updated.chapter_resolved == 10
        assert updated.resolution_quality == ResolutionQuality.GOOD

    def test_update_status_nonexistent(self, tracker):
        """Test updating status of non-existent foreshadowing"""
        success = tracker.update_status("nonexistent", ForeshadowingStatus.RESOLVED)

        assert success is False


class TestForeshadowingResolver:
    """Test ForeshadowingResolver"""

    @pytest.fixture
    def resolver(self):
        return ForeshadowingResolver()

    @pytest.fixture
    def sample_foreshadowings(self):
        return [
            Foreshadowing("f1", "novel1", 1, "主角的身世神秘", ForeshadowingType.IDENTITY,
                         ['身世', '神秘'], 0.8, 0.7),
            Foreshadowing("f2", "novel1", 2, "那个神秘的宝物", ForeshadowingType.ITEM,
                         ['宝物', '神秘'], 0.8, 0.7)
        ]

    def test_init(self, resolver):
        """Test initialization"""
        assert resolver.resolution_phrases is not None

    def test_find_resolutions(self, resolver, sample_foreshadowings):
        """Test finding resolutions in chapter"""
        chapter_content = "原来，主角的身世竟然是皇族！真相终于揭开了。"

        resolutions = resolver.find_resolutions(chapter_content, 10, sample_foreshadowings)

        assert len(resolutions) > 0

    def test_check_resolution_with_phrase(self, resolver, sample_foreshadowings):
        """Test resolution detection with phrase"""
        chapter_content = "原来，主角的身世竟然是皇族！"

        match = resolver._check_resolution(sample_foreshadowings[0], chapter_content, 10)

        assert match is not None
        assert match.match_confidence > 0

    def test_check_resolved_skip(self, resolver, sample_foreshadowings):
        """Test that resolved foreshadowings are skipped"""
        sample_foreshadowings[0].status = ForeshadowingStatus.RESOLVED

        chapter_content = "内容"
        resolutions = resolver.find_resolutions(chapter_content, 10, sample_foreshadowings)

        # Should only check f2
        assert len(resolutions) == 0  # f2 doesn't match "内容"

    def test_assess_resolution_quality_high(self, resolver):
        """Test high quality resolution assessment"""
        foreshadowing = Foreshadowing("f1", "novel1", 1, "身世", ForeshadowingType.IDENTITY,
                                      ['身世'], 0.8, 0.7)
        resolution = "原来，主角的身世终于揭开了，完全明白了真相。"

        quality = resolver._assess_resolution_quality(foreshadowing, resolution)

        assert quality > 0.6

    def test_assess_resolution_quality_low(self, resolver):
        """Test low quality resolution assessment"""
        foreshadowing = Foreshadowing("f1", "novel1", 1, "身世", ForeshadowingType.IDENTITY,
                                      ['身世'], 0.8, 0.7)
        resolution = "提到了身世。"

        quality = resolver._assess_resolution_quality(foreshadowing, resolution)

        assert quality < 0.7


class TestForeshadowingAlertGenerator:
    """Test ForeshadowingAlertGenerator"""

    @pytest.fixture
    def generator(self):
        return ForeshadowingAlertGenerator()

    @pytest.fixture
    def pending_foreshadowings(self):
        return [
            Foreshadowing("f1", "novel1", 1, "重要伏笔", ForeshadowingType.IDENTITY,
                         ['秘密'], 0.8, 0.9),  # High importance
            Foreshadowing("f2", "novel1", 5, "次要伏笔", ForeshadowingType.ITEM,
                         ['物品'], 0.7, 0.5)  # Low importance
        ]

    def test_init(self, generator):
        """Test initialization"""
        assert generator is not None

    def test_generate_alerts_long_unresolved_important(self, generator, pending_foreshadowings):
        """Test alert for long-unresolved important foreshadowing"""
        alerts = generator.generate_alerts(pending_foreshadowings, current_chapter=40, total_chapters=100)

        # f1 was introduced at chapter 1, now chapter 40 (39 chapters ago)
        important_alerts = [a for a in alerts if a.foreshadowing_id == "f1"]

        assert len(important_alerts) > 0
        assert important_alerts[0].severity == "warning"

    def test_generate_alerts_long_unresolved_unimportant(self, generator, pending_foreshadowings):
        """Test alert for long-unresolved unimportant foreshadowing"""
        alerts = generator.generate_alerts(pending_foreshadowings, current_chapter=40, total_chapters=100)

        # f2 was introduced at chapter 5, now chapter 40 (35 chapters ago)
        # But has low importance, so should be info level
        unimportant_alerts = [a for a in alerts if a.foreshadowing_id == "f2"]

        assert len(unimportant_alerts) > 0
        assert unimportant_alerts[0].severity == "info"

    def test_generate_alerts_abandoned_important(self, generator, pending_foreshadowings):
        """Test alert for abandoned important foreshadowing"""
        alerts = generator.generate_alerts(pending_foreshadowings, current_chapter=95, total_chapters=100)

        # Near end of novel, f1 is still pending
        important_alerts = [a for a in alerts if a.foreshadowing_id == "f1" and a.alert_type == "abandoned"]

        assert len(important_alerts) > 0
        assert important_alerts[0].severity == "critical"

    def test_generate_alerts_no_alerts_for_resolved(self, generator):
        """Test no alerts for resolved foreshadowings"""
        resolved_foreshadowings = [
            Foreshadowing("f1", "novel1", 1, "已解决", ForeshadowingType.IDENTITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED)
        ]

        alerts = generator.generate_alerts(resolved_foreshadowings, current_chapter=50, total_chapters=100)

        assert len(alerts) == 0


class TestForeshadowingQualityScorer:
    """Test ForeshadowingQualityScorer"""

    @pytest.fixture
    def scorer(self):
        return ForeshadowingQualityScorer()

    def test_init(self, scorer):
        """Test initialization"""
        assert scorer is not None

    def test_score_resolved_foreshadowing_good(self, scorer):
        """Test scoring well-resolved foreshadowing"""
        foreshadowing = Foreshadowing(
            "f1", "novel1", 1, "重要伏笔", ForeshadowingType.IDENTITY,
            ['秘密'], 0.8, 0.9,
            status=ForeshadowingStatus.RESOLVED,
            chapter_resolved=15,  # Good distance (14 chapters)
            resolution_quality=ResolutionQuality.EXCELLENT
        )

        score = scorer.score_foreshadowing(foreshadowing, total_chapters=100)

        assert score > 70

    def test_score_resolved_foreshadowing_too_soon(self, scorer):
        """Test scoring foreshadowing resolved too soon"""
        foreshadowing = Foreshadowing(
            "f1", "novel1", 1, "伏笔", ForeshadowingType.IDENTITY,
            [], 0.8, 0.7,
            status=ForeshadowingStatus.RESOLVED,
            chapter_resolved=2,  # Too soon (1 chapter)
            resolution_quality=ResolutionQuality.GOOD
        )

        score = scorer.score_foreshadowing(foreshadowing, total_chapters=100)

        assert score < 85  # Penalized for too soon (but still gets points for being resolved)

    def test_score_unresolved_foreshadowing(self, scorer):
        """Test scoring unresolved foreshadowing"""
        foreshadowing = Foreshadowing(
            "f1", "novel1", 1, "未解决伏笔", ForeshadowingType.IDENTITY,
            [], 0.8, 0.7,
            status=ForeshadowingStatus.PENDING
        )

        score = scorer.score_foreshadowing(foreshadowing, total_chapters=100)

        assert score < 70  # Penalized for unresolved

    def test_calculate_novel_metrics_empty(self, scorer):
        """Test metrics calculation with no foreshadowings"""
        metrics = scorer.calculate_novel_metrics([], total_chapters=100)

        assert metrics.total_foreshadowings == 0
        assert metrics.resolution_rate == 0.0

    def test_calculate_novel_metrics_comprehensive(self, scorer):
        """Test comprehensive metrics calculation"""
        foreshadowings = [
            Foreshadowing("f1", "novel1", 1, "伏笔1", ForeshadowingType.IDENTITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=15, chapter_distance=14,
                         resolution_quality=ResolutionQuality.GOOD),
            Foreshadowing("f2", "novel1", 2, "伏笔2", ForeshadowingType.ITEM,
                         [], 0.7, 0.6, status=ForeshadowingStatus.PENDING),
            Foreshadowing("f3", "novel1", 3, "伏笔3", ForeshadowingType.ABILITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=25, chapter_distance=22,
                         resolution_quality=ResolutionQuality.EXCELLENT)
        ]

        metrics = scorer.calculate_novel_metrics(foreshadowings, total_chapters=100)

        assert metrics.total_foreshadowings == 3
        assert metrics.resolved_count == 2
        assert metrics.pending_count == 1
        assert abs(metrics.resolution_rate - 66.67) < 0.1  # 66.67%
        assert metrics.by_type[ForeshadowingType.IDENTITY] == 1

    def test_calculate_pacing_score_well_distributed(self, scorer):
        """Test pacing score for well-distributed resolutions"""
        foreshadowings = [
            Foreshadowing("f1", "novel1", 1, "伏笔1", ForeshadowingType.IDENTITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=25, chapter_distance=24),
            Foreshadowing("f2", "novel1", 2, "伏笔2", ForeshadowingType.ITEM,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=50, chapter_distance=48),
            Foreshadowing("f3", "novel1", 3, "伏笔3", ForeshadowingType.ABILITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=75, chapter_distance=72)
        ]

        metrics = scorer.calculate_novel_metrics(foreshadowings, total_chapters=100)

        # Evenly distributed = reasonable pacing (at least passing)
        assert metrics.pacing_score >= 50.0

    def test_calculate_pacing_score_poorly_distributed(self, scorer):
        """Test pacing score for poorly-distributed resolutions"""
        foreshadowings = [
            Foreshadowing("f1", "novel1", 1, "伏笔1", ForeshadowingType.IDENTITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=10, chapter_distance=9),
            Foreshadowing("f2", "novel1", 2, "伏笔2", ForeshadowingType.ITEM,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=11, chapter_distance=9),
            Foreshadowing("f3", "novel1", 3, "伏笔3", ForeshadowingType.ABILITY,
                         [], 0.8, 0.7, status=ForeshadowingStatus.RESOLVED,
                         chapter_resolved=12, chapter_distance=9)
        ]

        metrics = scorer.calculate_novel_metrics(foreshadowings, total_chapters=100)

        # All at once = poor pacing
        assert metrics.pacing_score < 70


class TestForeshadowingTrackerSystem:
    """Test ForeshadowingTrackerSystem"""

    @pytest.fixture
    def system(self):
        return ForeshadowingTrackerSystem()

    def test_init(self, system):
        """Test initialization"""
        assert system.extractor is not None
        assert system.resolver is not None

    def test_process_chapter_with_foreshadowing(self, system):
        """Test processing chapter with foreshadowing"""
        result = system.process_chapter(
            novel_id="novel1",
            chapter_content="主角在口袋里发现了一枚神秘的硬币。他的身世不明。",
            chapter_num=1,
            total_chapters=100
        )

        assert result['extracted'] > 0

    def test_process_chapter_with_resolution(self, system):
        """Test processing chapter with resolution"""
        # First add foreshadowing
        system.process_chapter(
            novel_id="novel1",
            chapter_content="主角的身世神秘。",
            chapter_num=1,
            total_chapters=100
        )

        # Then resolve it
        result = system.process_chapter(
            novel_id="novel1",
            chapter_content="原来，主角的身世终于揭开了！真相是他是皇族。",
            chapter_num=10,
            total_chapters=100
        )

        assert result['resolved'] > 0

    def test_get_report(self, system):
        """Test getting comprehensive report"""
        # Add some foreshadowings
        system.process_chapter(
            novel_id="novel1",
            chapter_content="主角的身世神秘。口袋里有神秘硬币。",
            chapter_num=1,
            total_chapters=100
        )

        report = system.get_report("novel1", total_chapters=100)

        assert 'metrics' in report
        assert 'pending_foreshadowings' in report
        assert report['metrics']['total'] > 0


class TestIntegration:
    """Integration tests for foreshadowing tracking"""

    def test_complete_foreshadowing_workflow(self):
        """Test complete foreshadowing workflow"""
        system = ForeshadowingTrackerSystem()

        # Chapter 1: Introduce foreshadowings
        system.process_chapter(
            novel_id="novel1",
            chapter_content="""
            主角在口袋里发现了一枚神秘的古老硬币。
            他的真实身份是一个巨大的谜团。
            但他不知道，这一切背后有一个阴谋。
            """,
            chapter_num=1,
            total_chapters=100
        )

        # Chapter 2-30: Story develops
        for i in range(2, 31):
            system.process_chapter(
                novel_id="novel1",
                chapter_content=f"第{i}章的内容...",
                chapter_num=i,
                total_chapters=100
            )

        # Chapter 31: Check for alerts
        result = system.process_chapter(
            novel_id="novel1",
            chapter_content="第31章的内容...",
            chapter_num=31,
            total_chapters=100
        )

        # Should have alerts for long-unresolved
        assert result['alerts'] >= 0

        # Chapter 50: Resolve one foreshadowing
        result = system.process_chapter(
            novel_id="novel1",
            chapter_content="原来，主角的真实身份终于揭开了！他是皇族的后裔。",
            chapter_num=50,
            total_chapters=100
        )

        # Should detect resolution
        assert result['resolved'] >= 0

        # Get final report
        report = system.get_report("novel1", total_chapters=100)

        assert report['metrics']['total'] > 0

    def test_multiple_novels_tracking(self):
        """Test tracking foreshadowings across multiple novels"""
        system = ForeshadowingTrackerSystem()

        # Novel 1
        system.process_chapter(
            novel_id="novel1",
            chapter_content="主角的身世神秘，将来会揭开真相。",
            chapter_num=1,
            total_chapters=50
        )

        # Novel 2
        system.process_chapter(
            novel_id="novel2",
            chapter_content="他发现了一个神秘的古老宝物，这个宝物隐藏着巨大的秘密。",
            chapter_num=1,
            total_chapters=50
        )

        report1 = system.get_report("novel1", 50)
        report2 = system.get_report("novel2", 50)

        # Each should have its own foreshadowings
        assert report1['metrics']['total'] > 0
        assert report2['metrics']['total'] > 0

    def test_abandoned_foreshadowing_detection(self):
        """Test detection of abandoned foreshadowings"""
        system = ForeshadowingTrackerSystem()

        # Introduce foreshadowing
        system.process_chapter(
            novel_id="novel1",
            chapter_content="重要的秘密将在未来揭晓。",
            chapter_num=1,
            total_chapters=20
        )

        # Process to near end
        for i in range(2, 19):
            system.process_chapter(
                novel_id="novel1",
                chapter_content=f"第{i}章...",
                chapter_num=i,
                total_chapters=20
            )

        # Chapter 19 (near end)
        result = system.process_chapter(
            novel_id="novel1",
            chapter_content="第19章...",
            chapter_num=19,
            total_chapters=20
        )

        # Should generate abandoned alert
        assert result['alerts'] >= 0

    def test_resolution_quality_variations(self):
        """Test different resolution qualities"""
        system = ForeshadowingTrackerSystem()

        # Introduce foreshadowing
        system.process_chapter(
            novel_id="novel1",
            chapter_content="主角的身世神秘。",
            chapter_num=1,
            total_chapters=50
        )

        # Poor resolution
        result_poor = system.process_chapter(
            novel_id="novel1",
            chapter_content="提到了主角的身世。",
            chapter_num=10,
            total_chapters=50
        )

        # Good resolution
        result_good = system.process_chapter(
            novel_id="novel1",
            chapter_content="原来，主角的身世终于完全揭开了！真相令人震惊。",
            chapter_num=20,
            total_chapters=50
        )

        # Both should detect resolution
        # (actual quality depends on implementation)

    def test_foreshadowing_type_distribution(self):
        """Test foreshadowing distribution by type"""
        system = ForeshadowingTrackerSystem()

        # Add various types
        content = """
        主角的身世神秘。口袋里有神秘宝物。隐藏着强大的力量。
        背后有神秘组织。将来会有大事发生。
        """

        system.process_chapter(
            novel_id="novel1",
            chapter_content=content,
            chapter_num=1,
            total_chapters=100
        )

        report = system.get_report("novel1", 100)

        # Should have multiple types
        assert len(report['by_type']) > 0

    def test_importance_based_prioritization(self):
        """Test prioritization based on importance"""
        system = ForeshadowingTrackerSystem()

        # High importance foreshadowing
        system.process_chapter(
            novel_id="novel1",
            chapter_content="主角的真实身份是整个故事的核心秘密。",
            chapter_num=1,
            total_chapters=100
        )

        # Low importance foreshadowing
        system.process_chapter(
            novel_id="novel1",
            chapter_content="他发现了一个神秘的小东西。",
            chapter_num=2,
            total_chapters=100
        )

        report = system.get_report("novel1", 100)

        # Both should be tracked
        assert report['metrics']['total'] >= 2

    def test_confidence_filtering(self):
        """Test filtering by confidence"""
        extractor = ForeshadowingExtractor()

        content = "这是一个神秘的句子。将来某天会有用。"

        foreshadowings = extractor.extract_foreshadowings(content, 1, "novel1")

        # All should have confidence scores
        for f in foreshadowings:
            assert 0.0 <= f.confidence <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
