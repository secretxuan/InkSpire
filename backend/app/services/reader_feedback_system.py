"""
Reader Feedback Integration System

This module collects, analyzes, and aggregates reader feedback
to help authors understand audience preferences and improve content.

Key features:
- Multi-dimensional feedback collection (rating, comment, tags)
- Sentiment analysis on reader comments
- Chapter popularity ranking
- Reader preference insights
- Trend analysis over time
- Author engagement tools

Round 205: 读者反馈整合系统
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import re
import logging
from collections import defaultdict, Counter
from statistics import mean, median

logger = logging.getLogger(__name__)


class SentimentType(str, Enum):
    """Sentiment types"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class FeedbackTag(str, Enum):
    """Common feedback tags"""
    EXCITING = "exciting"  # 刺激
    MOVING = "moving"  # 感人
    SUSPENSEFUL = "suspenseful"  # 悬疑
    ROMANTIC = "romantic"  # 浪漫
    HUMOROUS = "humorous"  # 幽默
    THOUGHT_PROVOKING = "thought_provoking"  # 深刻
    WELL_WRITTEN = "well_written"  # 文笔好
    FAST_PACED = "fast_paced"  # 节奏快
    SLOW_PACED = "slow_paced"  # 节奏慢
    CHARACTER_DRIVEN = "character_driven"  # 角色驱动
    PLOT_DRIVEN = "plot_driven"  # 情节驱动
    CLIFFHANGER = "cliffhanger"  # 悬念结尾
    EMOTIONAL = "emotional"  # 情感丰富
    BORING = "boring"  # 无聊
    CONFUSING = "confusing"  # 混乱


