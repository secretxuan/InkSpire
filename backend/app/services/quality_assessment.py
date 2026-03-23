"""
Quality Assessment and Progress Tracking System

This system provides comprehensive quality evaluation of generated content
and real-time progress tracking for generation tasks.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import re
from collections import Counter

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func


@dataclass
class QualityScore:
    """Quality score for generated content"""
    overall_score: float  # 0-5 scale
    coherence: float  # Plot coherence and consistency
    engagement: float  # How engaging the content is
    grammar: float  # Grammar and spelling
    style_consistency: float  # Writing style consistency
    genre_appropriateness: float  # How well it fits the genre

    def is_valid(self) -> bool:
        """Check if all scores are in valid range (0-5)"""
        scores = [
            self.overall_score,
            self.coherence,
            self.engagement,
            self.grammar,
            self.style_consistency,
            self.genre_appropriateness
        ]
        return all(0 <= s <= 5 for s in scores)


@dataclass
class QualityMetrics:
    """Detailed quality metrics"""
    text: str
    word_count: int = field(init=False)
    sentence_count: int = field(init=False)
    avg_sentence_length: float = field(init=False)
    repetition_score: float = field(init=False)
    vocabulary_richness: float = field(init=False)

    def __post_init__(self):
        self.word_count = len(self.text.split())
        self.sentence_count = len(re.findall(r'[.!?]+', self.text))
        self.avg_sentence_length = self.word_count / self.sentence_count if self.sentence_count > 0 else 0
        self.repetition_score = self._calculate_repetition()
        self.vocabulary_richness = self._calculate_vocabulary_richness()

    def _calculate_repetition(self) -> float:
        """Calculate repetition score (0-1, higher = more repetition)"""
        words = self.text.lower().split()
        if len(words) < 2:
            return 0.0

        word_counts = Counter(words)
        # Count words that appear 3+ times
        repeated = sum(1 for count in word_counts.values() if count >= 3)
        return repeated / len(words)

    def _calculate_vocabulary_richness(self) -> float:
        """Calculate vocabulary richness (unique words / total words)"""
        words = self.text.lower().split()
        if len(words) == 0:
            return 0.0

        unique_words = len(set(words))
        return unique_words / len(words)


@dataclass
class GenerationProgress:
    """Progress tracking for generation tasks"""
    task_id: str
    task_type: str  # chapter_generation, outline_generation, etc.
    current_step: int
    total_steps: int
    percentage: float
    status: str  # pending, in_progress, completed, failed
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    checkpoints: List[Dict[str, Any]] = field(default_factory=list)

    def update_percentage(self):
        """Update percentage based on current/total steps"""
        if self.total_steps > 0:
            self.percentage = (self.current_step / self.total_steps) * 100

    def add_checkpoint(self, step: int, message: str):
        """Add a progress checkpoint"""
        self.checkpoints.append({
            "step": step,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        })


class QualityAssessment:
    """
    Assess quality of generated content

    Features:
    - Multi-dimensional scoring (coherence, engagement, grammar, etc.)
    - Genre-specific evaluation
    - Improvement suggestions
    - Calibration based on user feedback
    """

    def __init__(self):
        self.genre_keywords = {
            "fantasy": ["magic", "wizard", "spell", "dragon", "sword", "quest", "realm"],
            "romance": ["love", "heart", "feel", "emotion", "relationship", "romantic"],
            "scifi": ["technology", "future", "space", "robot", "AI", "science", "ship"],
            "wuxia": ["martial", "arts", "cultivation", "sect", "master", "qi", "technique"],
            "mystery": ["clue", "mystery", "detect", "suspect", "evidence", "crime", "solve"],
            "urban": ["city", "work", "modern", "life", "career", "office", "business"]
        }

    def assess_quality(
        self,
        text: str,
        genre: Optional[str] = None
    ) -> QualityScore:
        """
        Perform complete quality assessment

        Args:
            text: Generated content
            genre: Optional genre for genre-specific evaluation

        Returns:
            QualityScore with all dimensions
        """
        coherence = self.assess_coherence(text)
        engagement = self.assess_engagement(text)
        grammar = self.assess_grammar(text)
        style = self.assess_style_consistency(text)
        genre_score = self.assess_genre_appropriateness(text, genre) if genre else 4.0

        # Calculate overall score (weighted average)
        overall = (
            coherence * 0.25 +
            engagement * 0.25 +
            grammar * 0.20 +
            style * 0.15 +
            genre_score * 0.15
        )

        return QualityScore(
            overall_score=round(overall, 2),
            coherence=round(coherence, 2),
            engagement=round(engagement, 2),
            grammar=round(grammar, 2),
            style_consistency=round(style, 2),
            genre_appropriateness=round(genre_score, 2)
        )

    def assess_coherence(self, text: str) -> float:
        """
        Assess text coherence

        Args:
            text: Text to assess

        Returns:
            Coherence score (0-5)
        """
        metrics = QualityMetrics(text)

        score = 3.0  # Base score

        # Good sentence length (10-25 words)
        if 10 <= metrics.avg_sentence_length <= 25:
            score += 0.5
        elif metrics.avg_sentence_length > 30:
            score -= 0.3

        # Low repetition is good
        if metrics.repetition_score < 0.1:
            score += 0.5
        elif metrics.repetition_score > 0.3:
            score -= 0.5

        # Good vocabulary richness
        if metrics.vocabulary_richness > 0.6:
            score += 0.5

        # Check for coherence markers (transitions, etc.)
        transition_words = ["however", "therefore", "meanwhile", "furthermore", "consequently"]
        transition_count = sum(1 for word in transition_words if word in text.lower())
        if transition_count > 0:
            score += min(transition_count * 0.1, 0.5)

        return min(max(score, 0), 5)

    def assess_engagement(self, text: str) -> float:
        """
        Assess how engaging the text is

        Args:
            text: Text to assess

        Returns:
            Engagement score (0-5)
        """
        score = 3.0  # Base score

        # Check for engagement indicators
        engaging_patterns = [
            r'!',  # Exclamation marks show excitement
            r'\?',  # Questions create engagement
            r'Suddenly|Unexpected|Shock|Surprise',  # Unexpected events
            r'quickly|rapidly|instantly',  # Fast pacing
            r'felt|emotions|heart|soul',  # Emotional content
        ]

        for pattern in engaging_patterns:
            matches = len(re.findall(pattern, text, re.IGNORECASE))
            score += min(matches * 0.1, 0.5)

        # Check sentence variety (mix of short and long)
        sentences = re.split(r'[.!?]+', text)
        if len(sentences) > 1:
            lengths = [len(s.split()) for s in sentences if s.strip()]
            if lengths:
                length_variance = max(lengths) - min(lengths)
                if length_variance > 10:
                    score += 0.3  # Good variety

        # Check dialogue presence (increases engagement)
        dialogue_count = len(re.findall(r'"[^"]*"', text))
        if dialogue_count > 0:
            score += min(dialogue_count * 0.1, 0.5)

        return min(max(score, 0), 5)

    def assess_grammar(self, text: str) -> float:
        """
        Assess grammar quality

        Args:
            text: Text to assess

        Returns:
            Grammar score (0-5)
        """
        score = 5.0  # Start with perfect score

        # Check for common errors
        errors = []

        # Sentence fragments (no ending punctuation)
        sentences = text.split('. ')
        for sentence in sentences:
            if sentence and not sentence[0].isupper():
                errors.append(0.1)

        # Double spaces
        double_spaces = text.count('  ')
        score -= min(double_spaces * 0.05, 0.5)

        # Very short sentences (< 3 words) might be fragments
        short_sentences = [s for s in sentences if len(s.split()) < 3 and s]
        score -= min(len(short_sentences) * 0.1, 0.5)

        # Very long sentences (> 50 words) might be run-ons
        long_sentences = [s for s in sentences if len(s.split()) > 50 and s]
        score -= min(len(long_sentences) * 0.1, 0.5)

        return max(score, 0)

    def assess_style_consistency(self, text: str) -> float:
        """
        Assess writing style consistency

        Args:
            text: Text to assess

        Returns:
            Style consistency score (0-5)
        """
        score = 4.0  # Base score

        # Check for consistent capitalization
        sentences = re.split(r'[.!?]+', text)
        inconsistent_caps = sum(1 for s in sentences if s.strip() and not s[0].isupper())

        if inconsistent_caps > 0:
            score -= min(inconsistent_caps * 0.2, 1.0)

        # Check for consistent dialogue tagging
        dialogue_tags = re.findall(r'"[^"]*"\s*(said|asked|replied|shouted|whispered)', text, re.IGNORECASE)
        if dialogue_tags:
            # Check if tags are consistently used
            tag_verbs = [tag.lower() for _, tag in dialogue_tags]
            unique_tags = len(set(tag_verbs))
            if unique_tags <= 2:
                score += 0.5  # Consistent tagging
            elif unique_tags > 5:
                score -= 0.3  # Too much variety

        # Check tense consistency (simplified check)
        past_tense_indicators = text.lower().count('ed ') + text.lower().count(' was ')
        present_tense_indicators = text.lower().count(' is ') + text.lower().count('s ')

        total_indicators = past_tense_indicators + present_tense_indicators
        if total_indicators > 0:
            dominant_ratio = max(past_tense_indicators, present_tense_indicators) / total_indicators
            if dominant_ratio > 0.8:
                score += 0.5  # Consistent tense

        return min(max(score, 0), 5)

    def assess_genre_appropriateness(self, text: str, genre: str) -> float:
        """
        Assess how well text fits the genre

        Args:
            text: Text to assess
            genre: Genre to check against

        Returns:
            Genre appropriateness score (0-5)
        """
        if genre not in self.genre_keywords:
            return 4.0  # Default score for unknown genres

        keywords = self.genre_keywords[genre]
        text_lower = text.lower()

        # Count genre-specific keywords
        keyword_count = sum(1 for kw in keywords if kw in text_lower)

        # Score based on keyword presence
        if keyword_count >= 3:
            score = 5.0
        elif keyword_count >= 2:
            score = 4.5
        elif keyword_count >= 1:
            score = 4.0
        else:
            score = 3.5  # Lower score if no genre keywords

        # Bonus for genre-appropriate patterns
        if genre == "fantasy":
            if any(word in text_lower for word in ["quest", "journey", "adventure"]):
                score += 0.3

        return min(score, 5.0)

    def get_improvement_suggestions(
        self,
        text: str,
        genre: Optional[str] = None
    ) -> List[str]:
        """
        Get suggestions for improving the text

        Args:
            text: Text to analyze
            genre: Optional genre

        Returns:
            List of improvement suggestions
        """
        suggestions = []

        # Assess and get weak areas
        score = self.assess_quality(text, genre)

        if score.coherence < 3.5:
            suggestions.append("Improve coherence by adding transition words and ensuring logical flow")

        if score.engagement < 3.5:
            suggestions.append("Increase engagement by adding dialogue, emotional content, or unexpected events")

        if score.grammar < 4.0:
            suggestions.append("Review grammar and sentence structure")

        if score.style_consistency < 3.5:
            suggestions.append("Maintain consistent writing style throughout (capitalization, tense, dialogue tags)")

        if score.genre_appropriateness < 3.5 and genre:
            suggestions.append(f"Include more {genre}-specific elements and keywords")

        # Add specific suggestions based on metrics
        metrics = QualityMetrics(text)

        if metrics.repetition_score > 0.2:
            suggestions.append("Reduce repetitive words and phrases to improve variety")

        if metrics.avg_sentence_length > 30:
            suggestions.append("Consider breaking up long sentences for better readability")
        elif metrics.avg_sentence_length < 10:
            suggestions.append("Consider combining short sentences to improve flow")

        return suggestions


class ProgressTracker:
    """
    Track progress of generation tasks

    Features:
    - Real-time progress updates
    - Time estimation
    - Checkpoint tracking
    - Error handling
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.active_progress = {}  # In-memory progress tracking

    async def create_progress(
        self,
        task_id: str,
        task_type: str,
        total_steps: int
    ) -> GenerationProgress:
        """
        Create a new progress tracker

        Args:
            task_id: Task identifier
            task_type: Type of task
            total_steps: Total number of steps

        Returns:
            GenerationProgress object
        """
        progress = GenerationProgress(
            task_id=task_id,
            task_type=task_type,
            current_step=0,
            total_steps=total_steps,
            percentage=0.0,
            status="in_progress",
            started_at=datetime.utcnow()
        )

        self.active_progress[task_id] = progress
        return progress

    async def update_step(
        self,
        progress: GenerationProgress,
        step: int,
        message: str
    ) -> GenerationProgress:
        """
        Update progress to a new step

        Args:
            progress: Progress object
            step: Current step number
            message: Status message

        Returns:
            Updated progress
        """
        progress.current_step = step
        progress.update_percentage()
        progress.add_checkpoint(step, message)

        return progress

    async def complete(
        self,
        progress: GenerationProgress,
        message: str = "Completed"
    ) -> GenerationProgress:
        """
        Mark progress as completed

        Args:
            progress: Progress object
            message: Completion message

        Returns:
            Updated progress
        """
        progress.status = "completed"
        progress.current_step = progress.total_steps
        progress.percentage = 100.0
        progress.completed_at = datetime.utcnow()
        progress.add_checkpoint(progress.total_steps, message)

        return progress

    async def fail(
        self,
        progress: GenerationProgress,
        error: str
    ) -> GenerationProgress:
        """
        Mark progress as failed

        Args:
            progress: Progress object
            error: Error message

        Returns:
            Updated progress
        """
        progress.status = "failed"
        progress.error_message = error
        progress.completed_at = datetime.utcnow()

        return progress

    async def estimate_time_remaining(
        self,
        progress: GenerationProgress
    ) -> Dict[str, Any]:
        """
        Estimate time remaining for completion

        Args:
            progress: Progress object

        Returns:
            Dictionary with time estimates
        """
        if progress.current_step == 0 or progress.status != "in_progress":
            return {
                "seconds_remaining": None,
                "percentage_complete": progress.percentage
            }

        # Calculate elapsed time
        elapsed = (datetime.utcnow() - progress.started_at).total_seconds()

        # Calculate average time per step
        time_per_step = elapsed / progress.current_step

        # Estimate remaining time
        steps_remaining = progress.total_steps - progress.current_step
        seconds_remaining = steps_remaining * time_per_step

        return {
            "seconds_remaining": int(seconds_remaining),
            "percentage_complete": progress.percentage,
            "estimated_completion": (datetime.utcnow() + timedelta(seconds=seconds_remaining)).isoformat()
        }

    def get_progress(self, task_id: str) -> Optional[GenerationProgress]:
        """
        Get current progress for a task

        Args:
            task_id: Task identifier

        Returns:
            Progress object or None
        """
        return self.active_progress.get(task_id)


