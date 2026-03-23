"""Tests for Character Consistency Tracker Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock
from app.services.character_consistency_tracker import (
    CharacterConsistencyTracker,
    CharacterState,
    ConsistencyIssue
)


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    session.execute = AsyncMock()
    return session


@pytest.fixture
def tracker(db_session):
    """Create CharacterConsistencyTracker instance"""
    return CharacterConsistencyTracker(db_session)


class TestCharacterState:
    """Test CharacterState dataclass"""

    def test_create_character_state(self):
        """Test creating a character state"""
        state = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            age=25,
            cultivation_level="筑基期"
        )

        assert state.character_id == 1
        assert state.character_name == "张三"
        assert state.chapter_number == 10
        assert state.age == 25
        assert state.cultivation_level == "筑基期"

    def test_character_state_with_relationships(self):
        """Test character state with relationships"""
        state = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            relationships={"李四": "师父", "王五": "徒弟"}
        )

        assert len(state.relationships) == 2
        assert state.relationships["李四"] == "师父"

    def test_character_state_with_features(self):
        """Test character state with appearance features"""
        state = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            appearance_features=["红色胎记", "高鼻梁"]
        )

        assert len(state.appearance_features) == 2
        assert "红色胎记" in state.appearance_features


class TestConsistencyIssue:
    """Test ConsistencyIssue dataclass"""

    def test_create_consistency_issue(self):
        """Test creating a consistency issue"""
        issue = ConsistencyIssue(
            issue_id="test_issue",
            issue_type="ability_change",
            severity="critical",
            character_name="张三",
            chapter_from=10,
            chapter_to=20,
            description="修为下降"
        )

        assert issue.issue_id == "test_issue"
        assert issue.severity == "critical"
        assert issue.chapter_from == 10


class TestCharacterConsistencyTracker:
    """Test CharacterConsistencyTracker class"""

    def test_init(self, db_session):
        """Test initialization"""
        tracker = CharacterConsistencyTracker(db_session)
        assert tracker.db == db_session
        assert tracker.character_history == {}
        assert tracker.issues == []

    def test_get_power_level(self, tracker):
        """Test getting power level from cultivation"""
        assert tracker._get_power_level("筑基期") == 20
        assert tracker._get_power_level("金丹期") == 30
        assert tracker._get_power_level("元婴期") == 40
        assert tracker._get_power_level("unknown") == 0
        assert tracker._get_power_level(None) == 0

    def test_extract_status_dead(self, tracker):
        """Test extracting dead status"""
        content = "张三身亡，战死沙场"
        status = tracker._extract_status(content, "张三")
        assert status == "dead"

    def test_extract_status_injured(self, tracker):
        """Test extracting injured status"""
        content = "张三重伤倒地"
        status = tracker._extract_status(content, "张三")
        assert status == "injured"

    def test_extract_status_alive(self, tracker):
        """Test extracting alive status"""
        content = "张三正在修炼"
        status = tracker._extract_status(content, "张三")
        assert status == "alive"

    def test_extract_status_not_mentioned(self, tracker):
        """Test status when character not mentioned"""
        content = "李四正在修炼"
        status = tracker._extract_status(content, "张三")
        assert status == "alive"

    def test_extract_location(self, tracker):
        """Test extracting character location"""
        content = "张三来到青云宗"
        location = tracker._extract_location(content, "张三")
        assert "青云宗" in location

    def test_extract_location_no_location(self, tracker):
        """Test extracting location when none found"""
        content = "张三正在修炼"
        location = tracker._extract_location(content, "张三")
        # Returns None when no location found
        assert location is None or "张三" not in str(location)

    def test_cultivation_hierarchy(self, tracker):
        """Test cultivation hierarchy is properly defined"""
        hierarchy = tracker.CULTIVATION_HIERARCHY
        assert hierarchy["凡人"] == 0
        assert hierarchy["炼气"] == 10
        assert hierarchy["筑基"] == 20
        assert hierarchy["金丹"] == 30
        assert hierarchy["元婴"] == 40
        assert hierarchy["化神"] == 50

    @pytest.mark.asyncio
    async def test_check_ability_consistency_downgrade(self, tracker):
        """Test detection of ability downgrade"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            cultivation_level="金丹"  # Use exact key from hierarchy
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=20,
            cultivation_level="筑基"  # Lower level
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_ability_consistency(previous, current)

        assert len(tracker.issues) == 1
        assert tracker.issues[0].issue_type == "ability_downgrade"
        assert tracker.issues[0].severity == "critical"

    @pytest.mark.asyncio
    async def test_check_ability_consistency_rapid_advancement(self, tracker):
        """Test detection of rapid advancement"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            cultivation_level="炼气"  # Level 10
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=12,  # Only 2 chapters later
            cultivation_level="金丹"  # Level 30 - big jump of 20
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_ability_consistency(previous, current)

        assert len(tracker.issues) == 1
        assert tracker.issues[0].issue_type == "rapid_advancement"
        assert tracker.issues[0].severity == "warning"

    @pytest.mark.asyncio
    async def test_check_ability_consistency_normal_progression(self, tracker):
        """Test normal progression doesn't trigger issues"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            cultivation_level="炼气"  # Level 10
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=30,  # 20 chapters later
            cultivation_level="筑基"  # Level 20 - normal progression
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_ability_consistency(previous, current)

        assert len(tracker.issues) == 0

    @pytest.mark.asyncio
    async def test_check_relationship_consistency_contradiction(self, tracker):
        """Test detection of relationship contradiction"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            relationships={"李四": "师父"}
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=20,
            relationships={"李四": "徒弟"}  # Contradiction
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_relationship_consistency(previous, current)

        assert len(tracker.issues) == 1
        assert tracker.issues[0].issue_type == "relationship_contradiction"

    @pytest.mark.asyncio
    async def test_check_location_consistency_teleportation(self, tracker):
        """Test detection of instant teleportation"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            location="青云宗"
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=11,  # Next chapter
            location="魔教总坛"  # Far away
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_location_consistency(previous, current)

        assert len(tracker.issues) == 1
        assert tracker.issues[0].issue_type == "instant_teleportation"

    @pytest.mark.asyncio
    async def test_check_location_consistency_normal_movement(self, tracker):
        """Test normal location movement"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            location="青云宗"
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=20,  # 10 chapters later
            location="魔教总坛"
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_location_consistency(previous, current)

        # Should not trigger issue with time gap
        assert len(tracker.issues) == 0

    @pytest.mark.asyncio
    async def test_check_feature_consistency_loss(self, tracker):
        """Test detection of feature loss"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            appearance_features=["红色胎记", "高鼻梁"]
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=20,
            appearance_features=["高鼻梁"]  # Lost "红色胎记"
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_feature_consistency(previous, current)

        assert len(tracker.issues) == 1
        assert tracker.issues[0].issue_type == "feature_loss"

    @pytest.mark.asyncio
    async def test_check_status_consistency_resurrection(self, tracker):
        """Test detection of resurrection without explanation"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            status="dead"
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=20,
            status="alive"
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_status_consistency(previous, current)

        assert len(tracker.issues) == 1
        assert tracker.issues[0].issue_type == "resurrection_without_explanation"

    @pytest.mark.asyncio
    async def test_check_status_consistency_normal(self, tracker):
        """Test normal status changes"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            status="alive"
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=20,
            status="injured"
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_status_consistency(previous, current)

        # Status change from alive to injured is normal
        assert len(tracker.issues) == 0

    @pytest.mark.asyncio
    async def test_generate_consistency_report(self, tracker, db_session):
        """Test generating consistency report"""
        tracker.character_history = {
            1: [CharacterState(
                character_id=1,
                character_name="张三",
                chapter_number=10
            )],
            2: [CharacterState(
                character_id=2,
                character_name="李四",
                chapter_number=10
            )]
        }

        tracker.issues = [
            ConsistencyIssue(
                issue_id="test1",
                issue_type="ability_downgrade",
                severity="critical",
                character_name="张三",
                chapter_from=10,
                chapter_to=20,
                description="Test"
            ),
            ConsistencyIssue(
                issue_id="test2",
                issue_type="feature_loss",
                severity="info",
                character_name="李四",
                chapter_from=10,
                chapter_to=20,
                description="Test"
            )
        ]

        # Mock database to return no chapters
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        report = await tracker.generate_consistency_report(novel_id=1)

        assert report["tracked_characters"] == 2
        assert report["issues"]["critical"] == 1
        assert report["issues"]["info"] == 1
        assert "张三" in report["affected_characters"]
        assert "李四" in report["affected_characters"]

    @pytest.mark.asyncio
    async def test_get_character_timeline(self, tracker):
        """Test getting character timeline"""
        tracker.character_history = {
            1: [
                CharacterState(
                    character_id=1,
                    character_name="张三",
                    chapter_number=10,
                    cultivation_level="炼气"
                ),
                CharacterState(
                    character_id=1,
                    character_name="张三",
                    chapter_number=20,
                    cultivation_level="筑基期"
                ),
                CharacterState(
                    character_id=1,
                    character_name="张三",
                    chapter_number=15,
                    cultivation_level="炼气"
                )
            ]
        }

        timeline = await tracker.get_character_timeline(character_id=1)

        assert len(timeline) == 3
        # Should be sorted by chapter
        assert timeline[0]["chapter"] == 10
        assert timeline[1]["chapter"] == 15
        assert timeline[2]["chapter"] == 20

    @pytest.mark.asyncio
    async def test_get_character_timeline_empty(self, tracker):
        """Test getting timeline for character with no history"""
        timeline = await tracker.get_character_timeline(character_id=999)

        assert timeline == []

    @pytest.mark.asyncio
    async def test_suggest_fixes_ability_downgrade(self, tracker):
        """Test fix suggestions for ability downgrade"""
        tracker.issues = [
            ConsistencyIssue(
                issue_id="test_issue",
                issue_type="ability_downgrade",
                severity="critical",
                character_name="张三",
                chapter_from=10,
                chapter_to=20,
                description="修为下降"
            )
        ]

        fixes = await tracker.suggest_fixes("test_issue")

        assert len(fixes) > 0
        assert any("受伤" in fix or "走火入魔" in fix for fix in fixes)

    @pytest.mark.asyncio
    async def test_suggest_fixes_rapid_advancement(self, tracker):
        """Test fix suggestions for rapid advancement"""
        tracker.issues = [
            ConsistencyIssue(
                issue_id="test_issue",
                issue_type="rapid_advancement",
                severity="warning",
                character_name="张三",
                chapter_from=10,
                chapter_to=15,
                description="突破过快"
            )
        ]

        fixes = await tracker.suggest_fixes("test_issue")

        assert len(fixes) > 0
        assert any("修炼" in fix for fix in fixes)

    @pytest.mark.asyncio
    async def test_suggest_fixes_unknown_issue(self, tracker):
        """Test fix suggestions for unknown issue"""
        fixes = await tracker.suggest_fixes("unknown_issue")

        assert fixes == []

    @pytest.mark.asyncio
    async def test_extract_relationships(self, tracker):
        """Test extracting relationships from content"""
        content = "李四是张三的师父"
        relationships = await tracker._extract_relationships(content, "张三")

        assert "李四" in relationships
        assert relationships["李四"] == "师父"

    @pytest.mark.asyncio
    async def test_extract_relationships_empty(self, tracker):
        """Test extracting relationships when none found"""
        content = "张三正在修炼"
        relationships = await tracker._extract_relationships(content, "张三")

        assert len(relationships) == 0

    @pytest.mark.asyncio
    async def test_check_consistency_multiple_issues(self, tracker):
        """Test checking consistency with multiple issues"""
        previous = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=10,
            cultivation_level="金丹期",
            location="青云宗",
            status="alive",
            appearance_features=["红色胎记"]
        )

        current = CharacterState(
            character_id=1,
            character_name="张三",
            chapter_number=11,
            cultivation_level="筑基期",  # Downgrade
            location="魔教总坛",  # Teleportation
            status="alive",
            appearance_features=[]  # Lost all features
        )

        tracker.character_history = {1: [previous]}

        await tracker._check_ability_consistency(previous, current)
        await tracker._check_location_consistency(previous, current)
        await tracker._check_feature_consistency(previous, current)

        # Should detect multiple issues
        assert len(tracker.issues) >= 2

    @pytest.mark.asyncio
    async def test_extract_character_state_from_chapter_empty(self, tracker, db_session):
        """Test extracting character state from empty content"""
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        states = await tracker.extract_character_state_from_chapter(
            novel_id=1,
            chapter_number=1,
            chapter_content=""
        )

        assert len(states) == 0

    @pytest.mark.asyncio
    async def test_extract_character_state_character_not_mentioned(self, tracker, db_session):
        """Test extracting state when character not mentioned"""
        mock_char = MagicMock()
        mock_char.id = 1
        mock_char.name = "张三"
        mock_char.alias = None
        mock_char.age = 25
        mock_char.cultivation_level = "筑基期"
        mock_char.appearance = "英俊"

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_char]
        db_session.execute.return_value = mock_result

        states = await tracker.extract_character_state_from_chapter(
            novel_id=1,
            chapter_number=1,
            chapter_content="李四正在修炼"  # 张三 not mentioned
        )

        assert len(states) == 0
