"""
Tests for Reading Gamification and Achievement System

Test suite for gamification features and achievements.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date
from unittest.mock import AsyncMock

from app.services.gamification_system import (
    AchievementType,
    AchievementRarity,
    RewardType,
    Achievement,
    UserAchievement,
    ReadingStreak,
    ReadingGoal,
    UserXP,
    LeaderboardEntry,
    Reward,
    DailyChallenge,
    UserChallengeProgress,
    AchievementManager,
    StreakManager,
    XPManager,
    LeaderboardManager,
    ChallengeManager,
    GamificationSystem
)


class TestAchievementType:
    def test_all_types(self):
        types = [
            AchievementType.READING_STREAK,
            AchievementType.CHAPTERS_READ,
            AchievementType.BOOKS_COMPLETED,
            AchievementType.GENRE_EXPLORER,
            AchievementType.SOCIAL_BUTTERFLY,
            AchievementType.REVIEWER,
            AchievementType.CLUB_MEMBER
        ]
        assert len(types) >= 7


class TestAchievement:
    def test_create_achievement(self):
        achievement = Achievement(
            achievement_id="achievement_1",
            name="First Chapter",
            description="Read your first chapter",
            achievement_type=AchievementType.CHAPTERS_READ,
            rarity=AchievementRarity.COMMON
        )
        assert achievement.name == "First Chapter"
        assert achievement.rarity == AchievementRarity.COMMON

    def test_achievement_with_rewards(self):
        achievement = Achievement(
            achievement_id="achievement_2",
            name="Bookworm",
            description="Read 100 books",
            achievement_type=AchievementType.BOOKS_COMPLETED,
            rarity=AchievementRarity.EPIC,
            xp_reward=500,
            requirement_value=100
        )
        assert achievement.xp_reward == 500
        assert achievement.rarity == AchievementRarity.EPIC


class TestReadingStreak:
    def test_create_streak(self):
        streak = ReadingStreak(
            streak_id="streak_1",
            user_id="user_1"
        )
        assert streak.current_streak == 0
        assert streak.longest_streak == 0

    def test_streak_with_values(self):
        streak = ReadingStreak(
            streak_id="streak_2",
            user_id="user_1",
            current_streak=7,
            longest_streak=30,
            total_read_days=100
        )
        assert streak.current_streak == 7
        assert streak.longest_streak == 30


class TestUserXP:
    def test_create_xp(self):
        xp = UserXP(
            xp_id="xp_1",
            user_id="user_1"
        )
        assert xp.total_xp == 0
        assert xp.level == 1

    def test_xp_with_level(self):
        xp = UserXP(
            xp_id="xp_2",
            user_id="user_1",
            total_xp=2500,
            level=6,
            current_level_xp=500
        )
        assert xp.level == 6
        assert xp.total_xp == 2500


class TestLeaderboardEntry:
    def test_create_entry(self):
        entry = LeaderboardEntry(
            user_id="user_1",
            user_name="John",
            score=5000,
            rank=10
        )
        assert entry.user_name == "John"
        assert entry.rank == 10


class TestDailyChallenge:
    def test_create_challenge(self):
        challenge = DailyChallenge(
            challenge_id="challenge_1",
            title="Read 5 Chapters",
            description="Read 5 chapters today",
            challenge_type="read_chapters",
            target_value=5
        )
        assert challenge.target_value == 5
        assert challenge.active is True


class TestXPManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return XPManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_add_xp(self, manager):
        xp = await manager.add_xp(
            user_id="user_1",
            xp_amount=100,
            source="reading"
        )
        assert xp.total_xp == 100
        assert xp.level >= 1

    @pytest.mark.asyncio
    async def test_calculate_level(self, manager):
        # Formula: level = int((total_xp / 100) ** 0.5) + 1
        # Level 1 = 0-99 XP
        # Level 2 = 100-399 XP
        # Level 3 = 400-899 XP
        assert manager._calculate_level(0) == 1
        assert manager._calculate_level(100) == 2
        assert manager._calculate_level(500) == 3  # Fixed: sqrt(5) + 1 = 2 + 1 = 3

    @pytest.mark.asyncio
    async def test_xp_for_level(self, manager):
        assert manager._xp_for_level(1) == 0
        assert manager._xp_for_level(2) == 100
        assert manager._xp_for_level(3) == 400


class TestStreakManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return StreakManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_update_streak(self, manager):
        streak = await manager.update_streak(
            user_id="user_1",
            read_date=date.today()
        )
        assert streak.current_streak >= 1
        assert streak.last_read_date == date.today()

    @pytest.mark.asyncio
    async def test_get_streak(self, manager):
        streak = await manager.get_streak(user_id="user_1")
        assert streak.user_id == "user_1"


class TestChallengeManager:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def manager(self, mock_db_session):
        return ChallengeManager(mock_db_session)

    @pytest.mark.asyncio
    async def test_get_daily_challenge(self, manager):
        challenge = await manager.get_daily_challenge(date.today())
        assert challenge.challenge_date == date.today()
        assert challenge.target_value >= 0

    @pytest.mark.asyncio
    async def test_update_progress(self, manager):
        progress = await manager.update_progress(
            challenge_id="challenge_1",
            user_id="user_1",
            increment=1
        )
        assert progress.current_value == 1

    @pytest.mark.asyncio
    async def test_complete_challenge(self, manager):
        progress = await manager.update_progress(
            challenge_id="challenge_1",
            user_id="user_1",
            increment=3
        )
        if progress.current_value >= progress.target_value:
            assert progress.completed is True


class TestGamificationSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return GamificationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_record_reading_activity(self, system):
        results = await system.record_reading_activity(
            user_id="user_1",
            chapters_read=3,
            words_read=3000
        )
        assert "xp_gained" in results
        assert results["xp_gained"] >= 30  # 3 chapters * 10 XP

    @pytest.mark.asyncio
    async def test_get_user_achievements(self, system):
        achievements = await system.get_user_achievements(user_id="user_1")
        assert isinstance(achievements, list)

    @pytest.mark.asyncio
    async def test_get_reading_streak(self, system):
        streak = await system.get_reading_streak(user_id="user_1")
        assert streak.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_get_user_level(self, system):
        xp = await system.get_user_level(user_id="user_1")
        assert xp.user_id == "user_1"
        assert xp.level >= 1

    @pytest.mark.asyncio
    async def test_get_leaderboard(self, system):
        leaderboard = await system.get_leaderboard(score_type="xp", limit=10)
        assert len(leaderboard) == 10
        assert all(entry.rank >= 1 for entry in leaderboard)

    @pytest.mark.asyncio
    async def test_get_user_rank(self, system):
        rank = await system.get_user_rank(user_id="user_1")
        assert rank >= 1

    @pytest.mark.asyncio
    async def test_get_daily_challenge(self, system):
        challenge = await system.get_daily_challenge()
        assert challenge.challenge_date == date.today()
        assert challenge.active is True

    @pytest.mark.asyncio
    async def test_update_challenge_progress(self, system):
        progress = await system.update_challenge_progress(
            user_id="user_1",
            challenge_id="challenge_1",
            increment=1
        )
        assert progress.current_value == 1

    @pytest.mark.asyncio
    async def test_create_reading_goal(self, system):
        goal = await system.create_reading_goal(
            user_id="user_1",
            goal_type="monthly_books",
            target_value=5
        )
        assert goal.target_value == 5
        assert goal.goal_type == "monthly_books"

    @pytest.mark.asyncio
    async def test_update_goal_progress(self, system):
        goal = await system.update_goal_progress(
            goal_id="goal_1",
            increment=1
        )
        assert goal.current_value == 1

    @pytest.mark.asyncio
    async def test_claim_challenge_reward(self, system):
        claimed = await system.claim_challenge_reward(progress_id="progress_1")
        assert claimed is True


class TestGamificationIntegration:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return GamificationSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_full_reading_flow(self, system):
        # User reads chapters
        results = await system.record_reading_activity(
            user_id="user_1",
            chapters_read=5,
            words_read=5000
        )

        # Check XP gained (from immediate result)
        assert results["xp_gained"] >= 50  # 5 chapters * 10 XP
        assert "new_level" in results

        # Get user's level (mock returns fresh object)
        xp = await system.get_user_level(user_id="user_1")
        assert xp.user_id == "user_1"

        # Get streak (mock returns fresh object)
        streak = await system.get_reading_streak(user_id="user_1")
        assert streak.user_id == "user_1"

    @pytest.mark.asyncio
    async def test_challenge_flow(self, system):
        # Get daily challenge
        challenge = await system.get_daily_challenge()
        assert challenge is not None

        # Update progress
        progress = await system.update_challenge_progress(
            user_id="user_1",
            challenge_id=challenge.challenge_id,
            increment=1
        )
        assert progress.current_value == 1

        # Complete challenge
        progress = await system.update_challenge_progress(
            user_id="user_1",
            challenge_id=challenge.challenge_id,
            increment=2
        )
        # Should be completed if target was 3
        if progress.current_value >= progress.target_value:
            assert progress.completed is True

    @pytest.mark.asyncio
    async def test_goal_and_leaderboard_flow(self, system):
        # Create goal
        goal = await system.create_reading_goal(
            user_id="user_1",
            goal_type="weekly_chapters",
            target_value=10
        )

        # Update progress
        await system.update_goal_progress(goal_id=goal.goal_id, increment=3)

        # Check leaderboard
        leaderboard = await system.get_leaderboard(limit=10)
        assert len(leaderboard) == 10

        # Get user rank
        rank = await system.get_user_rank(user_id="user_1")
        assert rank >= 1

    @pytest.mark.asyncio
    async def test_achievement_flow(self, system):
        # Record activity that might trigger achievement
        results = await system.record_reading_activity(
            user_id="user_1",
            chapters_read=10
        )

        # Check XP gained
        assert results["xp_gained"] >= 100  # 10 chapters * 10 XP

        # Get achievements (mock returns empty list)
        achievements = await system.get_user_achievements(user_id="user_1")
        assert isinstance(achievements, list)

        # Get streak (mock returns fresh object)
        streak = await system.get_reading_streak(user_id="user_1")
        assert streak.user_id == "user_1"
