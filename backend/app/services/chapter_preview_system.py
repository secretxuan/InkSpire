"""
Intelligent Chapter Preview and Quality Prediction System

This system analyzes chapter outlines before generation, predicts quality,
and provides optimization suggestions to reduce rewrites.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import re
import random
from collections import Counter, defaultdict

from sqlalchemy.ext.asyncio import AsyncSession


class OutlineElementType(str, Enum):
    """Types of outline elements"""
    SCENE = "scene"  # Scene setting
    ACTION = "action"  # Action or event
    DIALOGUE = "dialogue"  # Dialogue exchange
    MONOLOGUE = "monologue"  # Internal thought
    TRANSITION = "transition"  # Scene transition
    CLIMAX = "climax"  # Chapter climax
    RESOLUTION = "resolution"  # Scene/chapter resolution


class QualityMetric(str, Enum):
    """Quality metrics to predict"""
    STRUCTURE = "structure"  # Structural integrity
    PACING = "pacing"  # Pacing and rhythm
    CHARACTER_DEVELOPMENT = "character_development"  # Character arcs
    DIALOGUE_QUALITY = "dialogue_quality"  # Dialogue effectiveness
    DESCRIPTION_QUALITY = "description_quality"  # Descriptive quality
    EMOTIONAL_IMPACT = "emotional_impact"  # Emotional resonance
    PLOT_ADVANCEMENT = "plot_advancement"  # Story progression
    READABILITY = "readability"  # Reading ease


@dataclass
class CharacterAppearance:
    """Character appearance in chapter"""
    appearance_id: str
    content_id: str
    chapter_number: int

    # Character details
    character_name: str
    role: str  # protagonist, antagonist, supporting, minor
    appearance_type: str  # dialogue, action, mentioned, observation

    # Position
    position_in_chapter: float  # 0-1, where in chapter
    scene_count: int  # Number of scenes character appears in

    # Interaction
    interacts_with: List[str] = field(default_factory=list)
    dialogue_lines: int = 0
    action_beats: int = 0

    # Quality
    relevance_score: float = 70.0  # 0-100, how relevant to plot
    development_potential: float = 50.0  # 0-100, character development opportunity

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class PlotPoint:
    """A plot point in the chapter"""
    point_id: str
    content_id: str
    chapter_number: int

    # Plot details
    point_type: str  # introduction, complication, climax, resolution
    description: str
    importance: float  # 0-1, how important

    # Position
    position_in_chapter: float  # 0-1

    # Related elements
    characters_involved: List[str] = field(default_factory=list)
    emotional_tone: str = ""  # tense, emotional, calm, etc.

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ChapterOutline:
    """Chapter outline structure"""
    outline_id: str
    content_id: str
    chapter_number: int

    # Outline content
    summary: str
    key_events: List[str]
    scenes: List[str]

    # Structure
    estimated_word_count: int = 2000
    scene_count: int = 0
    pov_character: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class QualityPrediction:
    """Predicted quality scores for chapter"""
    prediction_id: str
    content_id: str
    chapter_number: int

    # Predicted scores
    structure_score: float  # 0-100
    pacing_score: float  # 0-100
    character_development_score: float  # 0-100
    dialogue_quality_score: float  # 0-100
    description_quality_score: float  # 0-100
    emotional_impact_score: float  # 0-100
    plot_advancement_score: float  # 0-100
    readability_score: float  # 0-100

    # Overall
    overall_quality: float  # 0-100
    quality_tier: str  # excellent, good, fair, poor

    # Confidence
    prediction_confidence: float  # 0-1

    # Issues and suggestions
    potential_issues: List[str] = field(default_factory=list)
    improvement_suggestions: List[str] = field(default_factory=list)

    # Metadata
    predicted_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ChapterPreviewReport:
    """Complete chapter preview report"""
    report_id: str
    content_id: str
    chapter_number: int

    # Analysis components
    outline: ChapterOutline
    character_appearances: List[CharacterAppearance]
    plot_points: List[PlotPoint]
    quality_prediction: QualityPrediction

    # Recommendations
    structure_recommendations: List[str] = field(default_factory=list)
    character_recommendations: List[str] = field(default_factory=list)
    plot_recommendations: List[str] = field(default_factory=list)

    # Approval
    ready_for_generation: bool = False
    approval_score: float = 0.0  # 0-100

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class OutlineAnalyzer:
    """Analyze chapter outlines"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_outline(
        self,
        chapter_number: int,
        outline_text: str,
        content_id: str
    ) -> ChapterOutline:
        """Analyze chapter outline"""

        # Parse outline
        lines = outline_text.strip().split('\n')

        # Extract summary
        summary = await self._extract_summary(lines)

        # Extract key events
        key_events = await self._extract_key_events(lines)

        # Extract scenes
        scenes = await self._extract_scenes(lines)

        # Estimate word count
        word_count = await self._estimate_word_count(outline_text)

        # Count scenes
        scene_count = len(scenes)

        # Detect POV character
        pov = await self._detect_pov_character(lines)

        return ChapterOutline(
            outline_id=f"outline_{chapter_number}_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_number=chapter_number,
            summary=summary,
            key_events=key_events,
            scenes=scenes,
            estimated_word_count=word_count,
            scene_count=scene_count,
            pov_character=pov
        )

    async def _extract_summary(self, lines: List[str]) -> str:
        """Extract chapter summary from outline"""

        # First non-empty line is likely summary
        for line in lines:
            if line.strip() and not line.strip().startswith('-'):
                return line.strip()

        return "Chapter summary not found"

    async def _extract_key_events(self, lines: List[str]) -> List[str]:
        """Extract key events from outline"""

        events = []

        for line in lines:
            # Look for bullet points or numbered lists
            if line.strip().startswith(('-', '•', '*')):
                events.append(line.strip()[1:].strip())
            elif re.match(r'^\d+\.', line.strip()):
                events.append(line.strip())

        return events

    async def _extract_scenes(self, lines: List[str]) -> List[str]:
        """Extract scene descriptions"""

        scenes = []

        for line in lines:
            # Look for scene indicators
            if any(word in line.lower() for word in ['scene', 'location', 'setting']):
                scenes.append(line.strip())

        return scenes

    async def _estimate_word_count(self, outline_text: str) -> int:
        """Estimate chapter word count from outline"""

        # Base estimation
        word_count = 2000

        # Adjust based on outline length
        outline_words = len(outline_text.split())
        if outline_words > 100:
            word_count = 2500
        elif outline_words < 50:
            word_count = 1500

        return word_count

    async def _detect_pov_character(self, lines: List[str]) -> str:
        """Detect POV character from outline"""

        # Look for character names
        character_mentions = defaultdict(int)

        for line in lines:
            # Find capitalized words that might be names
            words = line.split()
            for word in words:
                if word[0].isupper() and len(word) > 2 and word not in ['The', 'A', 'An', 'In', 'On', 'At']:
                    character_mentions[word] += 1

        # Most mentioned character is likely POV
        if character_mentions:
            return max(character_mentions, key=character_mentions.get)

        return "Unknown"


