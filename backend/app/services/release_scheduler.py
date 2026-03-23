"""
Intelligent Release Scheduling System

This system optimizes novel release strategies based on
target market reader habits and platform requirements.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class Market(str, Enum):
    """Target markets"""
    CHINA = "china"
    JAPAN = "japan"
    KOREA = "korea"
    USA = "usa"
    EUROPE = "europe"
    SOUTHEAST_ASIA = "southeast_asia"


class ReleaseStrategy(str, Enum):
    """Release strategy types"""
    DAILY_SERIAL = "daily_serial"  # Chinese webnovel style
    WEEKLY_SERIAL = "weekly_serial"  # Korean style
    MONTHLY_VOLUME = "monthly_volume"  # Japanese light novel style
    COMPLETE_RELEASE = "complete_release"  # Western style
    HYBRID = "hybrid"  # Mixed approach


class ReaderEngagementPattern(str, Enum):
    """Reader engagement patterns"""
    BINGE_READER = "binge"  # Reads all at once
    DAILY_COMMUTER = "daily_commuter"  # Reads daily during commute
    WEEKEND_WARRIOR = "weekend_warrior"  # Reads on weekends
    EPISODIC_FOLLOWER = "episodic"  # Follows updates regularly


@dataclass
class MarketProfile:
    """Market-specific profile"""
    market: Market
    preferred_strategy: ReleaseStrategy
    typical_update_frequency: str  # "daily", "2x/week", "monthly"
    peak_reading_hours: List[str] = field(default_factory=list)
    peak_reading_days: List[str] = field(default_factory=list)
    monetization_model: str = "freemium"  # freemium, subscription, volume_sales
    reader_engagement: ReaderEngagementPattern = ReaderEngagementPattern.EPISODIC_FOLLOWER
    optimal_chapter_length: int = 2000  # words
    platform_preferences: List[str] = field(default_factory=list)


@dataclass
class ReleaseSchedule:
    """Release schedule for a novel"""
    novel_id: int
    target_market: Market
    strategy: ReleaseStrategy
    start_date: datetime
    release_calendar: List[Dict[str, Any]] = field(default_factory=list)
    milestones: List[Dict[str, Any]] = field(default_factory=list)
    expected_completion: Optional[datetime] = None


class MarketAnalyzer:
    """
    Analyze market characteristics and reader habits

    Features:
    - Market profile retrieval
    - Reader behavior analysis
    - Platform recommendations
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def get_market_profile(self, market: Market) -> MarketProfile:
        """
        Get market-specific profile

        Args:
            market: Target market

        Returns:
            Market profile
        """
        profiles = {
            Market.CHINA: MarketProfile(
                market=Market.CHINA,
                preferred_strategy=ReleaseStrategy.DAILY_SERIAL,
                typical_update_frequency="daily",
                peak_reading_hours=["7-9am", "12-1pm", "8-11pm"],
                peak_reading_days=["weekday"],
                monetization_model="freemium",
                reader_engagement=ReaderEngagementPattern.EPISODIC_FOLLOWER,
                optimal_chapter_length=2000,
                platform_preferences=["起点", "纵横", "晋江", "番茄"]
            ),
            Market.JAPAN: MarketProfile(
                market=Market.JAPAN,
                preferred_strategy=ReleaseStrategy.MONTHLY_VOLUME,
                typical_update_frequency="monthly",
                peak_reading_hours=["9-10pm", "11pm-1am"],
                peak_reading_days=["weekend"],
                monetization_model="volume_sales",
                reader_engagement=ReaderEngagementPattern.WEEKEND_WARRIOR,
                optimal_chapter_length=50000,  # Per volume
                platform_preferences=["小説家になろう", "カクヨム", "MF文庫J"]
            ),
            Market.KOREA: MarketProfile(
                market=Market.KOREA,
                preferred_strategy=ReleaseStrategy.WEEKLY_SERIAL,
                typical_update_frequency="2x-3x/week",
                peak_reading_hours=["10pm-2am"],
                peak_reading_days=["everyday"],
                monetization_model="freemium",
                reader_engagement=ReaderEngagementPattern.EPISODIC_FOLLOWER,
                optimal_chapter_length=3000,
                platform_preferences=["문피아", "Joara", "네이버 시리즈"]
            ),
            Market.USA: MarketProfile(
                market=Market.USA,
                preferred_strategy=ReleaseStrategy.COMPLETE_RELEASE,
                typical_update_frequency="complete",
                peak_reading_hours=["8-10pm", "weekends"],
                peak_reading_days=["weekend"],
                monetization_model="complete_sales",
                reader_engagement=ReaderEngagementPattern.BINGE_READER,
                optimal_chapter_length=80000,  # Complete novel
                platform_preferences=["Amazon KDP", "Kindle Unlimited", "Audible"]
            ),
            Market.EUROPE: MarketProfile(
                market=Market.EUROPE,
                preferred_strategy=ReleaseStrategy.COMPLETE_RELEASE,
                typical_update_frequency="complete",
                peak_reading_hours=["evening"],
                peak_reading_days=["weekend"],
                monetization_model="complete_sales",
                reader_engagement=ReaderEngagementPattern.BINGE_READER,
                optimal_chapter_length=70000,
                platform_preferences=["Amazon KDP", "Kobo", "Google Play"]
            ),
        }

        return profiles.get(market, profiles[Market.USA])


