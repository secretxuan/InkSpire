"""
Multi-Character Dialogue Attribution System

This module provides intelligent dialogue attribution tracking for scenes
with multiple characters, ensuring clear speaker identification and
reducing repetitive dialogue tags.

Key features:
- Dialogue speaker tracking across scenes
- Tag necessity analysis (when "he said" can be omitted)
- Multi-character dialogue scene management
- Attribution ambiguity detection
- Dialogue rhythm optimization
- Speaker inference from context

Round 196: 多角色对话归属系统
"""

from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import logging
import re
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


class DialogueTagType(str, Enum):
    """Types of dialogue tags"""
    EXPLICIT = "explicit"  # "张三说道"
    IMPLICIT = "implicit"  # Context implies speaker
    ACTION = "action"  # "张三笑了，"hello""
    NONE = "none"  # No tag needed (alternating dialogue)


class AttributionConfidence(str, Enum):
    """Confidence level in speaker attribution"""
    CERTAIN = "certain"  # 100% sure
    HIGH = "high"  # >75% confident
    MEDIUM = "medium"  # 50-75% confident
    LOW = "low"  # <50% confident
    AMBIGUOUS = "ambiguous"  # Cannot determine


@dataclass
class DialogueLine:
    """A single line of dialogue"""
    content: str  # The actual dialogue text
    speaker: Optional[str] = None  # Who said it
    tag_type: DialogueTagType = DialogueTagType.EXPLICIT
    confidence: AttributionConfidence = AttributionConfidence.CERTAIN
    line_number: int = 0

    # Position in text
    char_start: int = 0
    char_end: int = 0

    # Context
    preceding_action: str = ""  # Action before dialogue
    following_action: str = ""  # Action after dialogue


@dataclass
class DialogueScene:
    """A scene with dialogue between characters"""
    scene_id: str
    chapter_number: int
    characters_present: Set[str] = field(default_factory=set)

    # Dialogue lines
    dialogue_lines: List[DialogueLine] = field(default_factory=list)

    # Scene context
    scene_start: int = 0
    scene_end: int = 0

    # Metadata
    dominant_speaker: Optional[str] = None
    dialogue_turns: int = 0


@dataclass
class AttributionIssue:
    """Issue with dialogue attribution"""
    issue_type: str  # "ambiguous", "repetitive", "missing", "confusing"
    severity: str  # "error", "warning", "info"
    location: int  # Character position
    description: str

    # Suggested fix
    suggested_tag: str = ""
    suggested_speaker: str = ""


@dataclass
class DialogueAttributionReport:
    """Report for dialogue attribution analysis"""
    total_dialogue_lines: int = 0
    attributed_lines: int = 0
    unattributed_lines: int = 0

    # Quality metrics
    tag_repetitiveness: float = 0.0  # 0-1, how repetitive tags are
    attribution_clarity: float = 0.0  # 0-1, how clear speakers are
    dialogue_rhythm: float = 0.0  # 0-1, how good the dialogue flow is

    # Issues found
    issues: List[AttributionIssue] = field(default_factory=list)

    # Statistics
    explicit_tag_count: int = 0
    implicit_tag_count: int = 0
    no_tag_count: int = 0

    # Speaker distribution
    speaker_participation: Dict[str, int] = field(default_factory=dict)