@dataclass
class ReaderFeedback:
    """Individual reader feedback"""
    chapter_number: int
    reader_id: str
    rating: int  # 1-5

    # Text feedback
    comment: str = ""

    # Tags
    tags: List[str] = field(default_factory=list)

    # Reading behavior
    reading_time: float = 0.0  # seconds
    would_recommend: bool = False

    # Metadata
    timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validate rating"""
        if not 1 <= self.rating <= 5:
            raise ValueError(f"Rating must be 1-5, got {self.rating}")


@dataclass
class SentimentAnalysis:
    """Sentiment analysis result"""
    sentiment: SentimentType
    confidence: float  # 0-1
    intensity: float  # 0-1

    # Details
    key_emotions: List[str] = field(default_factory=list)
    aspects: Dict[str, str] = field(default_factory=dict)  # aspect -> sentiment

    # Keywords
    positive_keywords: List[str] = field(default_factory=list)
    negative_keywords: List[str] = field(default_factory=list)


@dataclass
class ChapterPopularity:
    """Chapter popularity metrics"""
    chapter_number: int

    # Ratings
    avg_rating: float = 0.0
    rating_distribution: Dict[int, int] = field(default_factory=dict)

    # Feedback counts
    total_feedbacks: int = 0
    positive_count: int = 0
    neutral_count: int = 0
    negative_count: int = 0
    positive_ratio: float = 0.0

    # Engagement
    avg_reading_time: float = 0.0
    completion_rate: float = 0.0
    recommend_ratio: float = 0.0

    # Tags
    top_tags: List[Tuple[str, int]] = field(default_factory=list)  # (tag, count)

    # Overall score
    popularity_score: float = 0.0


@dataclass
class FeedbackInsights:
    """Comprehensive feedback insights"""
    total_chapters: int
    total_feedbacks: int
    total_readers: int

    # Overall ratings
    avg_rating: float = 0.0
    median_rating: float = 0.0
    rating_distribution: Dict[int, int] = field(default_factory=dict)

    # Popularity rankings
    most_popular_chapters: List[Tuple[int, float]] = field(default_factory=list)  # (chapter, score)
    least_popular_chapters: List[Tuple[int, float]] = field(default_factory=list)

    # Reader preferences
    reader_tags: List[Tuple[str, int]] = field(default_factory=list)  # (tag, count)
    common_themes: List[str] = field(default_factory=list)

    # Sentiment analysis
    sentiment_distribution: Dict[str, int] = field(default_factory=dict)
    avg_sentiment_confidence: float = 0.0

    # Improvement suggestions
    improvement_suggestions: List[str] = field(default_factory=list)

    # Trend analysis
    trend_analysis: Dict[str, Any] = field(default_factory=dict)

    # Time-based analysis
    feedback_timeline: List[Dict[str, Any]] = field(default_factory=list)


class FeedbackCollector:
    """Collect reader feedback"""

    def __init__(self):
        """Initialize FeedbackCollector"""
        self.feedbacks: List[ReaderFeedback] = []

    def collect_feedback(
        self,
        chapter_number: int,
        reader_id: str,
        rating: int,
        comment: str = "",
        tags: Optional[List[str]] = None,
        reading_time: float = 0.0,
        would_recommend: bool = False
    ) -> ReaderFeedback:
        """Collect feedback from reader"""
        feedback = ReaderFeedback(
            chapter_number=chapter_number,
            reader_id=reader_id,
            rating=rating,
            comment=comment,
            tags=tags or [],
            reading_time=reading_time,
            would_recommend=would_recommend
        )

        self.feedbacks.append(feedback)
        logger.info(f"Collected feedback from {reader_id} for chapter {chapter_number}")

        return feedback

    def get_feedbacks_for_chapter(self, chapter_number: int) -> List[ReaderFeedback]:
        """Get all feedbacks for a chapter"""
        return [f for f in self.feedbacks if f.chapter_number == chapter_number]

    def get_feedbacks_from_reader(self, reader_id: str) -> List[ReaderFeedback]:
        """Get all feedbacks from a reader"""
        return [f for f in self.feedbacks if f.reader_id == reader_id]

    def get_recent_feedbacks(self, hours: int = 24) -> List[ReaderFeedback]:
        """Get recent feedbacks within time window"""
        cutoff = datetime.now() - timedelta(hours=hours)
        return [f for f in self.feedbacks if f.timestamp >= cutoff]


class SentimentAnalyzer:
    """Analyze sentiment in reader comments"""

    def __init__(self):
        """Initialize SentimentAnalyzer"""
        # Positive words
        self.positive_words = [
            '好', '棒', '优秀', '精彩', '喜欢', '爱', '太棒了', '完美',
            '感人', '深刻', '优美', '出色', '卓越', '杰出', '精彩',
            '激动', '兴奋', '开心', '快乐', '满意', '赞', '牛',
            '震撼', '惊艳', '美妙', '漂亮', '精彩绝伦', '爱不释手'
        ]

        # Negative words
        self.negative_words = [
            '差', '不好', '糟糕', '失望', '讨厌', '无聊', '枯燥',
            '混乱', '糟糕透顶', '烂', '垃圾', '差劲', '拙劣',
            '失望', '遗憾', '不满', '抱怨', '批评', '难看',
            '无聊至极', '看不下去', '浪费时间'
        ]

        # Emotion indicators
        self.emotion_patterns = {
            'exciting': ['刺激', '紧张', '激动', '惊险', '热血'],
            'moving': ['感动', '泪目', '催泪', '温暖', '感人'],
            'romantic': ['浪漫', '甜蜜', '温馨', '深情'],
            'humorous': ['搞笑', '幽默', '有趣', '好笑', '轻松'],
            'dark': ['黑暗', '压抑', '沉重', '阴森']
        }

        # Aspect patterns
        self.aspect_patterns = {
            'plot': ['情节', '剧情', '故事', '发展', '转折'],
            'character': ['角色', '人物', '主角', '性格', '塑造'],
            'writing': ['文笔', '描写', '叙述', '语言', '文字'],
            'pacing': ['节奏', '速度', '快慢', '拖沓', '紧凑'],
            'ending': ['结尾', '结局', '结束', '收尾']
        }

    def analyze_sentiment(self, comment: str) -> SentimentAnalysis:
        """Analyze sentiment of comment"""
        if not comment or not comment.strip():
            return SentimentAnalysis(
                sentiment=SentimentType.NEUTRAL,
                confidence=0.0,
                intensity=0.0
            )

        # Count positive and negative words
        positive_count = sum(1 for word in self.positive_words if word in comment)
        negative_count = sum(1 for word in self.negative_words if word in comment)

        # Determine sentiment
        total_sentiment_words = positive_count + negative_count

        if total_sentiment_words == 0:
            sentiment = SentimentType.NEUTRAL
            confidence = 0.5
            intensity = 0.0
        elif positive_count > negative_count:
            sentiment = SentimentType.POSITIVE
            confidence = min(1.0, positive_count / total_sentiment_words + 0.3)
            intensity = min(1.0, positive_count / 10.0)
        elif negative_count > positive_count:
            sentiment = SentimentType.NEGATIVE
            confidence = min(1.0, negative_count / total_sentiment_words + 0.3)
            intensity = min(1.0, negative_count / 10.0)
        else:
            sentiment = SentimentType.NEUTRAL
            confidence = 0.6
            intensity = min(1.0, total_sentiment_words / 10.0)

        # Extract key emotions
        key_emotions = self._extract_emotions(comment)

        # Analyze aspects
        aspects = self._analyze_aspects(comment)

        # Extract keywords
        positive_keywords = [word for word in self.positive_words if word in comment]
        negative_keywords = [word for word in self.negative_words if word in comment]

        return SentimentAnalysis(
            sentiment=sentiment,
            confidence=confidence,
            intensity=intensity,
            key_emotions=key_emotions,
            aspects=aspects,
            positive_keywords=positive_keywords,
            negative_keywords=negative_keywords
        )

    def _extract_emotions(self, comment: str) -> List[str]:
        """Extract emotions from comment"""
        emotions = []

        for emotion, patterns in self.emotion_patterns.items():
            if any(pattern in comment for pattern in patterns):
                emotions.append(emotion)

        return emotions

    def _analyze_aspects(self, comment: str) -> Dict[str, str]:
        """Analyze sentiment by aspect"""
        aspects = {}

        for aspect, patterns in self.aspect_patterns.items():
            if any(pattern in comment for pattern in patterns):
                # Simple aspect sentiment detection
                aspect_sentiment = self._detect_aspect_sentiment(comment, aspect)
                aspects[aspect] = aspect_sentiment

        return aspects

    def _detect_aspect_sentiment(self, comment: str, aspect: str) -> str:
        """Detect sentiment for specific aspect"""
        # Find aspect context
        aspect_patterns = self.aspect_patterns[aspect]
        for pattern in aspect_patterns:
            if pattern in comment:
                # Check words around the aspect
                idx = comment.find(pattern)
                context = comment[max(0, idx-10):idx+20]

                # Count positive/negative in context
                positive_count = sum(1 for word in self.positive_words if word in context)
                negative_count = sum(1 for word in self.negative_words if word in context)

                if positive_count > negative_count:
                    return "positive"
                elif negative_count > positive_count:
                    return "negative"
                else:
                    return "neutral"

        return "neutral"


class FeedbackAggregator:
    """Aggregate feedback statistics"""

    def __init__(self):
        """Initialize FeedbackAggregator"""
        self.sentiment_analyzer = SentimentAnalyzer()

    def calculate_chapter_popularity(
        self,
        chapter_number: int,
        feedbacks: List[ReaderFeedback]
    ) -> ChapterPopularity:
        """Calculate popularity metrics for a chapter"""
        if not feedbacks:
            return ChapterPopularity(chapter_number=chapter_number)

        # Rating statistics
        ratings = [f.rating for f in feedbacks]
        avg_rating = mean(ratings)
        rating_distribution = Counter(ratings)

        # Count by sentiment
        sentiment_counts = defaultdict(int)
        for feedback in feedbacks:
            sentiment = self.sentiment_analyzer.analyze_sentiment(feedback.comment)
            sentiment_counts[sentiment.sentiment.value] += 1

        total = len(feedbacks)
        positive_ratio = sentiment_counts['positive'] / total if total > 0 else 0.0

        # Engagement metrics
        reading_times = [f.reading_time for f in feedbacks if f.reading_time > 0]
        avg_reading_time = mean(reading_times) if reading_times else 0.0

        recommend_ratio = sum(1 for f in feedbacks if f.would_recommend) / total if total > 0 else 0.0

        # Tag analysis
        tag_counts = Counter()
        for feedback in feedbacks:
            tag_counts.update(feedback.tags)

        top_tags = tag_counts.most_common(5)

        # Calculate popularity score (weighted)
        popularity_score = (
            avg_rating * 0.4 +  # Rating
            positive_ratio * 30.0 +  # Sentiment
            recommend_ratio * 20.0 +  # Recommendation
            min(1.0, len(feedbacks) / 10.0) * 10.0  # Engagement
        )

        return ChapterPopularity(
            chapter_number=chapter_number,
            avg_rating=avg_rating,
            rating_distribution=dict(rating_distribution),
            total_feedbacks=total,
            positive_count=sentiment_counts['positive'],
            neutral_count=sentiment_counts['neutral'],
            negative_count=sentiment_counts['negative'],
            positive_ratio=positive_ratio,
            avg_reading_time=avg_reading_time,
            completion_rate=1.0,  # Placeholder
            recommend_ratio=recommend_ratio,
            top_tags=top_tags,
            popularity_score=popularity_score
        )

    def aggregate_insights(
        self,
        feedbacks: List[ReaderFeedback],
        chapter_popularities: Dict[int, ChapterPopularity]
    ) -> FeedbackInsights:
        """Generate comprehensive insights"""
        if not feedbacks:
            return FeedbackInsights(
                total_chapters=len(chapter_popularities),
                total_feedbacks=0,
                total_readers=0
            )

        total_chapters = len(chapter_popularities)
        total_feedbacks = len(feedbacks)
        unique_readers = len(set(f.reader_id for f in feedbacks))

        # Rating statistics
        ratings = [f.rating for f in feedbacks]
        avg_rating = mean(ratings)
        median_rating = median(ratings)
        rating_distribution = dict(Counter(ratings))

        # Popularity rankings
        popularity_scores = [(ch, pop.popularity_score)
                           for ch, pop in chapter_popularities.items()]
        popularity_scores.sort(key=lambda x: x[1], reverse=True)

        most_popular = popularity_scores[:5] if len(popularity_scores) >= 5 else popularity_scores
        least_popular = popularity_scores[-5:] if len(popularity_scores) >= 5 else popularity_scores
        least_popular.reverse()  # Show least popular first

        # Reader preferences
        tag_counts = Counter()
        for feedback in feedbacks:
            tag_counts.update(feedback.tags)

        reader_tags = tag_counts.most_common(10)

        # Extract common themes from comments
        common_themes = self._extract_common_themes(feedbacks)

        # Sentiment analysis
        sentiment_distribution = defaultdict(int)
        total_confidence = 0.0

        for feedback in feedbacks:
            sentiment = self.sentiment_analyzer.analyze_sentiment(feedback.comment)
            sentiment_distribution[sentiment.sentiment.value] += 1
            total_confidence += sentiment.confidence

        avg_sentiment_confidence = total_confidence / total_feedbacks if total_feedbacks > 0 else 0.0

        # Generate improvement suggestions
        improvement_suggestions = self._generate_improvement_suggestions(
            chapter_popularities, sentiment_distribution
        )

        # Trend analysis
        trend_analysis = self._analyze_trends(feedbacks, chapter_popularities)

        # Timeline
        feedback_timeline = self._build_feedback_timeline(feedbacks)

        return FeedbackInsights(
            total_chapters=total_chapters,
            total_feedbacks=total_feedbacks,
            total_readers=unique_readers,
            avg_rating=avg_rating,
            median_rating=median_rating,
            rating_distribution=rating_distribution,
            most_popular_chapters=most_popular,
            least_popular_chapters=least_popular,
            reader_tags=list(reader_tags),
            common_themes=common_themes,
            sentiment_distribution=dict(sentiment_distribution),
            avg_sentiment_confidence=avg_sentiment_confidence,
            improvement_suggestions=improvement_suggestions,
            trend_analysis=trend_analysis,
            feedback_timeline=feedback_timeline
        )

    def _extract_common_themes(self, feedbacks: List[ReaderFeedback]) -> List[str]:
        """Extract common themes from comments"""
        # Collect all comments
        comments = [f.comment for f in feedbacks if f.comment]

        # Simple keyword extraction (top frequent meaningful words)
        word_counts = Counter()

        # Keywords to track
        keywords = [
            '情节', '剧情', '角色', '人物', '文笔', '节奏',
            '结局', '结尾', '悬念', '反转', '高潮', '情感',
            '爱情', '友情', '成长', '冲突', '悬疑', '惊悚'
        ]

        for comment in comments:
            for keyword in keywords:
                if keyword in comment:
                    word_counts[keyword] += 1

        # Return top themes
        return [word for word, count in word_counts.most_common(10)]

    def _generate_improvement_suggestions(
        self,
        chapter_popularities: Dict[int, ChapterPopularity],
        sentiment_distribution: Dict[str, int]
    ) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []

        if not chapter_popularities:
            return suggestions

        # Check rating distribution
        low_rated_chapters = [ch for ch, pop in chapter_popularities.items()
                            if pop.avg_rating < 3.0]

        if low_rated_chapters:
            suggestions.append(
                f"章节 {', '.join(map(str, low_rated_chapters))} 评分较低，建议检查内容质量"
            )

        # Check sentiment
        if sentiment_distribution.get('negative', 0) > sentiment_distribution.get('positive', 0):
            suggestions.append("负面反馈较多，建议关注读者批评的方面")

        # Check engagement
        low_engagement = [ch for ch, pop in chapter_popularities.items()
                         if pop.total_feedbacks < 3]

        if low_engagement:
            suggestions.append(
                f"章节 {', '.join(map(str, low_engagement))} 反馈较少，可能需要提升吸引力"
            )

        # Check completion
        low_recommend = [ch for ch, pop in chapter_popularities.items()
                       if pop.recommend_ratio < 0.5 and pop.total_feedbacks >= 5]

        if low_recommend:
            suggestions.append(
                f"章节 {', '.join(map(str, low_recommend))} 推荐率较低，建议分析原因"
            )

        return suggestions

    def _analyze_trends(
        self,
        feedbacks: List[ReaderFeedback],
        chapter_popularities: Dict[int, ChapterPopularity]
    ) -> Dict[str, Any]:
        """Analyze feedback trends"""
        trends = {}

        if not feedbacks:
            return trends

        # Rating trend by chapter
        chapters_sorted = sorted(chapter_popularities.keys())
        ratings_by_chapter = [chapter_popularities[ch].avg_rating for ch in chapters_sorted]

        if len(ratings_by_chapter) >= 2:
            # Simple trend detection
            first_half = mean(ratings_by_chapter[:len(ratings_by_chapter)//2])
            second_half = mean(ratings_by_chapter[len(ratings_by_chapter)//2:])

            if second_half > first_half + 0.3:
                trends['rating_trend'] = 'improving'
            elif second_half < first_half - 0.3:
                trends['rating_trend'] = 'declining'
            else:
                trends['rating_trend'] = 'stable'

        # Engagement trend
        feedback_counts_by_chapter = [chapter_popularities[ch].total_feedbacks
                                     for ch in chapters_sorted]

        if len(feedback_counts_by_chapter) >= 2:
            first_half = mean(feedback_counts_by_chapter[:len(feedback_counts_by_chapter)//2])
            second_half = mean(feedback_counts_by_chapter[len(feedback_counts_by_chapter)//2:])

            if second_half > first_half * 1.2:
                trends['engagement_trend'] = 'increasing'
            elif second_half < first_half * 0.8:
                trends['engagement_trend'] = 'decreasing'
            else:
                trends['engagement_trend'] = 'stable'

        return trends

    def _build_feedback_timeline(self, feedbacks: List[ReaderFeedback]) -> List[Dict[str, Any]]:
        """Build feedback timeline"""
        if not feedbacks:
            return []

        # Group by day
        timeline_dict = defaultdict(lambda: {'count': 0, 'avg_rating': 0.0, 'ratings': []})

        for feedback in feedbacks:
            date_key = feedback.timestamp.strftime('%Y-%m-%d')
            timeline_dict[date_key]['count'] += 1
            timeline_dict[date_key]['ratings'].append(feedback.rating)

        # Convert to list and calculate averages
        timeline = []
        for date, data in sorted(timeline_dict.items()):
            timeline.append({
                'date': date,
                'count': data['count'],
                'avg_rating': mean(data['ratings']) if data['ratings'] else 0.0
            })

        return timeline


class ReaderFeedbackSystem:
    """Main entry point for reader feedback system"""

    def __init__(self):
        """Initialize ReaderFeedbackSystem"""
        self.collector = FeedbackCollector()
        self.aggregator = FeedbackAggregator()
        self.chapter_popularities: Dict[int, ChapterPopularity] = {}

    def submit_feedback(
        self,
        chapter_number: int,
        reader_id: str,
        rating: int,
        comment: str = "",
        tags: Optional[List[str]] = None,
        reading_time: float = 0.0,
        would_recommend: bool = False
    ) -> ReaderFeedback:
        """Submit feedback from reader"""
        feedback = self.collector.collect_feedback(
            chapter_number=chapter_number,
            reader_id=reader_id,
            rating=rating,
            comment=comment,
            tags=tags,
            reading_time=reading_time,
            would_recommend=would_recommend
        )

        # Recalculate chapter popularity
        self._update_chapter_popularity(chapter_number)

        return feedback

    def get_chapter_popularity(self, chapter_number: int) -> Optional[ChapterPopularity]:
        """Get popularity metrics for a chapter"""
        return self.chapter_popularities.get(chapter_number)

    def get_top_chapters(self, n: int = 5) -> List[Tuple[int, float]]:
        """Get top N chapters by popularity"""
        scores = [(ch, pop.popularity_score) for ch, pop in self.chapter_popularities.items()]
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:n]

    def get_insights(self) -> FeedbackInsights:
        """Get comprehensive feedback insights"""
        feedbacks = self.collector.feedbacks
        insights = self.aggregator.aggregate_insights(feedbacks, self.chapter_popularities)
        return insights

    def analyze_comment_sentiment(self, comment: str) -> SentimentAnalysis:
        """Analyze sentiment of a comment"""
        return self.aggregator.sentiment_analyzer.analyze_sentiment(comment)

    def get_reader_feedback_summary(self, reader_id: str) -> Dict[str, Any]:
        """Get feedback summary for a reader"""
        feedbacks = self.collector.get_feedbacks_from_reader(reader_id)

        if not feedbacks:
            return {
                'total_feedbacks': 0,
                'avg_rating': 0.0,
                'chapters_reviewed': []
            }

        ratings = [f.rating for f in feedbacks]
        avg_rating = mean(ratings)

        return {
            'total_feedbacks': len(feedbacks),
            'avg_rating': avg_rating,
            'chapters_reviewed': [f.chapter_number for f in feedbacks],
            'comments': [f.comment for f in feedbacks if f.comment]
        }

    def _update_chapter_popularity(self, chapter_number: int):
        """Update popularity metrics for a chapter"""
        feedbacks = self.collector.get_feedbacks_for_chapter(chapter_number)
        popularity = self.aggregator.calculate_chapter_popularity(chapter_number, feedbacks)
        self.chapter_popularities[chapter_number] = popularity

    def get_recent_activity(self, hours: int = 24) -> Dict[str, Any]:
        """Get recent activity summary"""
        recent = self.collector.get_recent_feedbacks(hours)

        if not recent:
            return {
                'count': 0,
                'avg_rating': 0.0,
                'chapters': []
            }

        ratings = [f.rating for f in recent]
        avg_rating = mean(ratings)

        return {
            'count': len(recent),
            'avg_rating': avg_rating,
            'chapters': list(set(f.chapter_number for f in recent))
        }
