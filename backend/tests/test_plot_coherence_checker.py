"""Tests for Plot Coherence Checker Service"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock, MagicMock
from app.services.plot_coherence_checker import (
    PlotCoherenceChecker,
    PlotThread,
    TimelineEvent,
    CharacterMotivation,
    CoherenceIssue
)


@pytest.fixture
def db_session():
    """Create mock database session"""
    session = AsyncMock()
    session.execute = AsyncMock()
    return session


@pytest.fixture
def checker(db_session):
    """Create PlotCoherenceChecker instance"""
    return PlotCoherenceChecker(db_session)


class TestPlotThread:
    """Test PlotThread dataclass"""

    def test_create_plot_thread(self):
        """Test creating a plot thread"""
        thread = PlotThread(
            thread_id="thread_1",
            title="主线任务",
            introduced_chapter=5
        )

        assert thread.thread_id == "thread_1"
        assert thread.status == "active"
        assert thread.importance == "medium"


class TestTimelineEvent:
    """Test TimelineEvent dataclass"""

    def test_create_timeline_event(self):
        """Test creating a timeline event"""
        event = TimelineEvent(
            event_id="event_1",
            chapter=10,
            description="主角击败反派"
        )

        assert event.event_id == "event_1"
        assert event.chapter == 10
        assert len(event.characters_involved) == 0


class TestCharacterMotivation:
    """Test CharacterMotivation dataclass"""

    def test_create_character_motivation(self):
        """Test creating character motivation"""
        motivation = CharacterMotivation(
            character_name="张三",
            chapter=10,
            primary_motivation="复仇"
        )

        assert motivation.character_name == "张三"
        assert motivation.primary_motivation == "复仇"


class TestCoherenceIssue:
    """Test CoherenceIssue dataclass"""

    def test_create_coherence_issue(self):
        """Test creating a coherence issue"""
        issue = CoherenceIssue(
            issue_id="issue_1",
            issue_type="unresolved_foreshadowing",
            severity="warning",
            chapter_from=5,
            chapter_to=50,
            description="伏笔未回收"
        )

        assert issue.issue_id == "issue_1"
        assert issue.severity == "warning"


class TestPlotCoherenceChecker:
    """Test PlotCoherenceChecker class"""

    def test_init(self, db_session):
        """Test initialization"""
        checker = PlotCoherenceChecker(db_session)
        assert checker.db == db_session
        assert checker.plot_threads == {}
        assert checker.timeline_events == []
        assert checker.character_motivations == {}
        assert checker.issues == []

    @pytest.mark.asyncio
    async def test_extract_plot_threads(self, checker):
        """Test extracting plot threads"""
        content = "主角开始探索神秘遗迹，这是一个重要的任务。"
        threads = await checker._extract_plot_threads(content, chapter_number=10)

        assert len(threads) > 0
        assert any("探索" in t["context"] for t in threads)

    @pytest.mark.asyncio
    async def test_extract_events(self, checker):
        """Test extracting events"""
        content = "张三决定开始修炼，李四发现了一本秘籍。"
        events = await checker._extract_events(content, chapter_number=10)

        assert len(events) >= 2

    @pytest.mark.asyncio
    async def test_extract_motivations(self, checker):
        """Test extracting motivations"""
        content = "张三想要复仇，他的目标是击败敌人。"
        motivations = await checker._extract_motivations(content, chapter_number=10)

        assert len(motivations) > 0
        assert any(m["character"] == "张三" for m in motivations)

    @pytest.mark.asyncio
    async def test_extract_foreshadowing(self, checker):
        """Test extracting foreshadowing"""
        content = "张三感觉李四不简单，似乎有什么秘密。"
        foreshadowing = await checker._extract_foreshadowing(content, chapter_number=10)

        assert len(foreshadowing) > 0

    @pytest.mark.asyncio
    async def test_extract_time_references(self, checker):
        """Test extracting time references"""
        content = "张三在三日前来到了这里，那是他第一次踏入这片土地。"
        references = await checker._extract_time_references(content, chapter_number=10)

        assert len(references) > 0
        assert references[0]["time_reference"] == "三日前"

    @pytest.mark.asyncio
    async def test_check_unresolved_foreshadowing(self, checker):
        """Test detection of unresolved foreshadowing"""
        checker.plot_threads = {
            "thread_1": PlotThread(
                thread_id="thread_1",
                title="神秘玉佩",
                introduced_chapter=5,
                mentioned_chapters=[5, 10],
                is_foreshadowing=True,
                status="active",
                importance="major"
            )
        }

        await checker._check_unresolved_foreshadowing(current_chapter=50)

        assert len(checker.issues) == 1
        assert checker.issues[0].issue_type == "unresolved_foreshadowing"

    @pytest.mark.asyncio
    async def test_check_abandoned_threads(self, checker):
        """Test detection of abandoned threads"""
        checker.plot_threads = {
            "thread_1": PlotThread(
                thread_id="thread_1",
                title="支线任务",
                introduced_chapter=5,
                mentioned_chapters=[5],
                is_foreshadowing=False,
                status="active",
                importance="major"
            )
        }

        await checker._check_abandoned_threads(current_chapter=60)

        assert len(checker.issues) == 1
        assert checker.issues[0].issue_type == "abandoned_thread"

    @pytest.mark.asyncio
    async def test_check_motivation_consistency(self, checker):
        """Test motivation consistency checking"""
        checker.character_motivations = {
            "张三": [
                CharacterMotivation(
                    character_name="张三",
                    chapter=10,
                    primary_motivation="复仇"
                )
            ]
        }

        current_elements = {
            "motivations": [
                {
                    "character": "张三",
                    "primary_motivation": "探索",
                    "chapter": 50
                }
            ]
        }

        await checker._check_motivation_consistency(current_elements, current_chapter=50)

        assert len(checker.issues) == 1
        assert checker.issues[0].issue_type == "motivation_change"

    @pytest.mark.asyncio
    async def test_check_motivation_consistency_with_transition(self, checker):
        """Test motivation with reasonable transition"""
        checker.character_motivations = {
            "张三": [
                CharacterMotivation(
                    character_name="张三",
                    chapter=10,
                    primary_motivation="复仇"
                )
            ]
        }

        current_elements = {
            "motivations": [
                {
                    "character": "张三",
                    "primary_motivation": "探索",
                    "chapter": 25  # Only 15 chapters later
                }
            ]
        }

        await checker._check_motivation_consistency(current_elements, current_chapter=25)

        # Should not trigger issue with short gap
        assert len(checker.issues) == 0

    @pytest.mark.asyncio
    async def test_generate_coherence_report(self, checker, db_session):
        """Test generating coherence report"""
        checker.plot_threads = {
            "thread_1": PlotThread(
                thread_id="thread_1",
                title="主线",
                introduced_chapter=1
            )
        }

        checker.issues = [
            CoherenceIssue(
                issue_id="issue_1",
                issue_type="unresolved_foreshadowing",
                severity="warning",
                chapter_from=1,
                chapter_to=50,
                description="Test"
            )
        ]

        # Mock database
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        report = await checker.generate_coherence_report(novel_id=1)

        assert report["total_plot_threads"] == 1
        assert report["issues"]["warning"] == 1
        assert len(report["unresolved_foreshadowing"]) > 0

    @pytest.mark.asyncio
    async def test_get_plot_timeline(self, checker, db_session):
        """Test getting plot timeline"""
        checker.timeline_events = [
            TimelineEvent(
                event_id="event_1",
                chapter=5,
                description="事件1"
            ),
            TimelineEvent(
                event_id="event_2",
                chapter=10,
                description="事件2"
            )
        ]

        # Mock database
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        timeline = await checker.get_plot_timeline(novel_id=1)

        assert len(timeline) == 2
        assert timeline[0]["chapter"] == 5
        assert timeline[1]["chapter"] == 10

    @pytest.mark.asyncio
    async def test_suggest_plot_improvements(self, checker):
        """Test improvement suggestions"""
        checker.issues = [
            CoherenceIssue(
                issue_id="issue_1",
                issue_type="unresolved_foreshadowing",
                severity="warning",
                chapter_from=1,
                chapter_to=50,
                description="伏笔未回收",
                details={"thread_title": "神秘玉佩"}
            )
        ]

        suggestions = await checker.suggest_plot_improvements("issue_1")

        assert len(suggestions) > 0
        assert any("神秘玉佩" in s for s in suggestions)

    @pytest.mark.asyncio
    async def test_suggest_plot_improvements_unknown_issue(self, checker):
        """Test suggestions for unknown issue"""
        suggestions = await checker.suggest_plot_improvements("unknown_issue")

        assert suggestions == []

    @pytest.mark.asyncio
    async def test_extract_plot_elements_empty_content(self, checker):
        """Test extracting elements from empty content"""
        elements = await checker.extract_plot_elements(
            novel_id=1,
            chapter_number=1,
            chapter_content=""
        )

        assert elements["plot_threads"] == []
        assert elements["events"] == []
        assert elements["motivations"] == []

    @pytest.mark.asyncio
    async def test_check_coherence_integration(self, checker, db_session):
        """Test full coherence check integration"""
        checker.plot_threads = {
            "thread_1": PlotThread(
                thread_id="thread_1",
                title="测试伏笔",
                introduced_chapter=5,
                mentioned_chapters=[5],
                is_foreshadowing=True,
                status="active",
                importance="major"
            )
        }

        # Mock database
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db_session.execute.return_value = mock_result

        issues = await checker.check_coherence(
            novel_id=1,
            current_chapter=50,
            current_content="当前章节内容"
        )

        # Should detect unresolved foreshadowing
        assert len(issues) > 0
        assert any(i.issue_type == "unresolved_foreshadowing" for i in issues)