class DialogueSpeakerTracker:
    """
    Track dialogue speakers throughout a scene

    Maintains context of who's speaking and when.
    """

    def __init__(self):
        """Initialize DialogueSpeakerTracker"""
        self.scene_context: Optional[DialogueScene] = None
        self.speaker_history: deque = deque(maxlen=5)  # Last 5 speakers
        self.dialogue_patterns: Dict[str, List[str]] = defaultdict(list)

    def start_scene(
        self,
        scene_id: str,
        chapter_number: int,
        characters: Set[str]
    ) -> DialogueScene:
        """
        Start tracking a new dialogue scene

        Args:
            scene_id: Scene identifier
            chapter_number: Chapter number
            characters: Characters present in scene

        Returns:
            DialogueScene
        """
        self.scene_context = DialogueScene(
            scene_id=scene_id,
            chapter_number=chapter_number,
            characters_present=characters
        )

        self.speaker_history.clear()

        logger.info(f"Started dialogue scene {scene_id} with {len(characters)} characters")

        return self.scene_context

    def extract_dialogue_lines(
        self,
        content: str,
        chapter_number: int
    ) -> List[DialogueLine]:
        """
        Extract dialogue lines from content

        Args:
            content: Chapter content
            chapter_number: Chapter number

        Returns:
            List of DialogueLine
        """
        dialogue_lines = []

        # Chinese dialogue markers: "「」"『』""
        patterns = [
            r'「([^」]*)」',  # 「...」
            r'『([^』]*)』',  # 『...』
            r'"([^"]*)"',    # "..."
        ]

        char_position = 0
        line_number = 0

        for pattern in patterns:
            for match in re.finditer(pattern, content):
                dialogue_text = match.group(1)
                start_pos = match.start()
                end_pos = match.end()

                # Extract preceding action (before dialogue)
                preceding = content[max(0, start_pos - 50):start_pos]

                # Extract following action (after dialogue)
                following = content[end_pos:min(len(content), end_pos + 50)]

                # Try to identify speaker
                speaker, confidence = self._identify_speaker_from_context(
                    dialogue_text, preceding, following
                )

                dialogue_line = DialogueLine(
                    content=dialogue_text,
                    speaker=speaker,
                    confidence=confidence,
                    line_number=line_number,
                    char_start=start_pos,
                    char_end=end_pos,
                    preceding_action=preceding,
                    following_action=following
                )

                dialogue_lines.append(dialogue_line)
                line_number += 1

                # Track speaker
                if speaker:
                    self.speaker_history.append(speaker)
                    self.dialogue_patterns[speaker].append(dialogue_text)

        return dialogue_lines

    def _identify_speaker_from_context(
        self,
        dialogue: str,
        preceding: str,
        following: str
    ) -> Tuple[Optional[str], AttributionConfidence]:
        """
        Identify speaker from surrounding context

        Args:
            dialogue: The dialogue text
            preceding: Text before dialogue
            following: Text after dialogue

        Returns:
            (speaker_name, confidence)
        """
        if not self.scene_context:
            return None, AttributionConfidence.AMBIGUOUS

        # Check for explicit tag in preceding text
        # Pattern: "张三说道", "李四：", etc.
        tag_patterns = [
            r'([\u4e00-\u9fa5]{2,4})(说道|道|曰|问|答|喊|叫|笑|叹|怒)',
            r'([\u4e00-\u9fa5]{2,4})[：:]',
        ]

        for pattern in tag_patterns:
            match = re.search(pattern, preceding[-20:])  # Check last 20 chars
            if match:
                speaker = match.group(1)
                if speaker in self.scene_context.characters_present:
                    return speaker, AttributionConfidence.CERTAIN

        # Check for action beat
        # Pattern: "张三笑了，"你好""
        action_pattern = r'([\u4e00-\u9fa5]{2,4})(了|着|过|一笑|点头|摇头|皱眉)'
        match = re.search(action_pattern, preceding[-30:])
        if match:
            speaker = match.group(1)
            if speaker in self.scene_context.characters_present:
                return speaker, AttributionConfidence.HIGH

        # Use recent speaker history (alternating pattern)
        if len(self.speaker_history) > 0:
            # In 2-person dialogue, speakers usually alternate
            if len(self.scene_context.characters_present) == 2:
                last_speaker = self.speaker_history[-1]
                other_speakers = self.scene_context.characters_present - {last_speaker}
                if len(other_speakers) == 1:
                    inferred_speaker = other_speakers.pop()
                    return inferred_speaker, AttributionConfidence.HIGH

        # Check following text for speaker clues
        # Pattern: "..."Hello," he said."
        following_tag_patterns = [
            r'([\u4e00-\u9fa5]{2,4})(说道|道|问)',
            r'([\u4e00-\u9fa5]{2,4})[说问道]'
        ]

        for pattern in following_tag_patterns:
            match = re.search(pattern, following[:30])
            if match:
                speaker = match.group(1)
                if speaker in self.scene_context.characters_present:
                    return speaker, AttributionConfidence.CERTAIN

        # Cannot determine
        return None, AttributionConfidence.AMBIGUOUS

    def infer_speaker_for_line(
        self,
        dialogue_line: DialogueLine
    ) -> Tuple[Optional[str], AttributionConfidence]:
        """
        Infer speaker for a dialogue line using context

        Args:
            dialogue_line: The dialogue line to analyze

        Returns:
            (inferred_speaker, confidence)
        """
        if not self.scene_context:
            return None, AttributionConfidence.AMBIGUOUS

        # Use existing identification if available
        if dialogue_line.speaker:
            return dialogue_line.speaker, dialogue_line.confidence

        # Try to infer from patterns
        return self._identify_speaker_from_context(
            dialogue_line.content,
            dialogue_line.preceding_action,
            dialogue_line.following_action
        )


