"""
Intelligent Reading Gamification and Achievement System

This system gamifies the reading experience with achievements,
streaks, XP, leaderboards, and rewards.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import random

from sqlalchemy.ext.asyncio import AsyncSession


class AchievementType(str, Enum):
    """Types of achievements"""
    READING_STREAK = "reading_streak"  # Consecutive days reading
    CHAPTERS_READ = "chapters_read"  # Total chapters
    BOOKS_COMPLETED = "books_completed"  # Books finished
    GENRE_EXPLORER = "genre_explorer"  # Read multiple genres
    SOCIAL_BUTTERFLY = "social_butterfly"  # Social engagement
    REVIEWER = "reviewer"  # Write reviews
    CLUB_MEMBER = "club_member"  # Join book clubs
    EARLY_ADOPTER = "early_adopter"  # Platform early adopter
    SPEED_READER = "speed_reader"  # Read fast
    NIGHT_OWL = "night_owl"  # Read at night
    MORNING_PERSON = "morning_person"  # Read in morning
    WORD_WARRIOR = "word_warrior"  # Read X words
    COMMENTATOR = "commentator"  # Leave comments


class AchievementRarity(str, Enum):
    """Rarity of achievements"""
    COMMON = "common"  # Easy to get
    UNCOMMON = "uncommon"  # Moderate difficulty
    RARE = "rare"  # Hard to get
    EPIC = "epic"  # Very hard
    LEGENDARY = "legendary"  # Extremely rare


class RewardType(str, Enum):
    """Types of rewards"""
    BADGE = "badge"  # Display badge
    TITLE = "title"  # Custom title
    AVATAR_FRAME = "avatar_frame"  # Profile frame
    THEME = "theme"  # Custom theme
    XP_BOOST = "xp_boost"  # Temporary XP boost
    EARLY_ACCESS = "early_access"  # Early content access


@dataclass
class Achievement:
    """An achievement definition"""
    achievement_id: str
    name: str
    description: str

    # Type
    achievement_type: AchievementType
    rarity: AchievementRarity = AchievementRarity.COMMON

    # Requirements
    requirement_value: int = 0  # Target value
    requirement_period: Optional[str] = None  # daily, weekly, monthly, all_time

    # Rewards
    xp_reward: int = 0
    rewards: List[str] = field(default_factory=list)

    # Icon
    icon_url: str = ""
    color: str = "#FFFFFF"

    # Stats
    times_earned: int = 0

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserAchievement:
    """User's earned achievement"""
    earned_id: str
    user_id: str
    achievement_id: str

    # Progress
    current_value: int = 0
    target_value: int = 0
    progress_percentage: float = 0.0

    # Status
    earned: bool = False
    earned_at: Optional[datetime] = None

    # Metadata
    first_seen: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingStreak:
    """Reading streak tracking"""
    streak_id: str
    user_id: str

    # Current streak
    current_streak: int = 0  # Consecutive days
    longest_streak: int = 0
    total_read_days: int = 0

    # Dates
    last_read_date: Optional[date] = None
    streak_start_date: Optional[date] = None

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ReadingGoal:
    """Personal reading goal"""
    goal_id: str
    user_id: str

    # Goal
    goal_type: str = ""  # daily_chapters, weekly_chapters, monthly_books
    target_value: int = 0
    current_value: int = 0

    # Period
    start_date: date = field(default_factory=date.today)
    end_date: Optional[date] = None

    # Status
    completed: bool = False
    completed_at: Optional[datetime] = None

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserXP:
    """User XP and level"""
    xp_id: str
    user_id: str

    # XP
    total_xp: int = 0
    current_level_xp: int = 0
    level: int = 1

    # Next level
    xp_to_next_level: int = 100

    # Stats
    xp_today: int = 0
    xp_this_week: int = 0
    xp_this_month: int = 0

    # Metadata
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class LeaderboardEntry:
    """Leaderboard entry"""
    user_id: str
    user_name: str = ""

    # Score
    score: int = 0
    score_type: str = "xp"  # xp, books_read, chapters_read

    # Rank
    rank: int = 0
    change: int = 0  # Rank change from previous period

    # Stats
    level: int = 1
    achievements_count: int = 0


