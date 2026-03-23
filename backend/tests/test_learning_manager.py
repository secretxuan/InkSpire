"""Tests for Learning Manager Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock, Mock
from app.services.learning_manager import LearningManager
from app.models.user_preference import EditType


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()
    session.add = MagicMock()
    return session


@pytest.fixture
def manager(db_session):
    """Create LearningManager instance"""
    return LearningManager(db_session)


class TestLearningManager:
    """Test LearningManager class"""

    def test_init(self, db_session):
        """Test initialization"""
        mgr = LearningManager(db_session)
        assert mgr.db == db_session

    def test_calculate_text_difference_identical(self, manager):
        """Test text difference calculation with identical texts"""
        diff = manager._calculate_text_difference("相同文本", "相同文本")
        assert diff == 0.0

    def test_calculate_text_difference_completely_different(self, manager):
        """Test text difference with completely different texts"""
        diff = manager._calculate_text_difference("文本一", "文本二")
        assert diff == 1.0

    def test_calculate_text_difference_partial_overlap(self, manager):
        """Test text difference with partial overlap"""
        # Use English words to ensure partial overlap
        diff = manager._calculate_text_difference("original text content here", "original modified content there")
        assert 0.0 < diff < 1.0

    def test_calculate_text_difference_empty(self, manager):
        """Test text difference with empty texts"""
        diff = manager._calculate_text_difference("", "")
        assert diff == 0.0

    @pytest.mark.asyncio
    async def test_detect_sentence_length_long(self, manager):
        """Test sentence length detection for long sentences"""
        texts = [
            "这是一个非常长的句子，包含了很多详细的描述和内容，应该被识别为长句。",
            "另一个很长的句子，同样有丰富的内容和细节描写，明显属于长句类型。"
        ]

        length = await manager._detect_sentence_length(texts)
        assert length == "long"

    @pytest.mark.asyncio
    async def test_detect_sentence_length_short(self, manager):
        """Test sentence length detection for short sentences"""
        texts = [
            "短句。", "这是短句。", "也是短句。"
        ]

        length = await manager._detect_sentence_length(texts)
        assert length == "short"

    @pytest.mark.asyncio
    async def test_detect_sentence_length_mixed(self, manager):
        """Test sentence length detection with mixed sentences"""
        texts = [
            "这是一个中等长度的句子，有一些内容。",
            "短句。",
            "这是一个很长的句子，包含了很多详细的描述和内容。"
        ]

        length = await manager._detect_sentence_length(texts)
        assert length in ["short", "medium", "long"]

    @pytest.mark.asyncio
    async def test_detect_sentence_length_empty(self, manager):
        """Test sentence length detection with empty texts"""
        length = await manager._detect_sentence_length([])
        assert length == "medium"

    @pytest.mark.asyncio
    async def test_calculate_description_density_high(self, manager):
        """Test description density calculation with high density"""
        texts = [
            "美丽地描写了壮观的景象，细腻地刻画了人物的表情。",
            "生动地展现了精致的细节，仿佛置身其中。"
        ]

        density = await manager._calculate_description_density(texts)
        assert density > 0.5

    @pytest.mark.asyncio
    async def test_calculate_description_density_low(self, manager):
        """Test description density calculation with low density"""
        texts = [
            "他做了这个",
            "然后做了那个"
        ]

        density = await manager._calculate_description_density(texts)
        assert density >= 0.0

    @pytest.mark.asyncio
    async def test_calculate_description_density_empty(self, manager):
        """Test description density with empty texts"""
        density = await manager._calculate_description_density([])
        assert density == 0.5  # Method returns 0.5 for empty texts

    @pytest.mark.asyncio
    async def test_detect_dialogue_ratio_high(self, manager):
        """Test dialogue ratio detection with high dialogue"""
        texts = [
            "\"你好，\"他说道。",
            "\"很高兴见到你，\"她回答道。"
        ]

        ratio = await manager._detect_dialogue_ratio(texts)
        assert ratio > 0.0

    @pytest.mark.asyncio
    async def test_detect_dialogue_ratio_none(self, manager):
        """Test dialogue ratio with no dialogue"""
        texts = [
            "这是叙述文本。",
            "这也是叙述文本。"
        ]

        ratio = await manager._detect_dialogue_ratio(texts)
        assert ratio == 0.0

    @pytest.mark.asyncio
    async def test_detect_dialogue_ratio_empty(self, manager):
        """Test dialogue ratio with empty texts"""
        ratio = await manager._detect_dialogue_ratio([])
        assert ratio == 0.0

    @pytest.mark.asyncio
    async def test_calculate_vocabulary_richness_high(self, manager):
        """Test vocabulary richness with diverse vocabulary"""
        texts = [
            "美丽 宏伟 壮丽 绚烂 优秀 卓越 杰出 精彩"
        ]

        richness = await manager._calculate_vocabulary_richness(texts)
        assert richness > 0.8

    @pytest.mark.asyncio
    async def test_calculate_vocabulary_richness_low(self, manager):
        """Test vocabulary richness with repetitive vocabulary"""
        texts = [
            "测试 测试 测试 测试"
        ]

        richness = await manager._calculate_vocabulary_richness(texts)
        assert richness < 0.5

    @pytest.mark.asyncio
    async def test_calculate_vocabulary_richness_empty(self, manager):
        """Test vocabulary richness with empty texts"""
        richness = await manager._calculate_vocabulary_richness([])
        assert richness == 0.5  # Method returns 0.5 for empty texts

    @pytest.mark.asyncio
    async def test_detect_pattern_in_edits_description_enhancement(self, manager):
        """Test pattern detection for description enhancement"""
        mock_edits = []
        for i in range(5):
            mock_edit = MagicMock()
            mock_edit.text_length_original = 10
            mock_edit.text_length_edited = 20
            mock_edit.edited_text = "细腻地描写了美丽的景象"
            mock_edits.append(mock_edit)

        pattern = manager._detect_pattern_in_edits(mock_edits)

        assert pattern is not None
        assert pattern["type"] == "description_enhancement"
        assert "描写" in pattern["description"]

    @pytest.mark.asyncio
    async def test_detect_pattern_in_edits_elaboration(self, manager):
        """Test pattern detection for elaboration"""
        mock_edits = []
        for i in range(5):
            mock_edit = MagicMock()
            mock_edit.text_length_original = 10
            mock_edit.text_length_edited = 30  # Significant increase
            mock_edit.edited_text = "扩展了内容"
            mock_edits.append(mock_edit)

        pattern = manager._detect_pattern_in_edits(mock_edits)

        assert pattern is not None
        assert pattern["type"] == "elaboration"

    @pytest.mark.asyncio
    async def test_detect_pattern_in_edits_insufficient_data(self, manager):
        """Test pattern detection with insufficient data"""
        mock_edits = [MagicMock()]  # Only 1 edit

        pattern = manager._detect_pattern_in_edits(mock_edits)

        assert pattern is None

    @pytest.mark.asyncio
    async def test_detect_pattern_in_edits_no_clear_pattern(self, manager):
        """Test pattern detection when no clear pattern exists"""
        mock_edits = []
        for i in range(5):
            mock_edit = MagicMock()
            mock_edit.text_length_original = 20
            mock_edit.text_length_edited = 22  # Small increase
            mock_edit.edited_text = "普通文本"
            mock_edits.append(mock_edit)

        pattern = manager._detect_pattern_in_edits(mock_edits)

        # Should not detect a pattern if neither condition is met
        assert pattern is None

    @pytest.mark.asyncio
    async def test_analyze_edit_patterns_insufficient_edits(self, manager, db_session):
        """Test edit pattern analysis with insufficient edits"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        patterns = await manager.analyze_edit_patterns(user_id=1, min_edits=5)

        assert patterns == []

    @pytest.mark.asyncio
    async def test_extract_writing_style_insufficient_edits(self, manager, db_session):
        """Test writing style extraction with insufficient edits"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        style = await manager.extract_writing_style(user_id=1, min_edits=20)

        assert style is None

    @pytest.mark.asyncio
    async def test_adapt_prompt_to_style_no_style(self, manager, db_session):
        """Test prompt adaptation when no style is available"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        base_prompt = "请生成一章内容"
        adapted = await manager.adapt_prompt_to_style(
            user_id=1,
            base_prompt=base_prompt,
            genre="fantasy"
        )

        assert adapted == base_prompt

    @pytest.mark.asyncio
    async def test_get_style_recommendations_no_style(self, manager, db_session):
        """Test style recommendations when no style is available"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        recommendations = await manager.get_style_recommendations(user_id=1, genre="fantasy")

        assert recommendations == []

    @pytest.mark.asyncio
    async def test_get_personalized_hints_no_data(self, manager, db_session):
        """Test personalized hints with no user data"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        hints = await manager.get_personalized_hints(
            user_id=1,
            chapter_number=1,
            genre="fantasy"
        )

        assert hints == []

    @pytest.mark.asyncio
    async def test_update_user_preferences_existing_user(self, manager, db_session):
        """Test updating preferences for existing user"""
        # Mock existing preferences
        mock_pref = MagicMock()
        mock_pref.preferred_description_level = "medium"

        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = mock_pref
        db_session.execute.return_value = mock_result

        preferences = {
            "preferred_description_level": "high"
        }

        result = await manager.update_user_preferences(user_id=1, preferences=preferences)

        assert result["user_id"] == 1
        assert "preferred_description_level" in result["updated_fields"]
        # Should not add since user already exists
        db_session.add.assert_not_called()

    @pytest.mark.asyncio
    async def test_build_user_profile_no_style_no_preferences(self, manager, db_session):
        """Test building user profile with no existing data"""
        # Mock no edits, no preferences
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        mock_result.scalar_one_or_none.return_value = None
        db_session.execute.return_value = mock_result

        profile = await manager.build_user_profile(user_id=1)

        assert profile["user_id"] == 1
        # Style is calculated even with no edits (returns default values)
        assert "style" in profile
        assert profile["preferences"] == {}
        assert profile["total_edits"] == 0

    @pytest.mark.asyncio
    async def test_extract_writing_style_with_edits(self, manager, db_session):
        """Test writing style extraction with sufficient edits"""
        # Create mock edits
        mock_edits = []
        for i in range(25):
            mock_edit = MagicMock()
            mock_edit.edited_text = "这是一个测试文本，包含一些内容。"
            mock_edits.append(mock_edit)

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = mock_edits
        db_session.execute.return_value = mock_result

        style = await manager.extract_writing_style(user_id=1, min_edits=20)

        assert style is not None
        assert "sentence_length" in style
        assert "description_density" in style
        assert "dialogue_ratio" in style
        assert "vocabulary_richness" in style
        assert style["sample_size"] == 25