class DialogueTagAnalyzer:
    """
    Analyze dialogue tag usage and necessity

    Determines when tags can be omitted and when they're essential.
    """

    def __init__(self):
        """Initialize DialogueTagAnalyzer"""
        self.tag_patterns = {
            'explicit': [r'说道', r'道', r'曰', r'问', r'答'],
            'action': [r'笑了', r'点头', r'摇头', r'皱眉', r'叹气']
        }

    def analyze_tag_necessity(
        self,
        dialogue_line: DialogueLine,
        previous_line: Optional[DialogueLine] = None,
        scene_characters: Set[str] = None
    ) -> Tuple[DialogueTagType, AttributionConfidence]:
        """
        Analyze whether a dialogue tag is necessary

        Args:
            dialogue_line: Current dialogue line
            previous_line: Previous dialogue line
            scene_characters: Characters in scene

        Returns:
            (tag_type, confidence)
        """
        # If speaker is explicitly stated, tag is explicit
        if dialogue_line.speaker and dialogue_line.confidence == AttributionConfidence.CERTAIN:
            # Check if tag can be omitted (alternating dialogue)
            if previous_line and self._can_omit_tag_alternating(
                dialogue_line, previous_line, scene_characters
            ):
                return DialogueTagType.IMPLICIT, AttributionConfidence.HIGH

            # Check for action beat
            if self._has_action_beat(dialogue_line.preceding_action):
                return DialogueTagType.ACTION, dialogue_line.confidence

            return DialogueTagType.EXPLICIT, dialogue_line.confidence

        # If speaker is inferred with high confidence
        if dialogue_line.confidence in [AttributionConfidence.HIGH, AttributionConfidence.CERTAIN]:
            return DialogueTagType.IMPLICIT, dialogue_line.confidence

        # If uncertain, tag is needed
        return DialogueTagType.EXPLICIT, AttributionConfidence.MEDIUM

    def _can_omit_tag_alternating(
        self,
        current: DialogueLine,
        previous: DialogueLine,
        characters: Set[str]
    ) -> bool:
        """
        Check if tag can be omitted in alternating dialogue

        Args:
            current: Current dialogue line
            previous: Previous dialogue line
            characters: Characters in scene

        Returns:
            True if tag can be omitted
        """
        # Only works in 2-person scenes
        if not characters or len(characters) != 2:
            return False

        # Both lines must have clear speakers
        if not current.speaker or not previous.speaker:
            return False

        # Speakers must be different
        if current.speaker == previous.speaker:
            return False

        # Both must have high confidence
        if current.confidence not in [AttributionConfidence.HIGH, AttributionConfidence.CERTAIN]:
            return False

        if previous.confidence not in [AttributionConfidence.HIGH, AttributionConfidence.CERTAIN]:
            return False

        # Can omit tag
        return True

    def _has_action_beat(self, preceding_text: str) -> bool:
        """Check if there's an action beat instead of dialogue tag"""
        action_indicators = [
            '笑了', '点头', '摇头', '皱眉', '叹气',
            '冷笑', '苦笑', '大笑', '轻声', '大声'
        ]

        return any(indicator in preceding_text for indicator in action_indicators)


