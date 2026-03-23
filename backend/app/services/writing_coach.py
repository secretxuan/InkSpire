"""
AI Writing Coach and Real-Time Feedback System

This system provides intelligent, real-time writing assistance during the
creative process, offering style guidance, pacing analysis, and emotional
impact feedback as authors write.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class FeedbackCategory(str, Enum):
    """Categories of writing feedback"""
    STYLE = "style"  # Writing style and voice
    PACING = "pacing"  # Story pacing and rhythm
    DIALOGUE = "dialogue"  # Dialogue quality
    EMOTIONAL_IMPACT = "emotional_impact"  # Reader emotional engagement
    SHOW_DONT_TELL = "show_dont_tell"  # Showing vs telling
    WORD_CHOICE = "word_choice"  # Vocabulary and word selection
    SENTENCE_STRUCTURE = "sentence_structure"  # Sentence variety
    CLARITY = "clarity"  # Clarity of expression
    CONSISTENCY = "consistency"  # Consistency with previous content
    ENGAGEMENT = "engagement"  # Reader engagement level


class FeedbackSeverity(str, Enum):
    """Severity of feedback"""
    SUGGESTION = "suggestion"  # Nice to have improvement
    INFO = "info"  # Informational feedback
    TIP = "tip"  # Helpful tip
    WARNING = "warning"  # Potential issue


class WritingQuality(str, Enum):
    """Overall writing quality assessment"""
    EXCELLENT = "excellent"  # Outstanding quality
    GOOD = "good"  # Strong writing
    SATISFACTORY = "satisfactory"  # Acceptable quality
    NEEDS_IMPROVEMENT = "needs_improvement"  # Could be better
    POOR = "poor"  # Significant issues


@dataclass
class RealTimeFeedback:
    """Real-time writing feedback item"""
    feedback_id: str
    chapter_id: int
    section_id: str

    # Category
    category: FeedbackCategory
    severity: FeedbackSeverity

    # Content
    title: str
    description: str
    suggestion: str = ""

    # Location
    start_position: int = 0
    end_position: int = 0
    excerpt: str = ""

    # Impact
    confidence_score: float = 0.5  # 0-1

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class WritingMetrics:
    """Writing quality metrics"""
    metrics_id: str
    chapter_id: int

    # Style metrics
    sentence_variety_score: float = 0.0  # 0-1
    vocabulary_richness: float = 0.0  # 0-1
    passive_voice_ratio: float = 0.0  # 0-1
    readability_score: float = 0.0  # 0-1

    # Content metrics
    dialogue_ratio: float = 0.0  # 0-1
    action_ratio: float = 0.0  # 0-1
    description_ratio: float = 0.0  # 0-1

    # Emotional metrics
    emotional_intensity: float = 0.0  # 0-1
    tension_level: float = 0.0  # 0-1

    # Pacing metrics
    pacing_consistency: float = 0.0  # 0-1
    word_count_per_sentence: float = 0.0
    paragraph_count: int = 0


@dataclass
class WritingSession:
    """Active writing session with coach"""
    session_id: str
    author_id: int
    chapter_id: int

    # Session state
    started_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)
    words_written: int = 0

    # Feedback history
    feedback_items: List[RealTimeFeedback] = field(default_factory=list)
    metrics_history: List[WritingMetrics] = field(default_factory=list)

    # Session stats
    total_suggestions: int = 0
    accepted_suggestions: int = 0


@dataclass
class StyleAnalysis:
    """Writing style analysis"""
    analysis_id: str
    chapter_id: int

    # Style characteristics
    dominant_sentence_pattern: str = ""
    average_sentence_length: float = 0.0
    sentence_length_variance: float = 0.0

    # Word usage
    most_used_words: List[str] = field(default_factory=list)
    unique_word_ratio: float = 0.0
    repetition_score: float = 0.0  # Lower is better

    # Voice
    active_voice_ratio: float = 0.0
    adverb_usage: float = 0.0  # Adverbs per 100 words


@dataclass
class CoachRecommendation:
    """AI coach recommendation"""
    recommendation_id: str
    session_id: str

    # Recommendation
    category: FeedbackCategory
    priority: str  # "low", "medium", "high"
    title: str
    rationale: str
    actionable_steps: List[str] = field(default_factory=list)

    # Examples
    before_example: str = ""
    after_example: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


class StyleAnalyzer:
    """
    Analyze writing style in real-time

    Features:
    - Sentence structure analysis
    - Vocabulary assessment
    - Voice detection
    - Style consistency
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_style(
        self,
        content: str,
        chapter_id: int
    ) -> StyleAnalysis:
        """Analyze writing style"""
        analysis = StyleAnalysis(
            analysis_id=f"style_{chapter_id}",
            chapter_id=chapter_id
        )

        # Split into sentences
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return analysis

        # Calculate sentence lengths
        sentence_lengths = [len(s.split()) for s in sentences]
        analysis.average_sentence_length = sum(sentence_lengths) / len(sentence_lengths)

        # Calculate variance
        if len(sentence_lengths) > 1:
            mean = analysis.average_sentence_length
            variance = sum((x - mean) ** 2 for x in sentence_lengths) / len(sentence_lengths)
            analysis.sentence_length_variance = variance

        # Identify dominant pattern
        length_ranges = {
            "short": sum(1 for l in sentence_lengths if l < 10),
            "medium": sum(1 for l in sentence_lengths if 10 <= l < 20),
            "long": sum(1 for l in sentence_lengths if l >= 20)
        }
        analysis.dominant_sentence_pattern = max(length_ranges, key=length_ranges.get)

        # Word usage analysis
        words = content.lower().split()
        word_freq = Counter(words)
        total_words = len(words)

        if total_words > 0:
            analysis.unique_word_ratio = len(word_freq) / total_words
            analysis.most_used_words = [word for word, _ in word_freq.most_common(10)]

        # Passive voice detection (simplified)
        passive_indicators = ['was', 'were', 'been', 'being']
        passive_count = sum(1 for word in words if word in passive_indicators)
        analysis.active_voice_ratio = 1.0 - (passive_count / max(1, total_words))

        # Adverb usage (words ending in 'ly')
        adverbs = [word for word in words if word.endswith('ly')]
        if total_words > 0:
            analysis.adverb_usage = (len(adverbs) / total_words) * 100

        return analysis

    async def calculate_sentence_variety(
        self,
        content: str
    ) -> float:
        """Calculate sentence variety score (0-1)"""
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) < 2:
            return 0.5

        lengths = [len(s.split()) for s in sentences]
        variance = sum(lengths) / len(lengths)

        # Check for variety
        unique_lengths = len(set(lengths))
        variety_ratio = unique_lengths / len(lengths)

        return min(1.0, variety_ratio)


