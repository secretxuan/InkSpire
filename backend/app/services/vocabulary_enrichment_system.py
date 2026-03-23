"""
Intelligent Vocabulary Richness Analysis and Enhancement System

This system identifies vocabulary issues like repetition and wordiness,
and provides suggestions for more vivid, precise language.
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


class VocabularyIssue(str, Enum):
    """Types of vocabulary issues"""
    REPETITIVE_WORDS = "repetitive_words"  # Same word used too frequently
    WEAK_WORDS = "weak_words"  # Vague, non-specific words
    PASSIVE_VERBS = "passive_verbs"  # Passive voice weakens writing
    ADVERB_OVERUSE = "adverb_overuse"  # Too many -ly adverbs
    GENERIC_DESCRIPTIONS = "generic_descriptions"  # Non-specific descriptions
    WORDINESS = "wordiness"  # Too many words to say simple things
    CLICHE = "cliche"  # Overused phrases
    INCONSISTENT_TERMINOLOGY = "inconsistent_terminology"  # Different words for same concept


class WordStrength(str, Enum):
    """Strength categories for words"""
    STRONG = "strong"  # Specific, vivid
    MODERATE = "moderate"  # Acceptable but could be stronger
    WEAK = "weak"  # Vague, generic


class EnhancementType(str, Enum):
    """Types of vocabulary enhancements"""
    STRONGER_VERB = "stronger_verb"
    MORE_SPECIFIC_ADJECTIVE = "more_specific_adjective"
    PRECISE_NOUN = "precise_noun"
    ACTIVE_VOICE = "active_voice"
    REMOVE_ADVERB = "remove_adverb"
    VARY_VOCABULARY = "vary_vocabulary"
    SIMPLIFY = "simplify"


@dataclass
class VocabularyUsage:
    """Word usage statistics"""
    word_id: str
    content_id: str
    chapter_id: int

    # Word details
    word: str
    word_type: str  # noun, verb, adjective, adverb
    count: int

    # Context
    positions: List[int] = field(default_factory=list)  # Paragraph indices where used
    surrounding_words: List[str] = field(default_factory=list)

    # Assessment
    strength: WordStrength = WordStrength.MODERATE
    is_repetitive: bool = False
    suggested_alternatives: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VocabularyIssueInstance:
    """Detected vocabulary issue"""
    issue_id: str
    content_id: str
    chapter_id: int

    # Location
    paragraph_index: int
    text_excerpt: str

    # Issue details
    issue_type: VocabularyIssue
    severity: str  # minor, moderate, major
    description: str

    # Analysis
    problematic_words: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    enhancement_types: List[EnhancementType] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class VocabularyRichnessReport:
    """Complete vocabulary richness report"""
    report_id: str
    content_id: str
    chapter_id: int

    # Overall assessment
    richness_score: float  # 0-100, higher = richer vocabulary
    unique_word_count: int
    total_word_count: int
    vocabulary_diversity: float  # unique/total ratio

    # Metrics
    weak_word_percentage: float = 0.0
    passive_voice_percentage: float = 0.0
    adverb_percentage: float = 0.0
    avg_word_length: float = 0.0

    # Issues
    vocabulary_issues: List[VocabularyIssueInstance] = field(default_factory=list)
    issue_counts: Dict[VocabularyIssue, int] = field(default_factory=dict)

    # Word usage
    top_words: List[Tuple[str, int]] = field(default_factory=list)  # Most frequent words
    weak_words_used: List[str] = field(default_factory=list)
    strong_words_used: List[str] = field(default_factory=list)

    # Recommendations
    top_issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


class VocabularyAnalyzer:
    """Analyze vocabulary usage"""

    def __init__(self, db: AsyncSession):
        self.db = db

    # Weak words to detect
    WEAK_WORDS = {
        'very', 'really', 'quite', 'rather', 'somewhat', 'pretty',
        'things', 'stuff', 'something', 'anything', 'nothing',
        'went', 'got', 'did', 'made', 'had', 'knew',
        'good', 'bad', 'nice', 'okay', 'fine', 'alright',
        'big', 'small', 'large', 'little', 'huge', 'tiny'
    }

    # Strong verb alternatives
    STRONG_VERB_ALTERNATIVES = {
        'went': ['rushed', 'stormed', 'marched', 'strolled', 'sprinted'],
        'said': ['whispered', 'shouted', 'muttered', 'exclaimed', 'declared'],
        'did': ['performed', 'executed', 'accomplished', 'achieved', 'completed'],
        'made': ['constructed', 'created', 'built', 'crafted', 'fabricated'],
        'got': ['received', 'acquired', 'obtained', 'earned', 'gained'],
        'saw': ['witnessed', 'observed', 'noticed', 'spotted', 'beheld'],
        'thought': ['pondered', 'considered', 'contemplated', 'reflected', 'mused'],
        'felt': ['experienced', 'endured', 'sensed', 'perceived', 'encountered']
    }

    async def analyze_vocabulary_richness(
        self,
        content_id: str,
        chapter_id: int,
        text: str
    ) -> VocabularyRichnessReport:
        """Analyze vocabulary richness in text"""

        # Extract all words
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        total_word_count = len(words)

        if total_word_count == 0:
            return VocabularyRichnessReport(
                report_id=f"report_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_id=chapter_id,
                richness_score=100,
                unique_word_count=0,
                total_word_count=0,
                vocabulary_diversity=0.0
            )

        # Count word frequencies
        word_counts = Counter(words)
        unique_word_count = len(word_counts)
        vocabulary_diversity = unique_word_count / total_word_count

        # Calculate metrics
        weak_words = [w for w in words if w in self.WEAK_WORDS]
        weak_word_percentage = (len(weak_words) / total_word_count) * 100

        # Detect passive voice (was/were + verb-ed)
        passive_count = len(re.findall(r'\b(was|were)\s+\w+ed\b', text, re.IGNORECASE))
        sentence_count = len(re.split(r'[.!?]+', text))
        passive_voice_percentage = (passive_count / max(sentence_count, 1)) * 100

        # Detect adverbs
        adverbs = re.findall(r'\b\w+ly\b', text)
        adverb_percentage = (len(adverbs) / max(total_word_count, 1)) * 100

        # Average word length
        avg_word_length = sum(len(w) for w in words) / max(total_word_count, 1)

        # Identify issues
        all_issues = []

        # Check for repetitive words
        top_words = word_counts.most_common(10)
        for word, count in top_words:
            if count > 5 and len(word) > 3:  # Exclude common short words
                all_issues.append(VocabularyIssueInstance(
                    issue_id=f"issue_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    chapter_id=chapter_id,
                    paragraph_index=0,
                    text_excerpt=f"'{word}' used {count} times",
                    issue_type=VocabularyIssue.REPETITIVE_WORDS,
                    severity="moderate" if count > 10 else "minor",
                    description=f"Word '{word}' is overused ({count} times)",
                    problematic_words=[word],
                    suggestions=[f"Use synonyms for '{word}'", "Vary vocabulary to avoid repetition"],
                    enhancement_types=[EnhancementType.VARY_VOCABULARY]
                ))

        # Check for weak words
        if weak_word_percentage > 10:
            all_issues.append(VocabularyIssueInstance(
                issue_id=f"issue_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_id=chapter_id,
                paragraph_index=0,
                text_excerpt="Text contains many weak words",
                issue_type=VocabularyIssue.WEAK_WORDS,
                severity="moderate",
                description=f"High percentage of weak words ({weak_word_percentage:.1f}%)",
                problematic_words=list(set(weak_words))[:10],
                suggestions=[
                    "Replace weak words with stronger alternatives",
                    "Use specific, descriptive language",
                    "Remove unnecessary intensifiers (very, really, quite)"
                ],
                enhancement_types=[EnhancementType.MORE_SPECIFIC_ADJECTIVE, EnhancementType.STRONGER_VERB]
            ))

        # Check for adverb overuse
        if adverb_percentage > 5:
            all_issues.append(VocabularyIssueInstance(
                issue_id=f"issue_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_id=chapter_id,
                paragraph_index=0,
                text_excerpt=f"Text contains {len(adverbs)} adverbs",
                issue_type=VocabularyIssue.ADVERB_OVERUSE,
                severity="minor",
                description=f"High adverb usage ({adverb_percentage:.1f}%)",
                problematic_words=adverbs[:10],
                suggestions=[
                    "Remove unnecessary adverbs",
                    "Use stronger verbs instead of verb + adverb",
                    "Show, don't tell with actions"
                ],
                enhancement_types=[EnhancementType.REMOVE_ADVERB, EnhancementType.STRONGER_VERB]
            ))

        # Calculate richness score
        richness_score = (
            (vocabulary_diversity * 40) +  # Diversity matters most
            ((100 - weak_word_percentage) * 0.3) +
            ((100 - adverb_percentage) * 0.2) +
            ((100 - passive_voice_percentage) * 0.1)
        )

        # Count issues by type
        issue_counts = {}
        for issue in all_issues:
            issue_counts[issue.issue_type] = issue_counts.get(issue.issue_type, 0) + 1

        # Top issues
        sorted_issues = sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)
        top_issues = [f"{issue_type.value}: {count}" for issue_type, count in sorted_issues[:5]]

        # Generate recommendations
        recommendations = []
        if weak_word_percentage > 10:
            recommendations.append("Replace weak words with stronger, more specific alternatives")

        if adverb_percentage > 5:
            recommendations.append("Reduce adverb usage and use stronger verbs instead")

        if vocabulary_diversity < 0.5:
            recommendations.append("Increase vocabulary diversity by using a wider range of words")

        if passive_voice_percentage > 20:
            recommendations.append("Convert passive voice to active voice for more engaging prose")

        return VocabularyRichnessReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            richness_score=richness_score,
            unique_word_count=unique_word_count,
            total_word_count=total_word_count,
            vocabulary_diversity=vocabulary_diversity,
            weak_word_percentage=weak_word_percentage,
            passive_voice_percentage=passive_voice_percentage,
            adverb_percentage=adverb_percentage,
            avg_word_length=avg_word_length,
            vocabulary_issues=all_issues,
            issue_counts=issue_counts,
            top_words=top_words,
            weak_words_used=list(set(weak_words)),
            strong_words_used=[],  # Could be enhanced with strong word detection
            top_issues=top_issues,
            recommendations=recommendations
        )


class VocabularyEnhancer:
    """Generate vocabulary enhancement suggestions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def suggest_stronger_verb(
        self,
        weak_verb: str,
        context: str
    ) -> List[str]:
        """Suggest stronger verb alternatives"""
        if weak_verb in VocabularyAnalyzer.STRONG_VERB_ALTERNATIVES:
            return VocabularyAnalyzer.STRONG_VERB_ALTERNATIVES[weak_verb]

        # Generic strong verbs
        strong_verbs = [
            'accelerated', 'ascended', 'bolted', 'bounded', 'catapulted',
            'charged', 'darted', 'dashed', 'dove', 'exploded', 'fled',
            'flew', 'galloped', 'hurried', 'launched', 'lunged', 'marched',
            'plummeted', 'raced', 'rocketed', 'rolled', 'rushed', 'sailed',
            'scaled', 'scampered', 'scurried', 'shuffled', 'slithered',
            'sprinted', 'streaked', 'strode', 'surged', 'swooped', 'trudged'
        ]

        return random.sample(strong_verbs, min(5, len(strong_verbs)))

    async def suggest_remove_adverb(
        self,
        phrase: str
    ) -> List[str]:
        """Suggest removing adverb and using stronger verb"""
        # Common adverb + verb combinations
        adverb_verb_pairs = {
            'quickly ran': 'sprinted',
            'slowly walked': 'sauntered',
            'loudly shouted': 'roared',
            'softly whispered': 'murmured',
            'angry yelled': 'screamed',
            'nervously looked': 'glanced',
            'happily smiled': 'beamed',
            'sadly cried': 'wept'
        }

        phrase_lower = phrase.lower()
        for adverb_verb, strong_verb in adverb_verb_pairs.items():
            if adverb_verb in phrase_lower:
                return [f"Replace '{phrase}' with '{strong_verb}'"]

        return [f"Remove the adverb and use a more specific verb instead of '{phrase}'"]

    async def suggest_specific_adjective(
        self,
        generic_adjective: str
    ) -> List[str]:
        """Suggest more specific adjectives"""
        specific_adjectives = {
            'good': ['excellent', 'outstanding', 'superb', 'exceptional', 'magnificent'],
            'bad': ['terrible', 'awful', 'dreadful', 'atrocious', 'abysmal'],
            'big': ['enormous', 'gigantic', 'colossal', 'immense', 'massive'],
            'small': ['tiny', 'minuscule', 'microscopic', 'diminutive', 'petite'],
            'beautiful': ['gorgeous', 'stunning', 'breathtaking', 'ravishing', 'exquisite'],
            'ugly': ['hideous', 'grotesque', 'repulsive', 'revolting', 'unsightly']
        }

        if generic_adjective.lower() in specific_adjectives:
            return specific_adjectives[generic_adjective.lower()]

        return [f"Replace '{generic_adjective}' with a more specific, evocative adjective"]