class DialogueAttributionValidator:
    """
    Validate dialogue attribution for issues

    Detects ambiguity, repetition, and confusion.
    """

    def __init__(self):
        """Initialize DialogueAttributionValidator"""
        self.repetitive_tag_threshold = 3  # Same tag 3 times in a row

    def validate_scene(
        self,
        scene: DialogueScene
    ) -> List[AttributionIssue]:
        """
        Validate a dialogue scene for attribution issues

        Args:
            scene: Dialogue scene to validate

        Returns:
            List of AttributionIssue
        """
        issues = []

        # Check for ambiguous attributions
        ambiguous_issues = self._check_ambiguous_attributions(scene)
        issues.extend(ambiguous_issues)

        # Check for repetitive tags
        repetitive_issues = self._check_repetitive_tags(scene)
        issues.extend(repetitive_issues)

        # Check for missing attributions
        missing_issues = self._check_missing_attributions(scene)
        issues.extend(missing_issues)

        # Check for confusing multi-character scenes
        confusion_issues = self._check_confusing_scenes(scene)
        issues.extend(confusion_issues)

        return issues

    def _check_ambiguous_attributions(
        self,
        scene: DialogueScene
    ) -> List[AttributionIssue]:
        """Check for ambiguous speaker attributions"""
        issues = []

        for i, line in enumerate(scene.dialogue_lines):
            if line.confidence in [AttributionConfidence.LOW, AttributionConfidence.AMBIGUOUS]:
                issue = AttributionIssue(
                    issue_type="ambiguous",
                    severity="warning",
                    location=line.char_start,
                    description=f"Line {i+1}: Speaker attribution is ambiguous - '{line.content[:20]}...'",
                    suggested_speaker=self._suggest_speaker_for_ambiguous(line, scene)
                )
                issues.append(issue)

        return issues

    def _check_repetitive_tags(
        self,
        scene: DialogueScene
    ) -> List[AttributionIssue]:
        """Check for repetitive dialogue tags"""
        issues = []

        consecutive_same_tags = 0
        last_tag_type = None
        last_speaker = None

        for i, line in enumerate(scene.dialogue_lines):
            current_tag = line.tag_type
            current_speaker = line.speaker

            # Check if same speaker using same tag type
            if current_speaker == last_speaker and current_tag == last_tag_type:
                if current_tag == DialogueTagType.EXPLICIT:
                    consecutive_same_tags += 1

                    if consecutive_same_tags >= self.repetitive_tag_threshold:
                        issue = AttributionIssue(
                            issue_type="repetitive",
                            severity="warning",
                            location=line.char_start,
                            description=f"Line {i+1}: Repetitive 'X said' pattern - consider varying tags or using action beats",
                            suggested_tag="Consider: action beat, implicit attribution, or no tag"
                        )
                        issues.append(issue)
            else:
                consecutive_same_tags = 0

            last_tag_type = current_tag
            last_speaker = current_speaker

        return issues

    def _check_missing_attributions(
        self,
        scene: DialogueScene
    ) -> List[AttributionIssue]:
        """Check for missing required attributions"""
        issues = []

        for i, line in enumerate(scene.dialogue_lines):
            # First line usually needs attribution
            if i == 0 and not line.speaker:
                issue = AttributionIssue(
                    issue_type="missing",
                    severity="warning",
                    location=line.char_start,
                    description=f"Line {i+1}: First dialogue line lacks attribution",
                    suggested_speaker="Consider adding speaker tag"
                )
                issues.append(issue)

            # After a long pause, re-establish speaker
            if i > 0:
                prev_line = scene.dialogue_lines[i - 1]
                # If previous line was far back or scene changed
                if not line.speaker and len(scene.characters_present) > 2:
                    issue = AttributionIssue(
                        issue_type="missing",
                        severity="info",
                        location=line.char_start,
                        description=f"Line {i+1}: Multi-character scene needs attribution",
                        suggested_speaker="Add speaker tag for clarity"
                    )
                    issues.append(issue)

        return issues

    def _check_confusing_scenes(
        self,
        scene: DialogueScene
    ) -> List[AttributionIssue]:
        """Check for confusing multi-character scenes"""
        issues = []

        # Scenes with 3+ characters need careful attribution
        if len(scene.characters_present) >= 3:
            unattributed_count = sum(
                1 for line in scene.dialogue_lines
                if not line.speaker or line.confidence == AttributionConfidence.AMBIGUOUS
            )

            if unattributed_count > len(scene.dialogue_lines) * 0.3:
                issue = AttributionIssue(
                    issue_type="confusing",
                    severity="warning",
                    location=scene.scene_start,
                    description=f"Scene with {len(scene.characters_present)} characters has {unattributed_count} unattributed lines",
                    suggested_speaker="Add more explicit attributions in multi-character scenes"
                )
                issues.append(issue)

        return issues

    def _suggest_speaker_for_ambiguous(
        self,
        line: DialogueLine,
        scene: DialogueScene
    ) -> str:
        """Suggest speaker for ambiguous attribution"""
        if not scene.characters_present:
            return "Unknown"

        # If only one character has spoken much, suggest them
        speaker_counts = defaultdict(int)
        for dialogue_line in scene.dialogue_lines:
            if dialogue_line.speaker:
                speaker_counts[dialogue_line.speaker] += 1

        if speaker_counts:
            most_common = max(speaker_counts, key=speaker_counts.get)
            return f"Consider: {most_common} (most active speaker)"

        return f"One of: {', '.join(list(scene.characters_present)[:3])}"


