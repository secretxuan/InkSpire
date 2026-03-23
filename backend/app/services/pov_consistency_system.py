"""
Intelligent Point of View (POV) Consistency Analysis and Correction System

This system identifies POV shifts, inconsistencies, and provides corrections
to help authors maintain consistent narrative perspective.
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


class POVType(str, Enum):
    """Types of point of view"""
    FIRST_PERSON = "first_person"  # I, me, my
    SECOND_PERSON = "second_person"  # you, your
    THIRD_PERSON_LIMITED = "third_person_limited"  # he/she/they, one character's thoughts
    THIRD_PERSON_OMNISCIENT = "third_person_omniscient"  # all-knowing narrator
    THIRD_PERSON_OBJECTIVE = "third_person_objective"  # no internal thoughts


class POVShiftType(str, Enum):
    """Types of POV shifts"""
    FIRST_TO_THIRD = "first_to_third"
    THIRD_TO_FIRST = "third_to_first"
    LIMITED_TO_OMNISCIENT = "limited_to_omniscient"
    OMNISCIENT_TO_LIMITED = "omniscient_to_limited"
    HEAD_HOPPING = "head_hopping"  # Jumping between characters' thoughts
    UNEXPECTED_SHIFT = "unexpected_shift"
    FILTER_INCONSISTENCY = "filter_inconsistency"


class ShiftSeverity(str, Enum):
    """Severity levels for POV shifts"""
    INFO = "info"
    MINOR = "minor"
    MODERATE = "moderate"
    MAJOR = "major"
    CRITICAL = "critical"


@dataclass
class POVCharacter:
    """Character in POV tracking"""
    character_id: str
    character_name: str
    pronouns: List[str]  # he/him, she/her, they/them
    aliases: List[str] = field(default_factory=list)

    # POV tracking
    is_primary_pov: bool = False
    thought_access_count: int = 0


@dataclass
class POVInstance:
    """Instance of POV detection"""
    instance_id: str
    content_id: str
    chapter_id: int

    # Location
    paragraph_index: int
    sentence_index: int
    text_excerpt: str

    # POV details
    pov_type: POVType
    character_name: Optional[str] = None
    pronouns_used: List[str] = field(default_factory=list)

    # Analysis
    has_internal_thoughts: bool = False
    has_sensory_details: bool = False
    confidence: float = 0.8

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class POVShift:
    """Detected POV shift"""
    shift_id: str
    content_id: str
    chapter_id: int

    # Location
    from_paragraph: int
    to_paragraph: int
    context: str

    # Shift details
    shift_type: POVShiftType
    from_pov: POVType
    to_pov: POVType
    severity: ShiftSeverity

    # Characters involved
    from_character: Optional[str] = None
    to_character: Optional[str] = None

    # Analysis
    is_intentional: bool = False
    confidence: float = 0.8

    # Suggestions
    suggestions: List[str] = field(default_factory=list)

    # Metadata
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class POVConsistencyReport:
    """Complete POV consistency report"""
    report_id: str
    content_id: str
    chapter_id: int

    # Overall assessment
    primary_pov: POVType
    consistency_score: float  # 0-100, higher = more consistent
    shift_count: int

    # POV distribution
    pov_distribution: Dict[POVType, int] = field(default_factory=dict)

    # Details
    pov_instances: List[POVInstance] = field(default_factory=list)
    shifts: List[POVShift] = field(default_factory=list)

    # Character tracking
    characters: List[POVCharacter] = field(default_factory=list)
    primary_character: Optional[str] = None

    # Issues
    head_hopping_incidents: int = 0
    unintentional_shifts: int = 0

    # Recommendations
    recommendations: List[str] = field(default_factory=list)

    # Metadata
    analyzed_at: datetime = field(default_factory=datetime.utcnow)


class POVDetector:
    """Detect POV in text"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_pov_type(
        self,
        text: str,
        known_characters: List[POVCharacter]
    ) -> Tuple[POVType, Optional[str], float]:
        """Detect POV type and primary character"""
        text_lower = text.lower()

        # First person indicators
        first_person_pronouns = [' i ', ' i\'', ' me ', ' my ', ' mine ', ' myself ']
        first_count = sum(1 for p in first_person_pronouns if p in text_lower)

        # Second person indicators
        second_person_pronouns = [' you ', ' your ', ' yours ', ' yourself ']
        second_count = sum(1 for p in second_person_pronouns if p in text_lower)

        # Third person indicators
        third_person_pronouns = [' he ', ' him ', ' his ', ' she ', ' her ', ' hers ', ' it ', ' its ', ' they ', ' them ', ' their ', ' theirs ']
        third_count = sum(1 for p in third_person_pronouns if p in text_lower)

        # Determine POV type
        if first_count > 0:
            if third_count > first_count:
                # Mixed - likely unintentional shift
                return POVType.THIRD_PERSON_LIMITED, None, 0.6
            return POVType.FIRST_PERSON, "I", 0.9

        if second_count > 0:
            return POVType.SECOND_PERSON, "You", 0.9

        if third_count > 0:
            # Determine if limited or omniscient based on thought access
            thought_indicators = [' thought ', ' felt ', ' wondered ', ' realized ', ' knew ', ' believed ', ' remembered ']
            thought_count = sum(1 for ind in thought_indicators if ind in text_lower)

            # Check for multiple characters' thoughts (head hopping)
            character_thoughts = {}
            for char in known_characters:
                if char.character_name.lower() in text_lower:
                    char_name = char.character_name.lower()
                    # Check if this character is thinking
                    for ind in thought_indicators:
                        if re.search(rf'{char_name}.{0,20}{ind}', text_lower):
                            character_thoughts[char_name] = character_thoughts.get(char_name, 0) + 1

            if len(character_thoughts) > 1:
                return POVType.THIRD_PERSON_OMNISCIENT, None, 0.8

            return POVType.THIRD_PERSON_LIMITED, None, 0.8

        # Default to third person limited if no clear indicators
        return POVType.THIRD_PERSON_LIMITED, None, 0.5

    async def detect_pronouns(
        self,
        text: str
    ) -> List[str]:
        """Extract pronouns used in text"""
        pronouns = []

        all_pronouns = [
            'i', 'me', 'my', 'mine', 'myself',
            'you', 'your', 'yours', 'yourself',
            'he', 'him', 'his', 'himself',
            'she', 'her', 'hers', 'herself',
            'it', 'its', 'itself',
            'they', 'them', 'their', 'theirs', 'themselves',
            'we', 'us', 'our', 'ours', 'ourselves'
        ]

        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)

        for word in words:
            if word in all_pronouns:
                if word not in pronouns:
                    pronouns.append(word)

        return pronouns

    async def detect_internal_thoughts(
        self,
        text: str
    ) -> bool:
        """Detect if text contains internal thoughts"""
        thought_indicators = [
            ' thought ', ' felt ', ' wondered ', ' realized ', ' knew ',
            ' believed ', ' remembered ', ' imagined ', ' considered ',
            ' reflected ', ' contemplated ', ' suspected ', ' guessed ',
            ' decided ', ' hoped ', ' feared ', ' wished '
        ]

        text_lower = text.lower()
        return any(ind in text_lower for ind in thought_indicators)

    async def detect_sensory_details(
        self,
        text: str
    ) -> bool:
        """Detect if text contains sensory details"""
        sensory_words = [
            'see', 'saw', 'look', 'watch', 'color', 'bright',
            'hear', 'heard', 'sound', 'loud', 'quiet',
            'smell', 'scent', 'odor', 'fragrance',
            'taste', 'flavor', 'sweet', 'sour',
            'touch', 'feel', 'felt', 'texture', 'soft', 'hard'
        ]

        text_lower = text.lower()
        return any(word in text_lower for word in sensory_words)