class PacingAnalyzer:
    """
    Analyze story pacing

    Features:
    - Pacing detection
    - Flow analysis
    - Tension tracking
    - Rhythm assessment
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_pacing(
        self,
        content: str,
        position_in_chapter: float  # 0-1
    ) -> Dict[str, Any]:
        """Analyze pacing at specific point"""
        analysis = {}

        # Detect action vs dialogue vs description
        sentences = re.split(r'[.!?]+', content)

        action_indicators = ['ran', 'jumped', 'fought', 'moved', 'grabbed']
        dialogue_markers = ['"', '"', '"']
        description_words = ['beautiful', 'dark', 'bright', 'large', 'small']

        action_count = 0
        dialogue_count = 0
        description_count = 0

        for sentence in sentences:
            words = sentence.lower().split()
            if any(word in words for word in action_indicators):
                action_count += 1
            if any(marker in sentence for marker in dialogue_markers):
                dialogue_count += 1
            if any(word in words for word in description_words):
                description_count += 1

        total = max(1, action_count + dialogue_count + description_count)

        analysis['action_ratio'] = action_count / total
        analysis['dialogue_ratio'] = dialogue_count / total
        analysis['description_ratio'] = description_count / total

        # Estimate pacing based on action
        if action_count > dialogue_count and action_count > description_count:
            analysis['pacing'] = 'fast'
        elif description_count > action_count:
            analysis['pacing'] = 'slow'
        else:
            analysis['pacing'] = 'moderate'

        # Tension based on sentence length (shorter = more tension)
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]
        if sentence_lengths:
            avg_length = sum(sentence_lengths) / len(sentence_lengths)
            analysis['tension'] = max(0.0, 1.0 - (avg_length / 25))

        return analysis


class EmotionalAnalyzer:
    """
    Analyze emotional impact

    Features:
    - Emotion detection
    - Impact assessment
    - Mood tracking
    - Reader engagement prediction
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_emotional_impact(
        self,
        content: str
    ) -> Dict[str, Any]:
        """Analyze emotional impact"""
        analysis = {}

        # Emotion word dictionaries (simplified)
        emotions = {
            'joy': ['happy', 'joy', 'smiled', 'laughed', 'delighted'],
            'sadness': ['sad', 'cried', 'weeping', 'sorrow', 'grief'],
            'anger': ['angry', 'furious', 'rage', 'shouted', 'mad'],
            'fear': ['afraid', 'terrified', 'scared', 'fear', 'trembled'],
            'surprise': ['surprised', 'shocked', 'amazed', 'astonished'],
            'love': ['love', 'adored', 'cherished', 'embraced', 'affection']
        }

        words = content.lower().split()
        emotion_scores = {}

        for emotion, indicators in emotions.items():
            count = sum(1 for word in words if word in indicators)
            emotion_scores[emotion] = count / max(1, len(words))

        # Find dominant emotion
        if emotion_scores:
            dominant_emotion = max(emotion_scores, key=emotion_scores.get)
            analysis['dominant_emotion'] = dominant_emotion
            analysis['emotion_scores'] = emotion_scores

        # Calculate overall intensity
        total_emotional_words = sum(emotion_scores.values())
        analysis['emotional_intensity'] = min(1.0, total_emotional_words * 10)

        # Engagement indicators (questions, exclamations)
        question_count = content.count('?')
        exclamation_count = content.count('!')
        analysis['engagement_indicators'] = {
            'questions': question_count,
            'exclamations': exclamation_count
        }

        return analysis