@dataclass
class Reward:
    """Unlockable reward"""
    reward_id: str
    name: str
    description: str

    # Type
    reward_type: RewardType
    rarity: AchievementRarity = AchievementRarity.COMMON

    # Unlock
    unlock_requirement: str = ""  # achievement_id or level
    unlocked: bool = False

    # Display
    icon_url: str = ""
    preview_url: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DailyChallenge:
    """Daily reading challenge"""
    challenge_id: str
    title: str
    description: str

    # Challenge
    challenge_type: str = ""  # read_chapters, read_minutes, leave_comment
    target_value: int = 0

    # Rewards
    xp_reward: int = 0
    bonus_xp: int = 0

    # Date
    challenge_date: date = field(default_factory=date.today)

    # Status
    active: bool = True

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class UserChallengeProgress:
    """Progress on daily challenge"""
    progress_id: str
    challenge_id: str
    user_id: str

    # Progress
    current_value: int = 0
    target_value: int = 0

    # Status
    completed: bool = False
    completed_at: Optional[datetime] = None

    # Reward claimed
    reward_claimed: bool = False

    # Metadata
    started_at: datetime = field(default_factory=datetime.utcnow)


class AchievementManager:
    """Manage achievements"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_achievements(
        self,
        user_id: str
    ) -> List[Tuple[Achievement, UserAchievement]]:
        """Get all achievements with user progress"""

        # In production, would query database
        return []

    async def check_achievement(
        self,
        user_id: str,
        achievement_type: AchievementType,
        value: int
    ) -> Optional[Achievement]:
        """Check if user earned achievement"""

        # In production, would check requirements
        return None

    async def grant_achievement(
        self,
        user_id: str,
        achievement_id: str
    ) -> UserAchievement:
        """Grant achievement to user"""

        user_achievement = UserAchievement(
            earned_id=f"earned_{random.randint(1000, 9999)}",
            user_id=user_id,
            achievement_id=achievement_id,
            earned=True,
            earned_at=datetime.utcnow()
        )

        return user_achievement


class StreakManager:
    """Manage reading streaks"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def update_streak(
        self,
        user_id: str,
        read_date: date
    ) -> ReadingStreak:
        """Update reading streak"""

        streak = ReadingStreak(
            streak_id=f"streak_{random.randint(1000, 9999)}",
            user_id=user_id,
            current_streak=1,
            total_read_days=1,
            last_read_date=read_date
        )

        return streak

    async def get_streak(
        self,
        user_id: str
    ) -> ReadingStreak:
        """Get user's streak"""

        return ReadingStreak(
            streak_id=f"streak_{random.randint(1000, 9999)}",
            user_id=user_id
        )


class XPManager:
    """Manage XP and leveling"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_xp(
        self,
        user_id: str,
        xp_amount: int,
        source: str = ""
    ) -> UserXP:
        """Add XP to user"""

        user_xp = UserXP(
            xp_id=f"xp_{random.randint(1000, 9999)}",
            user_id=user_id,
            total_xp=xp_amount,
            current_level_xp=xp_amount,
            level=1
        )

        # Calculate level
        new_level = self._calculate_level(xp_amount)
        user_xp.level = new_level
        user_xp.xp_to_next_level = self._xp_for_level(new_level + 1)

        return user_xp

    def _calculate_level(self, total_xp: int) -> int:
        """Calculate level from XP"""
        # Level formula: level = floor(sqrt(xp / 100)) + 1
        return int((total_xp / 100) ** 0.5) + 1

    def _xp_for_level(self, level: int) -> int:
        """Calculate XP needed for level"""
        return (level - 1) ** 2 * 100

    async def get_user_xp(
        self,
        user_id: str
    ) -> UserXP:
        """Get user's XP"""

        return UserXP(
            xp_id=f"xp_{random.randint(1000, 9999)}",
            user_id=user_id
        )


class LeaderboardManager:
    """Manage leaderboards"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_leaderboard(
        self,
        score_type: str = "xp",
        limit: int = 100
    ) -> List[LeaderboardEntry]:
        """Get leaderboard"""

        return [
            LeaderboardEntry(
                user_id=f"user_{i}",
                user_name=f"User{i}",
                score=random.randint(100, 10000),
                score_type=score_type,
                rank=i + 1
            )
            for i in range(limit)
        ]

    async def get_user_rank(
        self,
        user_id: str,
        score_type: str = "xp"
    ) -> int:
        """Get user's rank on leaderboard"""

        return random.randint(1, 1000)


