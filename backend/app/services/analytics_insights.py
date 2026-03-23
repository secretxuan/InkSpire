"""
Advanced Analytics and Insights System

This system provides comprehensive analytics including
reader behavior analysis, novel performance tracking, author dashboards,
A/B testing, funnel analysis, retention analysis, and predictive analytics.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
from decimal import Decimal
from collections import defaultdict
from statistics import mean, median

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc, case


class MetricType(str, Enum):
    """Metric types"""
    COUNTER = "counter"  # Cumulative count
    GAUGE = "gauge"      # Current value
    AVERAGE = "average"  # Mean value
    PERCENTILE = "percentile"  # Percentile value
    RATE = "rate"       # Rate per time period


class TimeGranularity(str, Enum):
    """Time granularity"""
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"


class ExperimentStatus(str, Enum):
    """A/B experiment status"""
    DRAFT = "draft"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class VariantStatus(str, Enum):
    """A/B variant status"""
    ACTIVE = "active"
    WINNER = "winner"
    LOSER = "loser"
    INCONCLUSIVE = "inconclusive"


@dataclass
class ReaderBehavior:
    """Reader behavior data"""
    user_id: int
    novel_id: int

    # Reading patterns
    chapters_read: int = 0
    chapters_completed: int = 0
    total_reading_time_minutes: int = 0
    avg_reading_speed_chapters_per_hour: float = 0.0

    # Engagement
    comments_count: int = 0
    likes_count: int = 0
    bookmarks_count: int = 0
    shares_count: int = 0

    # Timeline
    first_read_at: Optional[datetime] = None
    last_read_at: Optional[datetime] = None
    dropped_at: Optional[datetime] = None  # When user stopped reading

    # Drop-off analysis
    last_chapter_read: int = 0
    drop_off_point: Optional[int] = None  # Chapter where user dropped

    # Reading sessions
    reading_sessions_count: int = 0
    avg_session_duration_minutes: float = 0.0


@dataclass
class NovelPerformanceMetrics:
    """Novel performance metrics"""
    novel_id: int
    period_start: date
    period_end: date

    # Audience metrics
    total_views: int = 0
    unique_readers: int = 0
    new_readers: int = 0
    returning_readers: int = 0

    # Engagement metrics
    avg_reading_completion_rate: float = 0.0  # % who finish
    avg_chapters_read_per_reader: float = 0.0
    bookmark_rate: float = 0.0  # % who bookmark
    comment_rate: float = 0.0  # % who comment

    # Growth metrics
    views_growth_rate: float = 0.0
    readers_growth_rate: float = 0.0

    # Chapter performance
    top_chapters_by_views: List[Tuple[int, int]] = field(default_factory=list)
    drop_off_points: List[Tuple[int, int]] = field(default_factory=list)  # (chapter, drop_count)

    # Ranking
    genre_rank: Optional[int] = None
    overall_rank: Optional[int] = None


@dataclass
class AuthorPerformance:
    """Author performance metrics"""
    author_id: int
    period_start: date
    period_end: date

    # Productivity
    novels_published: int = 0
    chapters_written: int = 0
    total_words_written: int = 0
    avg_update_frequency_days: float = 0.0

    # Quality metrics
    avg_rating: float = 0.0
    avg_completion_rate: float = 0.0

    # Audience
    total_readers: int = 0
    total_views: int = 0
    total_followers: int = 0

    # Revenue
    total_revenue: Decimal = Decimal("0.00")
    avg_revenue_per_novel: Decimal = Decimal("0.00")

    # Engagement
    total_comments: int = 0
    total_bookmarks: int = 0


@dataclass
class ABExperiment:
    """A/B test experiment"""
    id: int
    name: str
    user_id: int
    description: str = ""
    novel_id: Optional[int] = None

    # Configuration
    variants: Dict[str, Dict[str, Any]] = field(default_factory=dict)  # variant_name: {config}
    traffic_allocation: Dict[str, float] = field(default_factory=dict)  # variant_name: percentage

    # Status
    status: ExperimentStatus = ExperimentStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None

    # Results
    winning_variant: Optional[str] = None
    confidence: float = 0.0
    significance: float = 0.0


@dataclass
class ABVariantMetrics:
    """A/B variant metrics"""
    experiment_id: int
    variant_name: str

    # Sample size
    participants: int = 0
    conversions: int = 0

    # Metrics
    conversion_rate: float = 0.0
    avg_revenue_per_user: Decimal = Decimal("0.00")
    avg_engagement_time: float = 0.0

    # Statistical
    confidence_interval: Tuple[float, float] = (0.0, 0.0)
    p_value: float = 1.0
    status: VariantStatus = VariantStatus.ACTIVE


@dataclass
class FunnelStage:
    """Funnel stage"""
    stage_name: str
    count: int = 0
    conversion_rate: float = 0.0  # % from previous stage
    overall_conversion_rate: float = 0.0  # % from initial stage


@dataclass
class FunnelAnalysis:
    """Funnel analysis results"""
    novel_id: int
    period_start: date
    period_end: date

    # Funnel stages
    stages: List[FunnelStage] = field(default_factory=list)

    # Insights
    biggest_drop_stage: Optional[str] = None
    biggest_drop_percentage: float = 0.0

    # Conversion paths
    common_paths: List[Tuple[List[str], int]] = field(default_factory=list)


@dataclass
class CohortAnalysis:
    """Cohort retention analysis"""
    cohort_date: date
    cohort_size: int

    # Retention by period
    retention_day_1: float = 0.0  # % retained after 1 day
    retention_day_7: float = 0.0  # % retained after 7 days
    retention_day_30: float = 0.0  # % retained after 30 days
    retention_day_90: float = 0.0  # % retained after 90 days

    # Churn
    churn_day_7: float = 0.0
    churn_day_30: float = 0.0


@dataclass
class PredictionResult:
    """Prediction result"""
    prediction_type: str  # "revenue", "trend", "churn"
    target_date: date
    predicted_value: float
    confidence_interval: Tuple[float, float]
    model_version: str = "1.0"

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)
    accuracy_score: float = 0.0


@dataclass
class CompetitiveInsight:
    """Competitive analysis insight"""
    novel_id: int
    competitor_novel_id: int
    competitor_novel_title: str

    # Comparison metrics
    views_comparison: float = 0.0  # % difference
    rating_comparison: float = 0.0
    completion_rate_comparison: float = 0.0
    update_frequency_comparison: float = 0.0

    # Strengths/weaknesses
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    opportunities: List[str] = field(default_factory=list)


class ReaderBehaviorAnalyzer:
    """
    Analyze reader behavior patterns

    Features:
    - Reading pattern analysis
    - Drop-off point detection
    - Engagement clustering
    - Session analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_reading_pattern(
        self,
        user_id: int,
        novel_id: int
    ) -> ReaderBehavior:
        """
        Analyze user's reading pattern

        Args:
            user_id: User ID
            novel_id: Novel ID

        Returns:
            Reader behavior data
        """
        # In production, query and analyze
        return ReaderBehavior(
            user_id=user_id,
            novel_id=novel_id
        )

    async def identify_drop_off_points(
        self,
        novel_id: int,
        threshold_percent: float = 0.5
    ) -> List[Tuple[int, int]]:
        """
        Identify chapters with high drop-off

        Args:
            novel_id: Novel ID
            threshold_percent: Drop-off threshold

        Returns:
            List of (chapter_number, drop_count)
        """
        # In production, analyze chapter completion
        return []

    async def calculate_reading_completion_rate(
        self,
        novel_id: int
    ) -> float:
        """
        Calculate novel completion rate

        Args:
            novel_id: Novel ID

        Returns:
            Completion rate (0-1)
        """
        # In production, calculate
        return 0.0