class DialogueAttributionOptimizer:
    """
    Optimize dialogue attribution for clarity and flow

    Suggests improvements to dialogue tagging.
    """

    def __init__(self):
        """Initialize DialogueAttributionOptimizer"""
        self.tracker = DialogueSpeakerTracker()
        self.tag_analyzer = DialogueTagAnalyzer()
        self.validator = DialogueAttributionValidator()

    def analyze_scene(
        self,
        content: str,
        chapter_number: int,
        scene_id: str,
        characters: Set[str]
    ) -> DialogueAttributionReport:
        """
        Analyze a dialogue scene

        Args:
            content: Scene content
            chapter_number: Chapter number
            scene_id: Scene identifier
            characters: Characters in scene

        Returns:
            DialogueAttributionReport
        """
        # Start scene tracking
        scene = self.tracker.start_scene(scene_id, chapter_number, characters)

        # Extract dialogue lines
        dialogue_lines = self.tracker.extract_dialogue_lines(content, chapter_number)
        scene.dialogue_lines = dialogue_lines

        # Analyze tag necessity for each line
        explicit_count = 0
        implicit_count = 0
        no_tag_count = 0

        for i, line in enumerate(dialogue_lines):
            previous = dialogue_lines[i - 1] if i > 0 else None

            tag_type, _ = self.tag_analyzer.analyze_tag_necessity(
                line, previous, characters
            )

            line.tag_type = tag_type

            if tag_type == DialogueTagType.EXPLICIT:
                explicit_count += 1
            elif tag_type == DialogueTagType.IMPLICIT:
                implicit_count += 1
            else:
                no_tag_count += 1

        # Validate scene
        issues = self.validator.validate_scene(scene)

        # Calculate metrics
        total_lines = len(dialogue_lines)
        attributed_lines = sum(1 for line in dialogue_lines if line.speaker)
        unattributed_lines = total_lines - attributed_lines

        # Calculate repetitiveness
        tag_repetitiveness = self._calculate_repetitiveness(dialogue_lines)

        # Calculate clarity
        attribution_clarity = self._calculate_clarity(dialogue_lines)

        # Calculate rhythm
        dialogue_rhythm = self._calculate_rhythm(dialogue_lines)

        # Speaker participation
        speaker_participation = self._calculate_speaker_participation(dialogue_lines)

        return DialogueAttributionReport(
            total_dialogue_lines=total_lines,
            attributed_lines=attributed_lines,
            unattributed_lines=unattributed_lines,
            tag_repetitiveness=tag_repetitiveness,
            attribution_clarity=attribution_clarity,
            dialogue_rhythm=dialogue_rhythm,
            issues=issues,
            explicit_tag_count=explicit_count,
            implicit_tag_count=implicit_count,
            no_tag_count=no_tag_count,
            speaker_participation=speaker_participation
        )

    def _calculate_repetitiveness(self, lines: List[DialogueLine]) -> float:
        """Calculate how repetitive tags are (0-1, higher is worse)"""
        if len(lines) < 3:
            return 0.0

        repetitive_count = 0
        total_comparisons = 0

        for i in range(1, len(lines)):
            if lines[i].speaker == lines[i-1].speaker:
                if (lines[i].tag_type == lines[i-1].tag_type and
                    lines[i].tag_type == DialogueTagType.EXPLICIT):
                    repetitive_count += 1
            total_comparisons += 1

        return repetitive_count / total_comparisons if total_comparisons > 0 else 0.0

    def _calculate_clarity(self, lines: List[DialogueLine]) -> float:
        """Calculate attribution clarity (0-1, higher is better)"""
        if not lines:
            return 1.0

        clear_count = sum(
            1 for line in lines
            if line.confidence in [AttributionConfidence.CERTAIN, AttributionConfidence.HIGH]
        )

        return clear_count / len(lines)

    def _calculate_rhythm(self, lines: List[DialogueLine]) -> float:
        """Calculate dialogue rhythm quality (0-1, higher is better)"""
        if len(lines) < 3:
            return 1.0

        # Good rhythm: mix of explicit, implicit, and action tags
        tag_variety = len(set(line.tag_type for line in lines))

        # Normalize to 0-1 (max variety is 4 tag types)
        return tag_variety / 4.0

    def _calculate_speaker_participation(
        self,
        lines: List[DialogueLine]
    ) -> Dict[str, int]:
        """Calculate how much each character speaks"""
        participation = defaultdict(int)

        for line in lines:
            if line.speaker:
                participation[line.speaker] += 1

        return dict(participation)