class CharacterScheduler:
    """Schedule and analyze character appearances"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def schedule_characters(
        self,
        chapter_number: int,
        outline: ChapterOutline,
        content_id: str
    ) -> List[CharacterAppearance]:
        """Schedule character appearances in chapter"""

        appearances = []

        # Extract characters from outline
        characters = await self._extract_characters(outline)

        # Create appearance for each character
        for character, role in characters.items():
            appearance = CharacterAppearance(
                appearance_id=f"appearance_{chapter_number}_{character}_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_number=chapter_number,
                character_name=character,
                role=role,
                appearance_type="action",
                position_in_chapter=0.5,
                scene_count=1,
                relevance_score=70.0,
                development_potential=50.0
            )
            appearances.append(appearance)

        return appearances

    async def _extract_characters(self, outline: ChapterOutline) -> Dict[str, str]:
        """Extract characters and their roles from outline"""

        characters = {}

        # Analyze summary
        words = outline.summary.split()

        # Find capitalized words (potential character names)
        for word in words:
            if word[0].isupper() and len(word) > 2 and word not in ['The', 'A', 'An', 'In', 'On', 'At']:
                if word not in characters:
                    # Determine role
                    if any(keyword in outline.summary.lower() for keyword in ['protagonist', 'hero', 'main']):
                        characters[word] = "protagonist"
                    elif any(keyword in outline.summary.lower() for keyword in ['villain', 'antagonist', 'enemy']):
                        characters[word] = "antagonist"
                    else:
                        characters[word] = "supporting"

        return characters


class PlotRhythmEvaluator:
    """Evaluate plot rhythm and pacing"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def evaluate_rhythm(
        self,
        chapter_number: int,
        outline: ChapterOutline,
        content_id: str
    ) -> List[PlotPoint]:
        """Evaluate plot rhythm and identify key plot points"""

        plot_points = []

        # Analyze key events
        for i, event in enumerate(outline.key_events):
            # Determine plot point type
            point_type = await self._classify_plot_point(event)

            # Calculate importance
            importance = await self._calculate_importance(event, i, len(outline.key_events))

            # Determine position
            position = i / max(len(outline.key_events), 1)

            plot_point = PlotPoint(
                point_id=f"plot_{chapter_number}_{i}_{random.randint(1000, 9999)}",
                content_id=content_id,
                chapter_number=chapter_number,
                point_type=point_type,
                description=event,
                importance=importance,
                position_in_chapter=position
            )
            plot_points.append(plot_point)

        return plot_points

    async def _classify_plot_point(self, event: str) -> str:
        """Classify the type of plot point"""

        event_lower = event.lower()

        # Check more specific keywords first
        if any(word in event_lower for word in ['climax', 'peak', 'confront', 'battle']):
            return "climax"
        elif any(word in event_lower for word in ['resolve', 'conclude', 'end']):
            return "resolution"
        elif any(word in event_lower for word in ['introduce', 'start']):
            return "introduction"
        elif 'begin' in event_lower and not any(word in event_lower for word in ['battle', 'confront']):
            return "introduction"
        else:
            return "complication"

    async def _calculate_importance(self, event: str, index: int, total: int) -> float:
        """Calculate importance of plot point"""

        # Base importance
        importance = 0.5

        # First and last events are more important
        if index == 0 or index == total - 1:
            importance += 0.3

        # Longer descriptions are more important
        if len(event) > 50:
            importance += 0.2

        return min(1.0, importance)