class ReleaseStrategyEngine:
    """
    Generate optimal release strategies

    Features:
    - Strategy recommendation
    - Calendar generation
    - Milestone planning
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = MarketAnalyzer(db)

    async def recommend_strategy(
        self,
        novel_id: int,
        target_markets: List[Market],
        total_chapters: int,
        words_per_chapter: int,
        author_constraints: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Recommend optimal release strategy

        Args:
            novel_id: Novel ID
            target_markets: Target markets
            total_chapters: Total chapters
            words_per_chapter: Average words per chapter
            author_constraints: Author constraints (update frequency, etc.)

        Returns:
            Strategy recommendations
        """
        recommendations = []

        for market in target_markets:
            profile = self.analyzer.get_market_profile(market)

            recommendation = {
                "market": market,
                "recommended_strategy": profile.preferred_strategy,
                "update_frequency": profile.typical_update_frequency,
                "estimated_duration": self._calculate_duration(
                    total_chapters,
                    profile.preferred_strategy,
                    profile.typical_update_frequency
                ),
                "expected_engagement": self._estimate_engagement(profile),
                "monetization_potential": self._estimate_monetization(
                    profile,
                    total_chapters,
                    words_per_chapter
                )
            }

            recommendations.append(recommendation)

        return {
            "novel_id": novel_id,
            "recommendations": recommendations,
            "primary_market": target_markets[0],
            "suggested_approach": self._determine_approach(target_markets)
        }

    def _calculate_duration(
        self,
        total_chapters: int,
        strategy: ReleaseStrategy,
        frequency: str
    ) -> Dict[str, Any]:
        """Calculate release duration"""
        if strategy == ReleaseStrategy.DAILY_SERIAL:
            days = total_chapters
            return {"days": days, "weeks": days / 7, "months": days / 30}
        elif strategy == ReleaseStrategy.WEEKLY_SERIAL:
            weeks = total_chapters / 3  # ~3 chapters per week
            return {"days": weeks * 7, "weeks": weeks, "months": weeks / 4}
        elif strategy == ReleaseStrategy.MONTHLY_VOLUME:
            months = total_chapters / 10  # ~10 chapters per volume
            return {"days": months * 30, "weeks": months * 4, "months": months}
        else:  # Complete release
            return {"days": 1, "weeks": 0.14, "months": 0.03}

    def _estimate_engagement(self, profile: MarketProfile) -> Dict[str, Any]:
        """Estimate reader engagement"""
        engagement_patterns = {
            ReaderEngagementPattern.EPISODIC_FOLLOWER: {
                "initial_engagement": 0.7,
                "sustained_engagement": 0.6,
                "peak_engagement": 0.9
            },
            ReaderEngagementPattern.BINGE_READER: {
                "initial_engagement": 0.9,
                "sustained_engagement": 0.4,
                "peak_engagement": 0.95
            },
            ReaderEngagementPattern.WEEKEND_WARRIOR: {
                "initial_engagement": 0.6,
                "sustained_engagement": 0.7,
                "peak_engagement": 0.85
            },
        }

        return engagement_patterns.get(
            profile.reader_engagement,
            {"initial_engagement": 0.5, "sustained_engagement": 0.5, "peak_engagement": 0.5}
        )

    def _estimate_monetization(
        self,
        profile: MarketProfile,
        total_chapters: int,
        words_per_chapter: int
    ) -> Dict[str, Any]:
        """Estimate monetization potential"""
        total_words = total_chapters * words_per_chapter

        monetization_models = {
            "freemium": {
                "revenue_per_1000_words": 10,  # CNY/USD
                "conversion_rate": 0.05,
                "estimated_revenue": total_words * 10 / 1000 * 0.05
            },
            "subscription": {
                "revenue_per_1000_words": 15,
                "conversion_rate": 0.08,
                "estimated_revenue": total_words * 15 / 1000 * 0.08
            },
            "volume_sales": {
                "revenue_per_1000_words": 20,
                "conversion_rate": 0.03,
                "estimated_revenue": total_words * 20 / 1000 * 0.03
            },
            "complete_sales": {
                "revenue_per_1000_words": 25,
                "conversion_rate": 0.02,
                "estimated_revenue": total_words * 25 / 1000 * 0.02
            },
        }

        return monetization_models.get(
            profile.monetization_model,
            monetization_models["freemium"]
        )

    def _determine_approach(self, markets: List[Market]) -> str:
        """Determine if unified or market-specific approach"""
        if len(markets) == 1:
            return "single_market"

        # Check if markets are compatible
        asian_markets = {Market.CHINA, Market.JAPAN, Market.KOREA}
        western_markets = {Market.USA, Market.EUROPE}

        if set(markets).issubset(asian_markets):
            return "asian_unified"
        elif set(markets).issubset(western_markets):
            return "western_unified"
        else:
            return "market_specific"