class QualityFeedback:
    """
    Collect and analyze user feedback on quality

    Features:
    - Record user ratings
    - Calibrate assessment based on feedback
    - Track quality trends
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_rating(
        self,
        user_id: int,
        chapter_id: int,
        rating: float,
        categories: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Record user quality rating

        Args:
            user_id: User ID
            chapter_id: Chapter ID
            rating: Overall rating (0-5)
            categories: Optional category ratings

        Returns:
            Created rating record
        """
        record = {
            "user_id": user_id,
            "chapter_id": chapter_id,
            "rating": rating,
            "categories": categories or {},
            "timestamp": datetime.utcnow().isoformat()
        }

        # In real system, save to database
        return record

    async def calibrate_assessment(self) -> Dict[str, Any]:
        """
        Calibrate quality assessment based on user feedback

        Returns:
            Calibration adjustments
        """
        # In real system, fetch feedback data and calculate calibration
        return {
            "adjustment_factor": 1.0,
            "confidence": 0.8,
            "sample_size": 100
        }

    async def get_quality_trends(
        self,
        user_id: Optional[int] = None,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get quality trends over time

        Args:
            user_id: Optional user filter
            days: Number of days to analyze

        Returns:
            Quality trend analysis
        """
        # In real system, query database and calculate trends
        return {
            "average_rating": 4.2,
            "improvement_rate": 0.15,
            "sample_count": 50,
            "trend": "improving"
        }