class NovelPerformanceAnalyzer:
    """
    Analyze novel performance

    Features:
    - Growth tracking
    - Ranking monitoring
    - Engagement metrics
    - Chapter performance
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_metrics(
        self,
        novel_id: int,
        period_start: date,
        period_end: date
    ) -> NovelPerformanceMetrics:
        """
        Calculate performance metrics

        Args:
            novel_id: Novel ID
            period_start: Period start
            period_end: Period end

        Returns:
            Performance metrics
        """
        # In production, calculate metrics
        return NovelPerformanceMetrics(
            novel_id=novel_id,
            period_start=period_start,
            period_end=period_end
        )

    async def get_growth_trends(
        self,
        novel_id: int,
        days: int = 30
    ) -> Dict[str, List[float]]:
        """
        Get growth trends over time

        Args:
            novel_id: Novel ID
            days: Number of days

        Returns:
            Trend data by metric
        """
        # In production, query and aggregate
        return {}

    async def compare_with_genre(
        self,
        novel_id: int
    ) -> Dict[str, float]:
        """
        Compare novel with genre average

        Args:
            novel_id: Novel ID

        Returns:
            Comparison metrics
        """
        # In production, calculate comparisons
        return {}


class AuthorDashboardAnalyzer:
    """
    Analyze author performance

    Features:
    - Productivity tracking
    - Quality metrics
    - Revenue analysis
    - Audience insights
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_author_dashboard(
        self,
        author_id: int,
        days: int = 30
    ) -> AuthorPerformance:
        """
        Get author dashboard data

        Args:
            author_id: Author ID
            days: Number of days

        Returns:
            Author performance metrics
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        # In production, aggregate data
        return AuthorPerformance(
            author_id=author_id,
            period_start=start_date,
            period_end=end_date
        )

    async def get_top_novels(
        self,
        author_id: int,
        metric: str = "views",
        limit: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Get author's top novels

        Args:
            author_id: Author ID
            metric: Metric to sort by
            limit: Max results

        Returns:
            List of (novel_id, metric_value)
        """
        # In production, query and sort
        return []