class POVShiftDetector:
    """Detect POV shifts between paragraphs"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_shift(
        self,
        from_instance: POVInstance,
        to_instance: POVInstance,
        known_characters: List[POVCharacter]
    ) -> Optional[POVShift]:
        """Detect POV shift between two instances"""

        if from_instance.pov_type == to_instance.pov_type:
            # Same POV type, check for head hopping
            if from_instance.pov_type == POVType.THIRD_PERSON_LIMITED:
                # Check if shifted to different character's POV
                if (from_instance.character_name and
                    to_instance.character_name and
                    from_instance.character_name != to_instance.character_name):

                    return POVShift(
                        shift_id=f"shift_{random.randint(1000, 9999)}",
                        content_id=from_instance.content_id,
                        chapter_id=from_instance.chapter_id,
                        from_paragraph=from_instance.paragraph_index,
                        to_paragraph=to_instance.paragraph_index,
                        context=f"{from_instance.text_excerpt[:50]}... → {to_instance.text_excerpt[:50]}...",
                        shift_type=POVShiftType.HEAD_HOPPING,
                        from_pov=from_instance.pov_type,
                        to_pov=to_instance.pov_type,
                        severity=ShiftSeverity.MODERATE,
                        from_character=from_instance.character_name,
                        to_character=to_instance.character_name,
                        suggestions=[
                            f"Stay in {from_instance.character_name}'s POV throughout this scene",
                            "Consider using a scene break if changing POV",
                            "Rewrite from {from_instance.character_name}'s perspective"
                        ]
                    )

            return None

        # Different POV types
        shift_type = self._determine_shift_type(from_instance.pov_type, to_instance.pov_type)
        severity = self._determine_severity(shift_type)

        return POVShift(
            shift_id=f"shift_{random.randint(1000, 9999)}",
            content_id=from_instance.content_id,
            chapter_id=from_instance.chapter_id,
            from_paragraph=from_instance.paragraph_index,
            to_paragraph=to_instance.paragraph_index,
            context=f"{from_instance.text_excerpt[:50]}... → {to_instance.text_excerpt[:50]}...",
            shift_type=shift_type,
            from_pov=from_instance.pov_type,
            to_pov=to_instance.pov_type,
            severity=severity,
            from_character=from_instance.character_name,
            to_character=to_instance.character_name,
            suggestions=[
                f"Maintain {from_instance.pov_type.value} throughout",
                "Use section breaks if intentional POV change",
                "Rewrite to maintain consistent perspective"
            ]
        )

    def _determine_shift_type(
        self,
        from_pov: POVType,
        to_pov: POVType
    ) -> POVShiftType:
        """Determine type of POV shift"""
        if from_pov == POVType.FIRST_PERSON and to_pov in [POVType.THIRD_PERSON_LIMITED, POVType.THIRD_PERSON_OMNISCIENT]:
            return POVShiftType.FIRST_TO_THIRD

        if from_pov in [POVType.THIRD_PERSON_LIMITED, POVType.THIRD_PERSON_OMNISCIENT] and to_pov == POVType.FIRST_PERSON:
            return POVShiftType.THIRD_TO_FIRST

        if from_pov == POVType.THIRD_PERSON_LIMITED and to_pov == POVType.THIRD_PERSON_OMNISCIENT:
            return POVShiftType.LIMITED_TO_OMNISCIENT

        if from_pov == POVType.THIRD_PERSON_OMNISCIENT and to_pov == POVType.THIRD_PERSON_LIMITED:
            return POVShiftType.OMNISCIENT_TO_LIMITED

        return POVShiftType.UNEXPECTED_SHIFT

    def _determine_severity(self, shift_type: POVShiftType) -> ShiftSeverity:
        """Determine severity of shift"""
        severity_map = {
            POVShiftType.FIRST_TO_THIRD: ShiftSeverity.CRITICAL,
            POVShiftType.THIRD_TO_FIRST: ShiftSeverity.CRITICAL,
            POVShiftType.HEAD_HOPPING: ShiftSeverity.MODERATE,
            POVShiftType.LIMITED_TO_OMNISCIENT: ShiftSeverity.MINOR,
            POVShiftType.OMNISCIENT_TO_LIMITED: ShiftSeverity.MINOR,
            POVShiftType.UNEXPECTED_SHIFT: ShiftSeverity.MAJOR,
        }

        return severity_map.get(shift_type, ShiftSeverity.MODERATE)


class POVCharacterExtractor:
    """Extract and track characters for POV analysis"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_characters(
        self,
        text: str,
        previous_characters: Optional[List[POVCharacter]] = None
    ) -> List[POVCharacter]:
        """Extract characters from text"""
        characters = previous_characters or []

        # Simple name extraction (capitalized words that appear frequently)
        words = re.findall(r'\b[A-Z][a-z]+\b', text)
        word_freq = Counter(words)

        # Common words to exclude
        exclusions = {'The', 'A', 'An', 'And', 'But', 'Or', 'So', 'It', 'This', 'That',
                     'He', 'She', 'They', 'We', 'I', 'You', 'His', 'Her', 'Their', 'My',
                     'When', 'Where', 'What', 'How', 'Why', 'Who', 'Which'}

        # Find potential character names (appear at least 2 times)
        for word, count in word_freq.items():
            if word not in exclusions and count >= 2:
                # Check if already exists
                if not any(c.character_name == word for c in characters):
                    # Determine pronouns
                    pronouns = []
                    if word.endswith('s') or word in ['Alice', 'Catherine', 'Elizabeth']:
                        pronouns = ['she', 'her', 'hers']
                    elif word in ['John', 'James', 'Michael', 'William']:
                        pronouns = ['he', 'him', 'his']
                    else:
                        pronouns = ['they', 'them', 'their']

                    characters.append(POVCharacter(
                        character_id=f"char_{random.randint(1000, 9999)}",
                        character_name=word,
                        pronouns=pronouns
                    ))

        return characters

    async def identify_pov_character(
        self,
        text: str,
        characters: List[POVCharacter],
        pov_type: POVType
    ) -> Optional[str]:
        """Identify which character is the POV character"""
        if pov_type == POVType.FIRST_PERSON:
            return "I"

        if pov_type == POVType.SECOND_PERSON:
            return "You"

        if pov_type in [POVType.THIRD_PERSON_LIMITED, POVType.THIRD_PERSON_OMNISCIENT]:
            # Check for thought patterns
            text_lower = text.lower()

            for char in characters:
                char_name = char.character_name.lower()
                # Look for patterns like "Alice thought" or "he felt"
                # Simple pattern: name followed by space and thought verb
                for thought_verb in ['thought', 'felt', 'wondered', 'realized', 'knew', 'believed']:
                    pattern = rf'{re.escape(char_name)}\s+\w+?\s+{thought_verb}'
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        return char.character_name

                # Also check for direct pattern like "Alice thought"
                for thought_verb in ['thought', 'felt', 'wondered', 'realized', 'knew', 'believed']:
                    pattern = rf'{re.escape(char_name)}\s+{thought_verb}'
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        return char.character_name

                # Check pronoun usage
                for pronoun in char.pronouns:
                    if f' {pronoun} ' in text_lower:
                        # Check if associated with thought verbs
                        for thought_verb in ['thought', 'felt', 'wondered', 'realized']:
                            if re.search(rf'{re.escape(pronoun)}\s+\w+?\s+{thought_verb}', text_lower):
                                return char.character_name

        return None