class VocabularyEnrichmentSystem:
    """Main vocabulary enrichment system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.analyzer = VocabularyAnalyzer(db)
        self.enhancer = VocabularyEnhancer(db)

    async def analyze_vocabulary(
        self,
        content_id: str,
        chapter_id: int,
        text: str
    ) -> VocabularyRichnessReport:
        """Analyze vocabulary richness"""
        return await self.analyzer.analyze_vocabulary_richness(
            content_id,
            chapter_id,
            text
        )

    async def get_enhancement_suggestions(
        self,
        report: VocabularyRichnessReport
    ) -> List[Dict[str, Any]]:
        """Get detailed enhancement suggestions"""
        suggestions = []

        for issue in report.vocabulary_issues[:10]:
            if issue.issue_type == VocabularyIssue.WEAK_WORDS:
                for word in issue.problematic_words[:5]:
                    if word in VocabularyAnalyzer.WEAK_WORDS:
                        stronger_verbs = await self.enhancer.suggest_stronger_verb(word, "")
                        suggestions.append({
                            "issue_type": "weak_word",
                            "word": word,
                            "alternatives": stronger_verbs,
                            "suggestion": f"Replace '{word}' with a stronger alternative"
                        })

            elif issue.issue_type == VocabularyIssue.ADVERB_OVERUSE:
                for word in issue.problematic_words[:5]:
                    remove_suggestions = await self.enhancer.suggest_remove_adverb(word)
                    suggestions.append({
                        "issue_type": "adverb_overuse",
                        "adverb": word,
                        "suggestions": remove_suggestions
                    })

        return suggestions

    async def generate_summary(
        self,
        report: VocabularyRichnessReport
    ) -> str:
        """Generate human-readable summary"""
        lines = [
            f"Vocabulary Richness Analysis - Score: {report.richness_score:.1f}/100",
            f"Unique Words: {report.unique_word_count} | Total Words: {report.total_word_count}",
            f"Vocabulary Diversity: {report.vocabulary_diversity:.2%}",
            f"Weak Words: {report.weak_word_percentage:.1f}% | Adverbs: {report.adverb_percentage:.1f}% | Passive Voice: {report.passive_voice_percentage:.1f}%",
            "",
        ]

        if report.top_issues:
            lines.append("Top Issues:")
            for issue in report.top_issues:
                lines.append(f"  - {issue}")
            lines.append("")

        if report.recommendations:
            lines.append("Recommendations:")
            for rec in report.recommendations:
                lines.append(f"  - {rec}")
            lines.append("")

        if report.top_words:
            lines.append("Most Frequent Words:")
            for word, count in report.top_words[:5]:
                lines.append(f"  - {word}: {count} times")

        return "\n".join(lines)