class ABTestingFramework:
    """
    A/B testing framework

    Features:
    - Experiment management
    - Variant allocation
    - Statistical analysis
    - Winner determination
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_experiment(
        self,
        user_id: int,
        name: str,
        variants: Dict[str, Dict[str, Any]],
        traffic_allocation: Dict[str, float],
        novel_id: Optional[int] = None
    ) -> ABExperiment:
        """
        Create A/B experiment

        Args:
            user_id: User ID
            name: Experiment name
            variants: Variant configurations
            traffic_allocation: Traffic split
            novel_id: Novel ID (optional)

        Returns:
            Created experiment
        """
        experiment = ABExperiment(
            id=0,
            name=name,
            user_id=user_id,
            novel_id=novel_id,
            variants=variants,
            traffic_allocation=traffic_allocation
        )

        # In production, save to database
        return experiment

    async def get_variant_metrics(
        self,
        experiment_id: int,
        variant_name: str
    ) -> ABVariantMetrics:
        """
        Get variant performance metrics

        Args:
            experiment_id: Experiment ID
            variant_name: Variant name

        Returns:
            Variant metrics
        """
        # In production, calculate metrics
        return ABVariantMetrics(
            experiment_id=experiment_id,
            variant_name=variant_name
        )

    async def analyze_experiment(
        self,
        experiment_id: int
    ) -> Dict[str, Any]:
        """
        Analyze experiment and determine winner

        Args:
            experiment_id: Experiment ID

        Returns:
            Analysis results
        """
        # Get all variants
        # Perform statistical tests
        # Determine winner

        return {
            "winner": None,
            "confidence": 0.0,
            "significance": 0.0,
            "recommendation": "inconclusive"
        }

    async def allocate_variant(
        self,
        experiment_id: int,
        user_id: int
    ) -> Optional[str]:
        """
        Allocate user to variant

        Args:
            experiment_id: Experiment ID
            user_id: User ID

        Returns:
            Variant name or None
        """
        # In production, implement allocation logic
        return None


class FunnelAnalyzer:
    """
    Analyze conversion funnels

    Features:
    - Funnel stage tracking
    - Drop-off analysis
    - Path analysis
    - Conversion optimization
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_funnel(
        self,
        novel_id: int,
        funnel_stages: List[str],
        period_start: date,
        period_end: date
    ) -> FunnelAnalysis:
        """
        Analyze conversion funnel

        Args:
            novel_id: Novel ID
            funnel_stages: Stage names
            period_start: Period start
            period_end: Period end

        Returns:
            Funnel analysis
        """
        # In production, calculate funnel metrics
        return FunnelAnalysis(
            novel_id=novel_id,
            period_start=period_start,
            period_end=period_end,
            stages=[
                FunnelStage(stage_name=stage)
                for stage in funnel_stages
            ]
        )

    async def identify_biggest_drop(
        self,
        funnel_analysis: FunnelAnalysis
    ) -> Optional[str]:
        """
        Identify stage with biggest drop-off

        Args:
            funnel_analysis: Funnel analysis

        Returns:
            Stage name
        """
        biggest_drop = None
        biggest_drop_pct = 0.0

        for i in range(len(funnel_analysis.stages) - 1):
            current = funnel_analysis.stages[i]
            next_stage = funnel_analysis.stages[i + 1]

            if current.count > 0:
                drop_pct = (current.count - next_stage.count) / current.count
                if drop_pct > biggest_drop_pct:
                    biggest_drop_pct = drop_pct
                    biggest_drop = next_stage.stage_name

        return biggest_drop