class ReleaseCalendarGenerator:
    """
    Generate release calendars

    Features:
    - Daily serial calendar (Chinese style)
    - Weekly serial calendar (Korean style)
    - Monthly volume calendar (Japanese style)
    - Complete release calendar (Western style)
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_calendar(
        self,
        novel_id: int,
        strategy: ReleaseStrategy,
        total_chapters: int,
        start_date: datetime,
        options: Optional[Dict[str, Any]] = None
    ) -> ReleaseSchedule:
        """
        Generate release calendar

        Args:
            novel_id: Novel ID
            strategy: Release strategy
            total_chapters: Total chapters
            start_date: Start date
            options: Additional options

        Returns:
            Release schedule
        """
        if strategy == ReleaseStrategy.DAILY_SERIAL:
            calendar = self._generate_daily_calendar(
                total_chapters, start_date, options
            )
        elif strategy == ReleaseStrategy.WEEKLY_SERIAL:
            calendar = self._generate_weekly_calendar(
                total_chapters, start_date, options
            )
        elif strategy == ReleaseStrategy.MONTHLY_VOLUME:
            calendar = self._generate_monthly_calendar(
                total_chapters, start_date, options
            )
        else:  # Complete release
            calendar = self._generate_complete_calendar(
                total_chapters, start_date, options
            )

        return ReleaseSchedule(
            novel_id=novel_id,
            target_market=options.get("market", Market.CHINA) if options else Market.CHINA,
            strategy=strategy,
            start_date=start_date,
            release_calendar=calendar,
            milestones=self._generate_milestones(calendar)
        )

    def _generate_daily_calendar(
        self,
        total_chapters: int,
        start_date: datetime,
        options: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate daily serial calendar (Chinese style)"""
        calendar = []
        current_date = start_date

        for chapter in range(1, total_chapters + 1):
            # Skip weekends for Chinese platforms
            while current_date.weekday() >= 5:  # 5=Saturday, 6=Sunday
                current_date += timedelta(days=1)

            calendar.append({
                "chapter": chapter,
                "date": current_date.isoformat(),
                "time": "08:00",  # Morning release
                "type": "free" if chapter <= 20 else "paid"
            })

            current_date += timedelta(days=1)

        return calendar

    def _generate_weekly_calendar(
        self,
        total_chapters: int,
        start_date: datetime,
        options: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate weekly serial calendar (Korean style)"""
        calendar = []
        current_date = start_date
        chapters_per_week = 3

        chapter = 1
        while chapter <= total_chapters:
            # Release 3 chapters per week (Mon, Wed, Fri)
            for day_of_week in [0, 2, 4]:  # Mon, Wed, Fri
                if chapter > total_chapters:
                    break

                # Set date to correct day of week
                days_until_release = day_of_week - current_date.weekday()
                if days_until_release < 0:
                    days_until_release += 7

                release_date = current_date + timedelta(days=days_until_release)

                calendar.append({
                    "chapter": chapter,
                    "date": release_date.isoformat(),
                    "time": "22:00",  # Late night release
                    "type": "free" if chapter <= 15 else "paid"
                })

                chapter += 1

            current_date += timedelta(weeks=1)

        return calendar

    def _generate_monthly_calendar(
        self,
        total_chapters: int,
        start_date: datetime,
        options: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate monthly volume calendar (Japanese style)"""
        calendar = []
        chapters_per_volume = 10
        volumes = (total_chapters + chapters_per_volume - 1) // chapters_per_volume

        current_date = start_date

        for volume in range(1, volumes + 1):
            # Release on 15th of each month
            release_date = current_date.replace(day=15)

            start_chapter = (volume - 1) * chapters_per_volume + 1
            end_chapter = min(volume * chapters_per_volume, total_chapters)

            calendar.append({
                "volume": volume,
                "chapters": f"{start_chapter}-{end_chapter}",
                "date": release_date.isoformat(),
                "type": "volume_release"
            })

            current_date += timedelta(days=30)

        return calendar

    def _generate_complete_calendar(
        self,
        total_chapters: int,
        start_date: datetime,
        options: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate complete release calendar (Western style)"""
        return [{
            "chapters": f"1-{total_chapters}",
            "date": start_date.isoformat(),
            "type": "complete_release",
            "formats": ["ebook", "print", "audiobook"]
        }]

    def _generate_milestones(
        self,
        calendar: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate release milestones"""
        milestones = []

        # 10% milestone
        if len(calendar) >= 10:
            milestones.append({
                "percentage": 10,
                "date": calendar[9]["date"],
                "type": "initial_milestone"
            })

        # 50% milestone
        if len(calendar) >= 2:
            midpoint = len(calendar) // 2
            milestones.append({
                "percentage": 50,
                "date": calendar[midpoint]["date"],
                "type": "midpoint"
            })

        # 100% milestone
        milestones.append({
            "percentage": 100,
            "date": calendar[-1]["date"],
            "type": "completion"
        })

        return milestones


class AdaptiveScheduler:
    """
    Adaptive scheduling based on performance

    Features:
    - Performance-based schedule adjustment
    - Reader feedback integration
    - Optimal timing detection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_performance(
        self,
        novel_id: int,
        release_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze release performance

        Args:
            novel_id: Novel ID
            release_history: Release history

        Returns:
            Performance analysis
        """
        # Calculate metrics
        total_views = sum(r.get("views", 0) for r in release_history)
        avg_views = total_views / len(release_history) if release_history else 0

        # Find best performing time slots
        best_slots = self._find_best_slots(release_history)

        return {
            "total_views": total_views,
            "avg_views": avg_views,
            "best_release_times": best_slots,
            "recommendations": self._generate_recommendations(release_history)
        }

    def _find_best_slots(
        self,
        release_history: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Find best performing release times"""
        # Group by day of week and hour
        slot_performance = {}

        for release in release_history:
            date_str = release.get("date", "")
            if not date_str:
                continue

            try:
                date = datetime.fromisoformat(date_str)
                slot = f"{date.strftime('%A')}_{date.hour}:00"

                if slot not in slot_performance:
                    slot_performance[slot] = {"views": 0, "count": 0}

                slot_performance[slot]["views"] += release.get("views", 0)
                slot_performance[slot]["count"] += 1
            except:
                continue

        # Calculate averages and find best
        best_slots = []
        for slot, data in slot_performance.items():
            avg = data["views"] / data["count"] if data["count"] > 0 else 0
            best_slots.append({"slot": slot, "avg_views": avg})

        best_slots.sort(key=lambda x: x["avg_views"], reverse=True)

        return best_slots[:5]  # Top 5

    def _generate_recommendations(
        self,
        release_history: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate scheduling recommendations"""
        recommendations = []

        # Analyze trends
        recent_performance = release_history[-5:] if len(release_history) >= 5 else release_history

        if len(recent_performance) > 0:
            recent_avg = sum(r.get("views", 0) for r in recent_performance) / len(recent_performance)
            overall_avg = sum(r.get("views", 0) for r in release_history) / len(release_history)

            if recent_avg < overall_avg * 0.8:
                recommendations.append("Consider adjusting release schedule - performance declining")

        recommendations.append("Maintain consistent release schedule for reader retention")

        return recommendations


class PlatformIntegrator:
    """
    Integrate with publishing platforms

    Features:
    - Multi-platform publishing
    - API integration
    - Synchronization
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def publish_to_platform(
        self,
        novel_id: int,
        platform: str,
        chapter_data: Dict[str, Any],
        scheduled_time: datetime
    ) -> Dict[str, Any]:
        """
        Publish to platform

        Args:
            novel_id: Novel ID
            platform: Platform name
            chapter_data: Chapter data
            scheduled_time: Scheduled release time

        Returns:
            Publish result
        """
        # In production, integrate with platform APIs
        return {
            "platform": platform,
            "novel_id": novel_id,
            "chapter": chapter_data.get("chapter"),
            "scheduled_time": scheduled_time.isoformat(),
            "status": "scheduled",
            "message": f"Scheduled for {platform}"
        }

    async def sync_progress(
        self,
        novel_id: int,
        platforms: List[str]
    ) -> Dict[str, Any]:
        """
        Sync progress across platforms

        Args:
            novel_id: Novel ID
            platforms: List of platforms

        Returns:
            Sync result
        """
        sync_status = {}

        for platform in platforms:
            sync_status[platform] = {
                "status": "synced",
                "last_sync": datetime.utcnow().isoformat()
            }

        return {
            "novel_id": novel_id,
            "platforms": sync_status
        }


class ReaderHabitAnalyzer:
    """
    Analyze reader habits for optimization

    Features:
    - Reading time analysis
    - Device preference
    - Chapter completion rates
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_reading_patterns(
        self,
        novel_id: int,
        market: Market
    ) -> Dict[str, Any]:
        """
        Analyze reading patterns

        Args:
            novel_id: Novel ID
            market: Target market

        Returns:
            Reading pattern analysis
        """
        # Market-specific patterns
        patterns = {
            Market.CHINA: {
                "peak_hours": ["7-9am", "12-1pm", "8-11pm"],
                "device_preference": ["mobile", "tablet"],
                "completion_rate": 0.65,
                "avg_reading_time": 15  # minutes
            },
            Market.JAPAN: {
                "peak_hours": ["9-11pm", "11pm-1am"],
                "device_preference": ["smartphone", "ereader"],
                "completion_rate": 0.72,
                "avg_reading_time": 25
            },
            Market.KOREA: {
                "peak_hours": ["10pm-2am"],
                "device_preference": ["mobile", "tablet"],
                "completion_rate": 0.68,
                "avg_reading_time": 20
            },
        }

        return patterns.get(market, {
            "peak_hours": ["evening"],
            "device_preference": ["mobile"],
            "completion_rate": 0.6,
            "avg_reading_time": 15
        })