class DialogueAttributionSystem:
    """
    Main system for dialogue attribution analysis

    Combines tracking, analysis, validation, and optimization.
    """

    def __init__(self):
        """Initialize DialogueAttributionSystem"""
        self.optimizer = DialogueAttributionOptimizer()
        self.current_scenes: Dict[str, DialogueScene] = {}

    def analyze_chapter_dialogue(
        self,
        content: str,
        chapter_number: int,
        characters_in_chapter: Set[str]
    ) -> List[DialogueAttributionReport]:
        """
        Analyze all dialogue scenes in a chapter

        Args:
            content: Chapter content
            chapter_number: Chapter number
            characters_in_chapter: All characters appearing in chapter

        Returns:
            List of reports for each dialogue scene
        """
        # Split content into dialogue scenes
        # For simplicity, treat entire chapter as one scene
        # In production, would detect scene boundaries

        scene_id = f"chapter_{chapter_number}_scene_1"

        report = self.optimizer.analyze_scene(
            content,
            chapter_number,
            scene_id,
            characters_in_chapter
        )

        return [report]

    def get_speaker_statistics(
        self,
        reports: List[DialogueAttributionReport]
    ) -> Dict[str, Any]:
        """
        Get aggregate statistics across all scenes

        Args:
            reports: List of attribution reports

        Returns:
            Aggregate statistics
        """
        total_dialogue = sum(r.total_dialogue_lines for r in reports)
        total_attributed = sum(r.attributed_lines for r in reports)
        total_unattributed = sum(r.unattributed_lines for r in reports)

        avg_clarity = sum(r.attribution_clarity for r in reports) / len(reports) if reports else 0
        avg_rhythm = sum(r.dialogue_rhythm for r in reports) / len(reports) if reports else 0
        avg_repetitiveness = sum(r.tag_repetitiveness for r in reports) / len(reports) if reports else 0

        total_issues = sum(len(r.issues) for r in reports)

        return {
            "total_dialogue_lines": total_dialogue,
            "attributed_lines": total_attributed,
            "unattributed_lines": total_unattributed,
            "attribution_rate": total_attributed / total_dialogue if total_dialogue > 0 else 0,
            "avg_clarity": avg_clarity,
            "avg_rhythm": avg_rhythm,
            "avg_repetitiveness": avg_repetitiveness,
            "total_issues": total_issues
        }

    def suggest_improvements(
        self,
        report: DialogueAttributionReport
    ) -> List[str]:
        """
        Suggest improvements based on report

        Args:
            report: Attribution report

        Returns:
            List of improvement suggestions
        """
        suggestions = []

        # Low clarity
        if report.attribution_clarity < 0.7:
            suggestions.append(
                " Attribution clarity is low. Add more explicit speaker tags "
                "or use action beats to clarify speakers."
            )

        # High repetitiveness
        if report.tag_repetitiveness > 0.5:
            suggestions.append(
                "Tags are repetitive. Vary between 'said', 'asked', action beats, "
                "or omit tags where speakers are clear from context."
            )

        # Poor rhythm
        if report.dialogue_rhythm < 0.5:
            suggestions.append(
                "Dialogue rhythm could be improved. Mix explicit tags, "
                "implicit attribution, and action beats for better flow."
            )

        # Many unattributed lines
        if report.unattributed_lines > report.total_dialogue_lines * 0.3:
            suggestions.append(
                f"Many lines ({report.unattributed_lines}) lack attribution. "
                "Consider adding speaker tags for clarity."
            )

        # Add specific issue suggestions
        for issue in report.issues:
            if issue.severity in ["error", "warning"]:
                suggestions.append(f"- {issue.description}")

        return suggestions