class RetentionAnalyzer:
    """
    Analyze user retention

    Features:
    - Cohort analysis
    - Retention curves
    - Churn prediction
    - Lifetime value
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def calculate_cohort_retention(
        self,
        cohort_date: date
    ) -> CohortAnalysis:
        """
        Calculate cohort retention

        Args:
            cohort_date: Cohort date

        Returns:
            Cohort analysis
        """
        # In production, calculate retention
        return CohortAnalysis(
            cohort_date=cohort_date,
            cohort_size=0
        )

    async def get_retention_curve(
        self,
        cohort_date: date,
        days: int = 90
    ) -> List[Tuple[int, float]]:
        """
        Get retention curve data

        Args:
            cohort_date: Cohort date
            days: Number of days

        Returns:
            List of (day, retention_rate)
        """
        # In production, calculate curve
        return []

    async def predict_churn(
        self,
        user_id: int
    ) -> Tuple[bool, float]:
        """
        Predict user churn

        Args:
            user_id: User ID

        Returns:
            (will_churn, probability)
        """
        # In production, run prediction model
        return False, 0.0


class PredictiveAnalytics:
    """
    Predictive analytics

    Features:
    - Revenue forecasting
    - Trend prediction
    - Anomaly detection
    - Growth projection
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def predict_revenue(
        self,
        novel_id: int,
        days_ahead: int = 30
    ) -> PredictionResult:
        """
        Predict future revenue

        Args:
            novel_id: Novel ID
            days_ahead: Days to predict

        Returns:
            Prediction result
        """
        target_date = date.today() + timedelta(days=days_ahead)

        # In production, run prediction model
        return PredictionResult(
            prediction_type="revenue",
            target_date=target_date,
            predicted_value=0.0,
            confidence_interval=(0.0, 0.0)
        )

    async def detect_anomalies(
        self,
        novel_id: int,
        metric: str,
        days_back: int = 30
    ) -> List[Tuple[date, float, str]]:
        """
        Detect anomalies in metrics

        Args:
            novel_id: Novel ID
            metric: Metric to analyze
            days_back: Days to look back

        Returns:
            List of (date, value, anomaly_type)
        """
        # In production, run anomaly detection
        return []

    async def forecast_growth(
        self,
        novel_id: int,
        days_ahead: int = 90
    ) -> List[Tuple[date, float, float, float]]:
        """
        Forecast growth

        Args:
            novel_id: Novel ID
            days_ahead: Days to forecast

        Returns:
            List of (date, predicted_value, lower_bound, upper_bound)
        """
        # In production, run forecasting model
        return []


class CompetitiveAnalyzer:
    """
    Competitive analysis

    Features:
    - Novel comparison
    - Benchmarking
    - Market positioning
    - Opportunity identification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def compare_with_competitors(
        self,
        novel_id: int,
        limit: int = 10
    ) -> List[CompetitiveInsight]:
        """
        Compare with competitor novels

        Args:
            novel_id: Novel ID
            limit: Max competitors

        Returns:
            Comparison insights
        """
        # In production, find and compare
        return []

    async def get_market_position(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Get market position

        Args:
            novel_id: Novel ID

        Returns:
            Market position data
        """
        # In production, calculate position
        return {}