class QualityPredictor:
    """Predict chapter quality before generation"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def predict_quality(
        self,
        outline: ChapterOutline,
        characters: List[CharacterAppearance],
        plot_points: List[PlotPoint]
    ) -> QualityPrediction:
        """Predict chapter quality from outline"""

        # Calculate individual scores
        structure = await self._predict_structure(outline, plot_points)
        pacing = await self._predict_pacing(outline, plot_points)
        char_dev = await self._predict_character_development(characters)
        dialogue = await self._predict_dialogue_quality(outline)
        description = await self._predict_description_quality(outline)
        emotional = await self._predict_emotional_impact(plot_points)
        plot_adv = await self._predict_plot_advancement(plot_points)
        readability = await self._predict_readability(outline)

        # Calculate overall
        overall = (structure + pacing + char_dev + dialogue + description + emotional + plot_adv + readability) / 8

        # Determine tier
        if overall >= 80:
            tier = "excellent"
        elif overall >= 60:
            tier = "good"
        elif overall >= 40:
            tier = "fair"
        else:
            tier = "poor"

        # Generate issues and suggestions
        issues, suggestions = await self._generate_insights(
            outline, characters, plot_points, overall
        )

        return QualityPrediction(
            prediction_id=f"prediction_{outline.chapter_number}_{random.randint(1000, 9999)}",
            content_id=outline.content_id,
            chapter_number=outline.chapter_number,
            structure_score=structure,
            pacing_score=pacing,
            character_development_score=char_dev,
            dialogue_quality_score=dialogue,
            description_quality_score=description,
            emotional_impact_score=emotional,
            plot_advancement_score=plot_adv,
            readability_score=readability,
            overall_quality=overall,
            quality_tier=tier,
            prediction_confidence=0.75,
            potential_issues=issues,
            improvement_suggestions=suggestions
        )

    async def _predict_structure(self, outline: ChapterOutline, plot_points: List[PlotPoint]) -> float:
        """Predict structural quality"""

        score = 70.0

        # Has scenes
        if outline.scene_count >= 2:
            score += 15

        # Has plot points
        if len(plot_points) >= 3:
            score += 15

        return min(100, score)

    async def _predict_pacing(self, outline: ChapterOutline, plot_points: List[PlotPoint]) -> float:
        """Predict pacing quality"""

        score = 70.0

        # Has climax
        has_climax = any(p.point_type == "climax" for p in plot_points)
        if has_climax:
            score += 20

        # Multiple plot points
        if len(plot_points) >= 3:
            score += 10

        return min(100, score)

    async def _predict_character_development(self, characters: List[CharacterAppearance]) -> float:
        """Predict character development quality"""

        score = 70.0

        # Has multiple characters
        if len(characters) >= 2:
            score += 15

        # Has protagonist
        has_protagonist = any(c.role == "protagonist" for c in characters)
        if has_protagonist:
            score += 15

        return min(100, score)

    async def _predict_dialogue_quality(self, outline: ChapterOutline) -> float:
        """Predict dialogue quality"""

        score = 70.0

        # Check for dialogue indicators in outline
        dialogue_indicators = ['conversation', 'dialogue', 'talk', 'discuss', 'argue']
        has_dialogue = any(indicator in outline.summary.lower() for indicator in dialogue_indicators)

        if has_dialogue:
            score += 20

        return min(100, score)

    async def _predict_description_quality(self, outline: ChapterOutline) -> float:
        """Predict descriptive quality"""

        score = 70.0

        # Check for description indicators
        desc_indicators = ['describe', 'description', 'setting', 'scene']
        has_description = any(indicator in outline.summary.lower() for indicator in desc_indicators)

        if has_description:
            score += 20

        return min(100, score)

    async def _predict_emotional_impact(self, plot_points: List[PlotPoint]) -> float:
        """Predict emotional impact"""

        score = 70.0

        # Has climax (emotional peak)
        has_climax = any(p.point_type == "climax" for p in plot_points)
        if has_climax:
            score += 20

        # Has resolution (emotional closure)
        has_resolution = any(p.point_type == "resolution" for p in plot_points)
        if has_resolution:
            score += 10

        return min(100, score)

    async def _predict_plot_advancement(self, plot_points: List[PlotPoint]) -> float:
        """Predict plot advancement"""

        score = 70.0

        # Multiple plot points indicate advancement
        if len(plot_points) >= 3:
            score += 20

        # Has climax and resolution
        has_climax = any(p.point_type == "climax" for p in plot_points)
        has_resolution = any(p.point_type == "resolution" for p in plot_points)

        if has_climax and has_resolution:
            score += 10

        return min(100, score)

    async def _predict_readability(self, outline: ChapterOutline) -> float:
        """Predict readability"""

        score = 80.0  # Base score - most content is readable

        # Appropriate word count
        if 1500 <= outline.estimated_word_count <= 3000:
            score += 15

        return min(100, score)

    async def _generate_insights(
        self,
        outline: ChapterOutline,
        characters: List[CharacterAppearance],
        plot_points: List[PlotPoint],
        overall: float
    ) -> Tuple[List[str], List[str]]:
        """Generate potential issues and improvement suggestions"""

        issues = []
        suggestions = []

        # Check outline completeness
        if not outline.summary or outline.summary == "Chapter summary not found":
            issues.append("Outline lacks clear summary")
            suggestions.append("Add a clear chapter summary")

        if outline.scene_count < 2:
            issues.append("Chapter has too few scenes")
            suggestions.append("Consider adding more scenes for variety")

        if len(plot_points) < 3:
            issues.append("Insufficient plot points")
            suggestions.append("Add more plot developments")

        if not any(c.role == "protagonist" for c in characters):
            issues.append("No clear protagonist")
            suggestions.append("Clarify protagonist's role")

        return issues, suggestions


class ChapterPreviewSystem:
    """Main chapter preview system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.outline_analyzer = OutlineAnalyzer(db)
        self.character_scheduler = CharacterScheduler(db)
        self.plot_evaluator = PlotRhythmEvaluator(db)
        self.quality_predictor = QualityPredictor(db)

    async def preview_chapter(
        self,
        content_id: str,
        chapter_number: int,
        outline_text: str
    ) -> ChapterPreviewReport:
        """Generate complete chapter preview"""

        # Analyze outline
        outline = await self.outline_analyzer.analyze_outline(
            chapter_number,
            outline_text,
            content_id
        )

        # Schedule characters
        characters = await self.character_scheduler.schedule_characters(
            chapter_number,
            outline,
            content_id
        )

        # Evaluate plot rhythm
        plot_points = await self.plot_evaluator.evaluate_rhythm(
            chapter_number,
            outline,
            content_id
        )

        # Predict quality
        quality = await self.quality_predictor.predict_quality(
            outline,
            characters,
            plot_points
        )

        # Generate recommendations
        structure_recs = await self._generate_structure_recommendations(outline, plot_points)
        character_recs = await self._generate_character_recommendations(characters)
        plot_recs = await self._generate_plot_recommendations(plot_points)

        # Calculate approval score
        approval = await self._calculate_approval_score(quality, structure_recs, character_recs, plot_recs)

        # Determine if ready for generation
        ready = approval >= 60 and len(quality.potential_issues) == 0

        # Generate summary
        summary = await self._generate_summary(outline, quality, approval)

        return ChapterPreviewReport(
            report_id=f"preview_{chapter_number}_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_number=chapter_number,
            outline=outline,
            character_appearances=characters,
            plot_points=plot_points,
            quality_prediction=quality,
            structure_recommendations=structure_recs,
            character_recommendations=character_recs,
            plot_recommendations=plot_recs,
            ready_for_generation=ready,
            approval_score=approval,
            summary=summary
        )

    async def _generate_structure_recommendations(
        self,
        outline: ChapterOutline,
        plot_points: List[PlotPoint]
    ) -> List[str]:
        """Generate structure recommendations"""

        recommendations = []

        if outline.scene_count < 2:
            recommendations.append("Consider adding 2-3 scenes for better structure")

        if not any(p.point_type == "climax" for p in plot_points):
            recommendations.append("Add a clear climax to the chapter")

        if not any(p.point_type == "resolution" for p in plot_points):
            recommendations.append("Consider adding a resolution scene")

        return recommendations

    async def _generate_character_recommendations(
        self,
        characters: List[CharacterAppearance]
    ) -> List[str]:
        """Generate character recommendations"""

        recommendations = []

        if len(characters) < 2:
            recommendations.append("Consider adding more characters for interaction")

        if not any(c.role == "antagonist" for c in characters):
            recommendations.append("Consider adding antagonist for conflict")

        return recommendations

    async def _generate_plot_recommendations(
        self,
        plot_points: List[PlotPoint]
    ) -> List[str]:
        """Generate plot recommendations"""

        recommendations = []

        if len(plot_points) < 3:
            recommendations.append("Add more plot developments for engagement")

        # Check for climax placement
        climax_points = [p for p in plot_points if p.point_type == "climax"]
        if climax_points:
            climax = climax_points[0]
            if climax.position_in_chapter < 0.6 or climax.position_in_chapter > 0.9:
                recommendations.append("Consider positioning climax around 70-80% through chapter")

        return recommendations

    async def _calculate_approval_score(
        self,
        quality: QualityPrediction,
        structure_recs: List[str],
        character_recs: List[str],
        plot_recs: List[str]
    ) -> float:
        """Calculate approval score for generation"""

        score = quality.overall_quality

        # Deduct for recommendations
        score -= len(structure_recs) * 5
        score -= len(character_recs) * 3
        score -= len(plot_recs) * 4

        # Deduct for issues
        score -= len(quality.potential_issues) * 10

        return max(0, min(100, score))

    async def _generate_summary(
        self,
        outline: ChapterOutline,
        quality: QualityPrediction,
        approval: float
    ) -> str:
        """Generate preview summary"""

        lines = [
            "Chapter Preview Report",
            f"Chapter: {outline.chapter_number}",
            f"Predicted Quality: {quality.overall_quality:.1f}/100 ({quality.quality_tier})",
            f"Approval Score: {approval:.1f}/100",
            f"Ready for Generation: {'Yes' if approval >= 60 else 'No'}",
            ""
        ]

        if quality.potential_issues:
            lines.append("Potential Issues:")
            for issue in quality.potential_issues:
                lines.append(f"  - {issue}")
            lines.append("")

        if quality.improvement_suggestions:
            lines.append("Suggestions:")
            for suggestion in quality.improvement_suggestions[:3]:
                lines.append(f"  - {suggestion}")

        return "\n".join(lines)