class ChallengeManager:
    """Manage daily challenges"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_daily_challenge(
        self,
        challenge_date: date
    ) -> DailyChallenge:
        """Get daily challenge for date"""

        return DailyChallenge(
            challenge_id=f"challenge_{random.randint(1000, 9999)}",
            title="Read 3 Chapters",
            description="Read 3 chapters today",
            challenge_type="read_chapters",
            target_value=3,
            xp_reward=50,
            challenge_date=challenge_date
        )

    async def update_progress(
        self,
        challenge_id: str,
        user_id: str,
        increment: int = 1
    ) -> UserChallengeProgress:
        """Update challenge progress"""

        progress = UserChallengeProgress(
            progress_id=f"progress_{random.randint(1000, 9999)}",
            challenge_id=challenge_id,
            user_id=user_id,
            current_value=increment,
            target_value=3
        )

        if progress.current_value >= progress.target_value:
            progress.completed = True
            progress.completed_at = datetime.utcnow()

        return progress


class GamificationSystem:
    """Main gamification system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.achievement_manager = AchievementManager(db)
        self.streak_manager = StreakManager(db)
        self.xp_manager = XPManager(db)
        self.leaderboard_manager = LeaderboardManager(db)
        self.challenge_manager = ChallengeManager(db)

    async def record_reading_activity(
        self,
        user_id: str,
        chapters_read: int = 1,
        words_read: int = 0
    ) -> Dict[str, Any]:
        """Record reading activity and award XP"""

        results = {}

        # Add XP for reading
        xp_amount = chapters_read * 10 + words_read // 100
        user_xp = await self.xp_manager.add_xp(user_id, xp_amount, "reading")
        results["xp_gained"] = xp_amount
        results["new_level"] = user_xp.level

        # Update streak
        today = date.today()
        streak = await self.streak_manager.update_streak(user_id, today)
        results["current_streak"] = streak.current_streak

        # Check achievements
        await self.achievement_manager.check_achievement(
            user_id,
            AchievementType.READING_STREAK,
            streak.current_streak
        )

        return results

    async def get_user_achievements(
        self,
        user_id: str
    ) -> List[Tuple[Achievement, UserAchievement]]:
        """Get user's achievements"""

        return await self.achievement_manager.get_achievements(user_id)

    async def get_reading_streak(
        self,
        user_id: str
    ) -> ReadingStreak:
        """Get user's reading streak"""

        return await self.streak_manager.get_streak(user_id)

    async def get_user_level(
        self,
        user_id: str
    ) -> UserXP:
        """Get user's level and XP"""

        return await self.xp_manager.get_user_xp(user_id)

    async def get_leaderboard(
        self,
        score_type: str = "xp",
        limit: int = 100
    ) -> List[LeaderboardEntry]:
        """Get leaderboard"""

        return await self.leaderboard_manager.get_leaderboard(score_type, limit)

    async def get_user_rank(
        self,
        user_id: str,
        score_type: str = "xp"
    ) -> int:
        """Get user's rank"""

        return await self.leaderboard_manager.get_user_rank(user_id, score_type)

    async def get_daily_challenge(
        self,
        challenge_date: Optional[date] = None
    ) -> DailyChallenge:
        """Get daily challenge"""

        if challenge_date is None:
            challenge_date = date.today()

        return await self.challenge_manager.get_daily_challenge(challenge_date)

    async def update_challenge_progress(
        self,
        user_id: str,
        challenge_id: str,
        increment: int = 1
    ) -> UserChallengeProgress:
        """Update challenge progress"""

        return await self.challenge_manager.update_progress(
            challenge_id=challenge_id,
            user_id=user_id,
            increment=increment
        )

    async def create_reading_goal(
        self,
        user_id: str,
        goal_type: str,
        target_value: int,
        end_date: Optional[date] = None
    ) -> ReadingGoal:
        """Create reading goal"""

        return ReadingGoal(
            goal_id=f"goal_{random.randint(1000, 9999)}",
            user_id=user_id,
            goal_type=goal_type,
            target_value=target_value,
            end_date=end_date
        )

    async def update_goal_progress(
        self,
        goal_id: str,
        increment: int = 1
    ) -> ReadingGoal:
        """Update goal progress"""

        return ReadingGoal(
            goal_id=goal_id,
            user_id="",
            current_value=increment
        )

    async def claim_challenge_reward(
        self,
        progress_id: str
    ) -> bool:
        """Claim challenge reward"""

        # In production, would mark reward as claimed
        return True
