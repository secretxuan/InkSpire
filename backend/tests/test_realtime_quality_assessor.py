"""Tests for Real-time Quality Assessor Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.realtime_quality_assessor import (
    RealTimeQualityAssessor,
    QualityMetrics
)


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    return session


@pytest.fixture
def assessor(db_session):
    """Create RealTimeQualityAssessor instance"""
    return RealTimeQualityAssessor(db_session)


class TestQualityMetrics:
    """Test QualityMetrics dataclass"""

    def test_create_quality_metrics(self):
        """Test creating quality metrics"""
        metrics = QualityMetrics(
            overall_score=0.75
        )

        assert metrics.overall_score == 0.75
        assert metrics.coherence == 0.0
        assert metrics.issues == []
        assert metrics.suggestions == []

    def test_create_quality_metrics_with_all_fields(self):
        """Test creating quality metrics with all fields"""
        metrics = QualityMetrics(
            overall_score=0.8,
            coherence=0.75,
            creativity=0.85,
            fluency=0.9,
            vocabulary=0.7,
            engagement=0.8,
            sentence_count=10,
            word_count=500
        )

        assert metrics.overall_score == 0.8
        assert metrics.sentence_count == 10


class TestRealTimeQualityAssessor:
    """Test RealTimeQualityAssessor class"""

    def test_init(self, db_session):
        """Test initialization"""
        assessor = RealTimeQualityAssessor(db_session)
        assert assessor.db == db_session
        assert len(assessor.baseline_scores) == 5

    @pytest.mark.asyncio
    async def test_assess_prompt_quality_good_prompt(self, assessor):
        """Test assessing good quality prompt"""
        prompt = "生成玄幻小说第5章，字数3000字，主角突破筑基期，需要详细描写修炼过程。"
        metrics = await assessor.assess_prompt_quality(prompt, genre="xianxia", chapter_number=5)

        assert metrics.overall_score >= 0.6
        assert isinstance(metrics.issues, list)

    @pytest.mark.asyncio
    async def test_assess_prompt_quality_poor_prompt(self, assessor):
        """Test assessing poor quality prompt"""
        prompt = "写一些内容"
        metrics = await assessor.assess_prompt_quality(prompt, genre="fantasy", chapter_number=1)

        assert metrics.overall_score < 0.6
        assert len(metrics.suggestions) > 0
        assert len(metrics.issues) > 0

    @pytest.mark.asyncio
    async def test_assess_streaming_content_good_chunk(self, assessor):
        """Test assessing good streaming content chunk"""
        chunk = "因此，主角决定继续前行。接着，他来到了一座古老的城市。首先，他需要找到客栈。"
        metrics = await assessor.assess_streaming_content(
            content_chunk=chunk,
            chunk_index=0,
            total_chunks=5
        )

        assert metrics.overall_score >= 0.6

    @pytest.mark.asyncio
    async def test_assess_streaming_content_poor_chunk(self, assessor):
        """Test assessing poor streaming content chunk"""
        chunk = "测试测试测试测试。测试测试。"
        metrics = await assessor.assess_streaming_content(
            content_chunk=chunk,
            chunk_index=0,
            total_chunks=5
        )

        assert metrics.overall_score < 0.6
        assert len(metrics.issues) > 0

    @pytest.mark.asyncio
    async def test_assess_final_content_comprehensive(self, assessor):
        """Test comprehensive final content assessment"""
        content = """
        主角心中一动，这或许是个机会。他若有所思地看着远方，仿佛在思考着什么。
        刹那间，他恍然大悟。因此，他毅然决定踏上这条充满未知的道路。
        首先，他需要准备足够的物资。然后，他还要找一位可靠的同伴。
        最后，他相信自己一定能够成功。
        """

        metrics = await assessor.assess_final_content(
            content=content,
            genre="fantasy",
            chapter_number=10
        )

        assert 0.0 <= metrics.overall_score <= 1.0
        assert metrics.word_count > 0
        assert metrics.sentence_count > 0

    @pytest.mark.asyncio
    async def test_assess_final_content_low_quality(self, assessor):
        """Test assessment of low quality content"""
        # Use extremely repetitive content to ensure low score
        content = "测。测。测。测。测。测。测。测。测。测。"

        metrics = await assessor.assess_final_content(
            content=content,
            genre="fantasy",
            chapter_number=1
        )

        # Should score lower due to extreme repetition and lack of coherence markers
        assert metrics.overall_score < 0.7
        assert len(metrics.issues) > 0 or len(metrics.suggestions) > 0

    @pytest.mark.asyncio
    async def test_should_regenerate_below_threshold(self, assessor):
        """Test regeneration decision for low quality"""
        metrics = QualityMetrics(overall_score=0.4)

        should_regenerate = await assessor.should_regenerate(metrics, threshold=0.6)

        assert should_regenerate is True

    @pytest.mark.asyncio
    async def test_should_regenerate_above_threshold(self, assessor):
        """Test regeneration decision for good quality"""
        metrics = QualityMetrics(overall_score=0.8)

        should_regenerate = await assessor.should_regenerate(metrics, threshold=0.6)

        assert should_regenerate is False

    @pytest.mark.asyncio
    async def test_get_quality_trend(self, assessor):
        """Test getting quality trend"""
        trend = await assessor.get_quality_trend(novel_id=1, recent_chapters=10)

        assert "novel_id" in trend
        assert "trend" in trend
        assert trend["novel_id"] == 1

    def test_assess_prompt_clarity(self, assessor):
        """Test prompt clarity assessment"""
        # Use vague phrases that trigger the detection
        prompt = "写一些内容"
        result = assessor._assess_prompt_clarity(prompt)

        assert "score" in result
        assert len(result["suggestions"]) > 0
        assert result["score"] < 1.0
        assert any("一些" in s for s in result["suggestions"])

    def test_assess_prompt_clarity_good(self, assessor):
        """Test prompt clarity with good prompt"""
        prompt = "生成玄幻小说第10章，字数5000字，描写主角突破元婴期的详细过程"
        result = assessor._assess_prompt_clarity(prompt)

        assert result["score"] > 0.7

    def test_assess_prompt_specificity_xianxia(self, assessor):
        """Test prompt specificity for xianxia genre"""
        # Use a prompt completely lacking xianxia elements
        prompt = "写个故事"
        result = assessor._assess_prompt_specificity(prompt, "xianxia")

        assert result["score"] < 0.7
        assert len(result["suggestions"]) > 0
        assert any("xianxia" in s or "题材" in s for s in result["suggestions"])

    def test_assess_prompt_completeness_first_chapter(self, assessor):
        """Test prompt completeness for first chapter"""
        prompt = "写第一章"
        result = assessor._assess_prompt_completeness(prompt, chapter_number=1)

        # First chapter doesn't need context
        assert result["score"] > 0.7

    def test_assess_prompt_completeness_later_chapter(self, assessor):
        """Test prompt completeness for later chapters"""
        prompt = "写第十章"
        result = assessor._assess_prompt_completeness(prompt, chapter_number=10)

        assert result["score"] < 0.8
        assert any("前文" in s for s in result["suggestions"])

    @pytest.mark.asyncio
    async def test_assess_coherence_high(self, assessor):
        """Test coherence assessment for coherent content"""
        content = "首先，主角准备出发。然后，他遇到了朋友。最后，他们一起到达目的地。"

        score = await assessor._assess_coherence(content)

        assert score >= 0.7

    @pytest.mark.asyncio
    async def test_assess_coherence_low(self, assessor):
        """Test coherence assessment for incoherent content"""
        content = "主角做了这个。主角做了那个。主角又做了其他。"

        score = await assessor._assess_coherence(content)

        assert score < 0.6

    @pytest.mark.asyncio
    async def test_assess_creativity_high(self, assessor):
        """Test creativity assessment for creative content"""
        content = """
        他仿佛置身于星空之中，思绪如流星般划过。刹那间，他心中若有所思，
        暗自下定决心要踏上这条道路。
        """

        score = await assessor._assess_creativity(content, "fantasy")

        assert score >= 0.7

    @pytest.mark.asyncio
    async def test_assess_creativity_low(self, assessor):
        """Test creativity assessment for uncreative content"""
        content = "这是主角。这是配角。这是背景。"

        score = await assessor._assess_creativity(content, "romance")

        assert score < 0.7

    @pytest.mark.asyncio
    async def test_assess_fluency_high(self, assessor):
        """Test fluency assessment for fluent content"""
        content = "他心头一跳，不由得感到一丝紧张。猛然间，他恍然大悟，原来如此。"

        score = await assessor._assess_fluency(content)

        assert score >= 0.8

    @pytest.mark.asyncio
    async def test_assess_vocabulary_richness_high(self, assessor):
        """Test vocabulary richness for diverse vocabulary"""
        # Use longer words to ensure high score despite avg_word_len multiplier
        content = "美丽宏大壮丽绚烂优秀卓越杰出崇高神圣"

        score = await assessor._assess_vocabulary_richness(content)

        # Should score high with all unique words
        assert score >= 0.8

    @pytest.mark.asyncio
    async def test_assess_vocabulary_richness_low(self, assessor):
        """Test vocabulary richness for repetitive content"""
        content = "测试 测试 测试 测试 测试"

        score = await assessor._assess_vocabulary_richness(content)

        assert score < 0.3

    @pytest.mark.asyncio
    async def test_assess_engagement_potential_high(self, assessor):
        """Test engagement potential for engaging content"""
        content = """
        突然，一道黑影闪过。他心中一惊，这是怎么回事？
        "谁？"他大声喝道。
        一阵激烈的打斗后，他成功击败了敌人。
        """

        score = await assessor._assess_engagement_potential(content, "fantasy")

        assert score >= 0.7

    @pytest.mark.asyncio
    async def test_assess_engagement_potential_low(self, assessor):
        """Test engagement potential for boring content"""
        content = "这是背景介绍。这是角色介绍。这是情节发展。"

        score = await assessor._assess_engagement_potential(content, "romance")

        assert score < 0.7

    def test_get_coherence_issues(self, assessor):
        """Test getting coherence issues"""
        content = "这是。然后。这是。"
        score = 0.4

        issues = assessor._get_coherence_issues(content, score)

        assert len(issues) > 0

    def test_get_creativity_issues(self, assessor):
        """Test getting creativity issues"""
        content = "测试。测试。"
        score = 0.3

        issues = assessor._get_creativity_issues(content, score)

        assert len(issues) > 0

    def test_get_fluency_issues(self, assessor):
        """Test getting fluency issues"""
        content = "机械。内容。"
        score = 0.4

        issues = assessor._get_fluency_issues(content, score)

        assert len(issues) > 0

    def test_get_vocabulary_issues(self, assessor):
        """Test getting vocabulary issues"""
        content = "重复。重复。重复。"
        score = 0.3

        issues = assessor._get_vocabulary_issues(content, score)

        assert len(issues) > 0

    @pytest.mark.asyncio
    async def test_generate_improvement_suggestions(self, assessor):
        """Test improvement suggestions generation"""
        metrics = QualityMetrics(
            overall_score=0.5,
            coherence=0.5,
            creativity=0.5,
            fluency=0.5,
            vocabulary=0.5,
            engagement=0.5
        )

        suggestions = await assessor._generate_improvement_suggestions(metrics, "fantasy")

        assert len(suggestions) > 0
        assert all(isinstance(s, str) for s in suggestions)

    @pytest.mark.asyncio
    async def test_assess_streaming_content_empty_chunk(self, assessor):
        """Test assessment of empty content chunk"""
        chunk = ""
        metrics = await assessor.assess_streaming_content(
            content_chunk=chunk,
            chunk_index=0,
            total_chunks=5
        )

        assert metrics.word_count == 0
        # Empty string split by regex returns 1 element (the empty string itself)
        assert metrics.sentence_count == 1
        # Empty content gets penalized for lack of coherence markers and punctuation
        assert metrics.overall_score < 0.5
        assert len(metrics.issues) > 0