class AnalyticsDashboard:
    """
    Main analytics system

    Features:
    - Unified analytics interface
    - Real-time dashboards
    - Custom reports
    - Data export
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.reader_behavior = ReaderBehaviorAnalyzer(db)
        self.novel_performance = NovelPerformanceAnalyzer(db)
        self.author_dashboard = AuthorDashboardAnalyzer(db)
        self.ab_testing = ABTestingFramework(db)
        self.funnel = FunnelAnalyzer(db)
        self.retention = RetentionAnalyzer(db)
        self.predictive = PredictiveAnalytics(db)
        self.competitive = CompetitiveAnalyzer(db)

    async def get_novel_overview(
        self,
        novel_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get novel overview dashboard

        Args:
            novel_id: Novel ID
            days: Number of days

        Returns:
            Dashboard data
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        # Gather metrics from all analyzers
        performance = await self.novel_performance.calculate_metrics(
            novel_id, start_date, end_date
        )

        drop_offs = await self.reader_behavior.identify_drop_off_points(novel_id)

        return {
            "period_start": start_date,
            "period_end": end_date,
            "performance": performance,
            "drop_off_points": drop_offs,
            "growth_trends": await self.novel_performance.get_growth_trends(novel_id, days)
        }

    async def get_author_dashboard(
        self,
        author_id: int,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get author dashboard

        Args:
            author_id: Author ID
            days: Number of days

        Returns:
            Dashboard data
        """
        performance = await self.author_dashboard.get_author_dashboard(author_id, days)
        top_novels = await self.author_dashboard.get_top_novels(author_id)

        return {
            "performance": performance,
            "top_novels": top_novels
        }

    async def create_ab_test(
        self,
        user_id: int,
        name: str,
        variants: Dict[str, Dict[str, Any]],
        traffic_allocation: Dict[str, float],
        novel_id: Optional[int] = None
    ) -> ABExperiment:
        """
        Create A/B test

        Args:
            user_id: User ID
            name: Test name
            variants: Test variants
            traffic_allocation: Traffic split
            novel_id: Novel ID

        Returns:
            Created experiment
        """
        return await self.ab_testing.create_experiment(
            user_id=user_id,
            name=name,
            variants=variants,
            traffic_allocation=traffic_allocation,
            novel_id=novel_id
        )

    async def analyze_conversion_funnel(
        self,
        novel_id: int,
        days: int = 30
    ) -> FunnelAnalysis:
        """
        Analyze conversion funnel

        Args:
            novel_id: Novel ID
            days: Number of days

        Returns:
            Funnel analysis
        """
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        stages = [
            "views",  # Users who viewed novel
            "read_chapter_1",  # Users who read chapter 1
            "read_chapter_5",  # Users who read chapter 5
            "bookmarked",  # Users who bookmarked
            "subscribed"  # Users who subscribed/paid
        ]

        return await self.funnel.analyze_funnel(
            novel_id, stages, start_date, end_date
        )

    async def get_retention_analysis(
        self,
        cohort_date: date
    ) -> CohortAnalysis:
        """
        Get retention analysis

        Args:
            cohort_date: Cohort date

        Returns:
            Retention analysis
        """
        return await self.retention.calculate_cohort_retention(cohort_date)

    async def predict_future_performance(
        self,
        novel_id: int,
        days_ahead: int = 30
    ) -> Dict[str, Any]:
        """
        Predict future performance

        Args:
            novel_id: Novel ID
            days_ahead: Days to predict

        Returns:
            Predictions
        """
        revenue_prediction = await self.predictive.predict_revenue(novel_id, days_ahead)
        anomalies = await self.predictive.detect_anomalies(novel_id, "views", 30)
        forecast = await self.predictive.forecast_growth(novel_id, days_ahead)

        return {
            "revenue": revenue_prediction,
            "anomalies": anomalies,
            "forecast": forecast
        }

    async def get_competitive_insights(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Get competitive insights

        Args:
            novel_id: Novel ID

        Returns:
            Competitive analysis
        """
        comparisons = await self.competitive.compare_with_competitors(novel_id)
        position = await self.competitive.get_market_position(novel_id)

        return {
            "comparisons": comparisons,
            "market_position": position
        }