class POVConsistencyAnalyzer:
    """Main POV consistency analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.pov_detector = POVDetector(db)
        self.shift_detector = POVShiftDetector(db)
        self.character_extractor = POVCharacterExtractor(db)

    async def analyze_pov_consistency(
        self,
        content_id: str,
        chapter_id: int,
        text: str
    ) -> POVConsistencyReport:
        """Analyze POV consistency in text"""

        # Split into paragraphs
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

        # Extract characters
        characters = await self.character_extractor.extract_characters(text)

        # Detect POV for each paragraph
        pov_instances = []
        for para_idx, paragraph in enumerate(paragraphs):
            if len(paragraph) < 20:
                continue

            pov_type, character, confidence = await self.pov_detector.detect_pov_type(paragraph, characters)
            pronouns = await self.pov_detector.detect_pronouns(paragraph)
            has_thoughts = await self.pov_detector.detect_internal_thoughts(paragraph)
            has_sensory = await self.pov_detector.detect_sensory_details(paragraph)

            # Identify POV character
            pov_character = await self.character_extractor.identify_pov_character(
                paragraph, characters, pov_type
            )

            instance = POVInstance(
                instance_id=f"pov_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_id=chapter_id,
                paragraph_index=para_idx,
                sentence_index=0,
                text_excerpt=paragraph[:100],
                pov_type=pov_type,
                character_name=pov_character,
                pronouns_used=pronouns,
                has_internal_thoughts=has_thoughts,
                has_sensory_details=has_sensory,
                confidence=confidence
            )

            pov_instances.append(instance)

        # Detect shifts
        shifts = []
        head_hopping_count = 0
        unintentional_shifts = 0

        for i in range(len(pov_instances) - 1):
            shift = await self.shift_detector.detect_shift(
                pov_instances[i],
                pov_instances[i + 1],
                characters
            )

            if shift:
                shifts.append(shift)

                if shift.shift_type == POVShiftType.HEAD_HOPPING:
                    head_hopping_count += 1

                if shift.shift_type in [POVShiftType.FIRST_TO_THIRD, POVShiftType.THIRD_TO_FIRST]:
                    unintentional_shifts += 1

        # Calculate distribution
        pov_distribution = {}
        for instance in pov_instances:
            pov_distribution[instance.pov_type] = pov_distribution.get(instance.pov_type, 0) + 1

        # Determine primary POV
        if pov_distribution:
            primary_pov = max(pov_distribution, key=pov_distribution.get)
        else:
            primary_pov = POVType.THIRD_PERSON_LIMITED

        # Calculate consistency score
        if len(pov_instances) > 0:
            primary_count = pov_distribution.get(primary_pov, 0)
            consistency_score = (primary_count / len(pov_instances)) * 100
        else:
            consistency_score = 100

        # Reduce score for shifts
        consistency_score -= len(shifts) * 5
        consistency_score = max(0, min(100, consistency_score))

        # Generate recommendations
        recommendations = []
        if head_hopping_count > 0:
            recommendations.append(f"Found {head_hopping_count} instances of head-hopping. Consider staying in one character's POV per scene.")

        if unintentional_shifts > 0:
            recommendations.append(f"Found {unintentional_shifts} major POV shifts. Ensure these are intentional or rewrite for consistency.")

        if len(set(pov_distribution.keys())) > 2:
            recommendations.append("Multiple POV types detected. Stick to one for consistency.")

        # Find primary character
        primary_character = None
        if characters:
            char_pov_count = {}
            for instance in pov_instances:
                if instance.character_name:
                    char_pov_count[instance.character_name] = char_pov_count.get(instance.character_name, 0) + 1

            if char_pov_count:
                primary_character = max(char_pov_count, key=char_pov_count.get)

        return POVConsistencyReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_id=chapter_id,
            primary_pov=primary_pov,
            consistency_score=consistency_score,
            shift_count=len(shifts),
            pov_distribution=pov_distribution,
            pov_instances=pov_instances,
            shifts=shifts,
            characters=characters,
            primary_character=primary_character,
            head_hopping_incidents=head_hopping_count,
            unintentional_shifts=unintentional_shifts,
            recommendations=recommendations
        )

    async def get_shift_suggestions(
        self,
        shift: POVShift
    ) -> List[str]:
        """Get suggestions for fixing POV shift"""
        suggestions = []

        if shift.shift_type == POVShiftType.HEAD_HOPPING:
            suggestions = [
                f"Rewrite the scene from {shift.from_character}'s perspective only",
                f"Use a scene break (*** or #) before switching to {shift.to_character}'s POV",
                f"Consider if this scene needs both POVs or can be shown from one"
            ]

        elif shift.shift_type in [POVShiftType.FIRST_TO_THIRD, POVShiftType.THIRD_TO_FIRST]:
            suggestions = [
                "Choose either first or third person and stick with it",
                "First person creates intimacy; third person creates distance",
                "Rewrite the entire scene in the chosen POV"
            ]

        elif shift.shift_type in [POVShiftType.LIMITED_TO_OMNISCIENT, POVShiftType.OMNISCIENT_TO_LIMITED]:
            suggestions = [
                "Decide if you want limited (one character's thoughts) or omniscient (all-knowing)",
                "Limited creates deeper character connection",
                "Omniscient allows broader scope but less intimacy"
            ]

        else:
            suggestions = [
                "Review the POV change between paragraphs",
                "Ensure the POV shift serves a purpose",
                "Use scene breaks for intentional POV changes"
            ]

        return suggestions

    async def generate_summary(
        self,
        report: POVConsistencyReport
    ) -> str:
        """Generate human-readable summary"""
        lines = [
            f"POV Consistency Analysis - Score: {report.consistency_score:.1f}/100",
            f"Primary POV: {report.primary_pov.value}",
            f"Total Shifts: {report.shift_count}",
            "",
            "POV Distribution:",
        ]

        for pov_type, count in report.pov_distribution.items():
            lines.append(f"  - {pov_type.value}: {count} paragraphs")

        if report.primary_character:
            lines.append(f"\nPrimary POV Character: {report.primary_character}")

        if report.head_hopping_incidents > 0:
            lines.append(f"\nHead-Hopping Incidents: {report.head_hopping_incidents}")

        if report.unintentional_shifts > 0:
            lines.append(f"Unintentional Shifts: {report.unintentional_shifts}")

        if report.recommendations:
            lines.append("\nRecommendations:")
            for rec in report.recommendations:
                lines.append(f"  - {rec}")

        if report.shifts:
            lines.append("\nMajor Shifts:")
            for shift in report.shifts[:5]:
                lines.append(f"  - Paragraph {shift.from_paragraph} → {shift.to_paragraph}: {shift.shift_type.value}")

        return "\n".join(lines)