class RealTimeFeedbackGenerator:
    """
    Generate real-time writing feedback

    Features:
    - Instant suggestions
    - Style tips
    - Pacing advice
    - Emotional guidance
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.style_analyzer = StyleAnalyzer(db)
        self.pacing_analyzer = PacingAnalyzer(db)
        self.emotional_analyzer = EmotionalAnalyzer(db)

    async def generate_feedback(
        self,
        content: str,
        chapter_id: int,
        position_in_chapter: float
    ) -> List[RealTimeFeedback]:
        """Generate real-time feedback"""
        feedback_list = []

        # Analyze style
        style = await self.style_analyzer.analyze_style(content, chapter_id)

        # Check sentence variety
        variety = await self.style_analyzer.calculate_sentence_variety(content)
        if variety < 0.3:
            feedback = RealTimeFeedback(
                feedback_id=f"feedback_variety_{random.randint(1000, 9999)}",
                chapter_id=chapter_id,
                section_id=f"section_{int(position_in_chapter * 100)}",
                category=FeedbackCategory.SENTENCE_STRUCTURE,
                severity=FeedbackSeverity.TIP,
                title="Increase sentence variety",
                description="Your sentences have similar lengths. Try varying them for better flow.",
                suggestion="Mix short, punchy sentences with longer, more complex ones.",
                confidence_score=0.8
            )
            feedback_list.append(feedback)

        # Check passive voice
        if style.active_voice_ratio < 0.7:
            feedback = RealTimeFeedback(
                feedback_id=f"feedback_voice_{random.randint(1000, 9999)}",
                chapter_id=chapter_id,
                section_id=f"section_{int(position_in_chapter * 100)}",
                category=FeedbackCategory.STYLE,
                severity=FeedbackSeverity.SUGGESTION,
                title="Use more active voice",
                description=f"Active voice ratio is {style.active_voice_ratio:.1%}. Consider using more active constructions.",
                suggestion="Replace 'was walking' with 'walked', 'was hit' with 'hit'.",
                confidence_score=0.7
            )
            feedback_list.append(feedback)

        # Check adverb usage
        if style.adverb_usage > 2.0:
            feedback = RealTimeFeedback(
                feedback_id=f"feedback_adverb_{random.randint(1000, 9999)}",
                chapter_id=chapter_id,
                section_id=f"section_{int(position_in_chapter * 100)}",
                category=FeedbackCategory.WORD_CHOICE,
                severity=FeedbackSeverity.INFO,
                title="Reduce adverb usage",
                description=f"You're using {style.adverb_usage:.1f} adverbs per 100 words. Strong verbs are better.",
                suggestion="Replace 'quickly ran' with 'sprinted', 'softly spoke' with 'whispered'.",
                confidence_score=0.6
            )
            feedback_list.append(feedback)

        # Analyze pacing
        pacing = await self.pacing_analyzer.analyze_pacing(content, position_in_chapter)

        if pacing.get('pacing') == 'slow' and position_in_chapter > 0.7:
            feedback = RealTimeFeedback(
                feedback_id=f"feedback_pacing_{random.randint(1000, 9999)}",
                chapter_id=chapter_id,
                section_id=f"section_{int(position_in_chapter * 100)}",
                category=FeedbackCategory.PACING,
                severity=FeedbackSeverity.TIP,
                title="Consider increasing pace",
                description="This section is slow-paced. Since you're near the chapter end, consider building momentum.",
                suggestion="Add action or dialogue to increase forward momentum.",
                confidence_score=0.5
            )
            feedback_list.append(feedback)

        # Analyze emotion
        emotion = await self.emotional_analyzer.analyze_emotional_impact(content)

        if emotion.get('emotional_intensity', 0) < 0.1:
            feedback = RealTimeFeedback(
                feedback_id=f"feedback_emotion_{random.randint(1000, 9999)}",
                chapter_id=chapter_id,
                section_id=f"section_{int(position_in_chapter * 100)}",
                category=FeedbackCategory.EMOTIONAL_IMPACT,
                severity=FeedbackSeverity.SUGGESTION,
                title="Add emotional depth",
                description="This section lacks strong emotional words or character reactions.",
                suggestion="Show how characters feel through their reactions, thoughts, and body language.",
                confidence_score=0.6
            )
            feedback_list.append(feedback)

        return feedback_list

    async def generate_recommendations(
        self,
        session: WritingSession
    ) -> List[CoachRecommendation]:
        """Generate coach recommendations based on session"""
        recommendations = []

        # Analyze feedback patterns
        feedback_by_category = Counter(f.category for f in session.feedback_items)

        # Check for common issues
        if feedback_by_category.get(FeedbackCategory.STYLE, 0) > 3:
            recommendations.append(CoachRecommendation(
                recommendation_id=f"rec_style_{random.randint(1000, 9999)}",
                session_id=session.session_id,
                category=FeedbackCategory.STYLE,
                priority="high",
                title="Focus on active voice",
                rationale="Multiple style suggestions indicate room for improvement in sentence construction.",
                actionable_steps=[
                    "Review your writing for 'to be' verbs (was, were, been)",
                    "Replace passive constructions with active ones",
                    "Use strong verbs instead of weak verb + adverb combinations"
                ],
                before_example="The ball was thrown by the boy.",
                after_example="The boy threw the ball."
            ))

        if feedback_by_category.get(FeedbackCategory.EMOTIONAL_IMPACT, 0) > 2:
            recommendations.append(CoachRecommendation(
                recommendation_id=f"rec_emotion_{random.randint(1000, 9999)}",
                session_id=session.session_id,
                category=FeedbackCategory.EMOTIONAL_IMPACT,
                priority="medium",
                title="Enhance emotional connection",
                rationale="Several sections could benefit from stronger emotional engagement.",
                actionable_steps=[
                    "Add character internal thoughts and feelings",
                    "Use sensory details to create immersion",
                    "Show character reactions through body language"
                ],
                before_example="She was sad about the news.",
                after_example="Her shoulders slumped. Tears welled in her eyes as she processed the devastating news."
            ))

        return recommendations


class WritingCoach:
    """
    AI writing coach for real-time guidance

    Features:
    - Session management
    - Real-time feedback
    - Style analysis
    - Progress tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.feedback_generator = RealTimeFeedbackGenerator(db)
        self.active_sessions: Dict[str, WritingSession] = {}

    async def start_session(
        self,
        author_id: int,
        chapter_id: int
    ) -> WritingSession:
        """Start new writing coach session"""
        session = WritingSession(
            session_id=f"session_{author_id}_{chapter_id}_{random.randint(1000, 9999)}",
            author_id=author_id,
            chapter_id=chapter_id
        )

        self.active_sessions[session.session_id] = session
        return session

    async def provide_feedback(
        self,
        session_id: str,
        content: str,
        position_in_chapter: float
    ) -> List[RealTimeFeedback]:
        """Provide real-time feedback"""
        session = self.active_sessions.get(session_id)
        if not session:
            return []

        # Generate feedback
        feedback = await self.feedback_generator.generate_feedback(
            content=content,
            chapter_id=session.chapter_id,
            position_in_chapter=position_in_chapter
        )

        # Add to session
        session.feedback_items.extend(feedback)
        session.total_suggestions += len(feedback)
        session.last_activity = datetime.utcnow()

        return feedback

    async def analyze_writing_metrics(
        self,
        content: str,
        chapter_id: int
    ) -> WritingMetrics:
        """Analyze writing quality metrics"""
        metrics = WritingMetrics(
            metrics_id=f"metrics_{chapter_id}",
            chapter_id=chapter_id
        )

        # Calculate basic metrics
        words = content.split()
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if sentences:
            # Sentence variety
            lengths = [len(s.split()) for s in sentences]
            unique_lengths = len(set(lengths))
            metrics.sentence_variety_score = unique_lengths / len(lengths)

            # Average sentence length
            metrics.word_count_per_sentence = sum(lengths) / len(lengths)

        # Vocabulary richness
        if words:
            unique_words = set(words)
            metrics.vocabulary_richness = len(unique_words) / len(words)

        # Readability (simplified Flesch-Kincaid)
        if sentences and words:
            avg_sentence_length = len(words) / len(sentences)
            syllable_count = sum(self._count_syllables(word) for word in words)
            avg_syllables = syllable_count / len(words)
            metrics.readability_score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables)
            metrics.readability_score = max(0, min(100, metrics.readability_score / 100))

        # Paragraph count
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        metrics.paragraph_count = len(paragraphs)

        return metrics

    def _count_syllables(self, word: str) -> int:
        """Count syllables in word (simplified)"""
        vowels = 'aeiouy'
        count = 0
        prev_was_vowel = False

        for char in word.lower():
            is_vowel = char in vowels
            if is_vowel and not prev_was_vowel:
                count += 1
            prev_was_vowel = is_vowel

        return max(1, count)

    async def generate_coach_report(
        self,
        session_id: str
    ) -> Dict[str, Any]:
        """Generate comprehensive coach report"""
        session = self.active_sessions.get(session_id)
        if not session:
            return {}

        report = {
            'session_id': session_id,
            'author_id': session.author_id,
            'chapter_id': session.chapter_id,
            'duration': (datetime.utcnow() - session.started_at).total_seconds(),
            'words_written': session.words_written,
            'total_suggestions': session.total_suggestions,
            'accepted_suggestions': session.accepted_suggestions,
            'acceptance_rate': (
                session.accepted_suggestions / max(1, session.total_suggestions)
            ),
            'feedback_by_category': dict(
                Counter(f.category for f in session.feedback_items)
            ),
            'feedback_by_severity': dict(
                Counter(f.severity for f in session.feedback_items)
            )
        }

        return report

    async def end_session(
        self,
        session_id: str
    ) -> Optional[Dict[str, Any]]:
        """End writing coach session and generate report"""
        report = await self.generate_coach_report(session_id)

        if session_id in self.active_sessions:
            del self.active_sessions[session_id]

        return report
