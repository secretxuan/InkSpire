"""
Intelligent Scene Description Completeness and Atmosphere Consistency Analysis System

This system analyzes scene descriptions for sensory completeness,
atmospheric consistency, and plot integration.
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


class SensoryModality(str, Enum):
    """Sensory modalities for scene description"""
    VISUAL = "visual"
    AUDITORY = "auditory"
    OLFACTORY = "olfactory"
    GUSTATORY = "gustatory"
    TACTILE = "tactile"
    PROPRIOCEPTIVE = "proprioceptive"  # Body position, movement
    VESTIBULAR = "vestibular"  # Balance, spatial orientation
    INTEROCEPTIVE = "interoceptive"  # Internal body sensations


class AtmosphereType(str, Enum):
    """Types of atmospheric elements"""
    LIGHTING = "lighting"
    WEATHER = "weather"
    TEMPERATURE = "temperature"
    SOUNDSCAPE = "soundscape"
    COLOR_PALETTE = "color_palette"
    TEXTURE = "texture"
    SCENT_PROFILE = "scent_profile"
    EMOTIONAL_TONE = "emotional_tone"
    TEMPORAL_QUALITY = "temporal_quality"  # Time of day, season


class SceneQuality(str, Enum):
    """Quality dimensions for scene analysis"""
    SENSORY_RICHNESS = "sensory_richness"
    IMMERSION_LEVEL = "immersion_level"
    ATMOSPHERE_CONSISTENCY = "atmosphere_consistency"
    PLOT_RELEVANCE = "plot_relevance"
    SHOW_DONT_TELL = "show_dont_tell"


@dataclass
class SensoryAnalysis:
    """Analysis of sensory modalities in scene"""
    modality: SensoryModality
    presence: float  # 0-100, how much this modality is present
    examples: List[str] = field(default_factory=list)
    quality_score: float = 50.0  # 0-100
    suggestions: List[str] = field(default_factory=list)


@dataclass
class AtmosphereAnalysis:
    """Analysis of atmospheric elements"""
    element_type: AtmosphereType
    detected_elements: List[str] = field(default_factory=list)
    consistency_score: float = 50.0  # 0-100
    emotional_impact: float = 50.0  # 0-100
    suggestions: List[str] = field(default_factory=list)


@dataclass
class SceneDescriptionProfile:
    """Complete profile of scene description"""
    profile_id: str
    content_id: str
    chapter_number: int
    scene_position: int  # Which scene in the chapter

    # Sensory coverage
    sensory_coverage: Dict[SensoryModality, float] = field(default_factory=dict)
    sensory_richness_score: float = 50.0  # 0-100

    # Atmospheric elements
    atmosphere_elements: Dict[AtmosphereType, List[str]] = field(default_factory=dict)
    atmosphere_consistency_score: float = 50.0  # 0-100

    # Quality metrics
    immersion_score: float = 50.0  # 0-100
    show_dont_tell_score: float = 50.0  # 0-100
    overall_quality_score: float = 50.0  # 0-100

    # Issues and suggestions
    missing_modalities: List[SensoryModality] = field(default_factory=list)
    enhancement_suggestions: List[str] = field(default_factory=list)

    # Sample text
    description_sample: str = ""

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SceneComparison:
    """Comparison between multiple scenes"""
    comparison_id: str
    content_id: str
    scene_profiles: List[SceneDescriptionProfile] = field(default_factory=list)

    # Consistency across scenes
    atmosphere_consistency: float = 50.0  # 0-100
    sensory_diversity: float = 50.0  # 0-100

    # Patterns
    common_elements: Dict[str, int] = field(default_factory=dict)
    unique_elements: Dict[int, List[str]] = field(default_factory=dict)  # scene_id -> unique elements

    # Recommendations
    variety_suggestions: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SceneAtmosphereReport:
    """Complete scene atmosphere analysis report"""
    report_id: str
    content_id: str
    chapter_count: int
    total_scenes: int

    # Scene profiles
    scene_profiles: List[SceneDescriptionProfile] = field(default_factory=list)

    # Overall metrics
    avg_sensory_richness: float = 50.0
    avg_atmosphere_consistency: float = 50.0
    avg_immersion: float = 50.0

    # Issues and recommendations
    improvement_recommendations: List[str] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class SensoryAnalyzer:
    """Analyze sensory modalities in scene descriptions"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_sensory_content(
        self,
        scene_text: str
    ) -> Dict[SensoryModality, SensoryAnalysis]:
        """Analyze sensory modalities present in scene"""

        analyses = {}

        # Visual analysis
        visual = await self._analyze_visual(scene_text)
        analyses[SensoryModality.VISUAL] = visual

        # Auditory analysis
        auditory = await self._analyze_auditory(scene_text)
        analyses[SensoryModality.AUDITORY] = auditory

        # Olfactory analysis
        olfactory = await self._analyze_olfactory(scene_text)
        analyses[SensoryModality.OLFACTORY] = olfactory

        # Gustatory analysis
        gustatory = await self._analyze_gustatory(scene_text)
        analyses[SensoryModality.GUSTATORY] = gustatory

        # Tactile analysis
        tactile = await self._analyze_tactile(scene_text)
        analyses[SensoryModality.TACTILE] = tactile

        # Proprioceptive analysis
        proprioceptive = await self._analyze_proprioceptive(scene_text)
        analyses[SensoryModality.PROPRIOCEPTIVE] = proprioceptive

        return analyses

    async def _analyze_visual(self, text: str) -> SensoryAnalysis:
        """Analyze visual elements"""
        visual_indicators = [
            'color', 'bright', 'dark', 'light', 'shadow', 'red', 'blue', 'green',
            'yellow', 'black', 'white', 'saw', 'looked', 'watched', 'gazed',
            'appeared', 'visible', 'sight', 'scene', 'view', 'flash', 'glow',
            'shape', 'size', 'pattern', 'texture', 'sparkle', 'shimmer'
        ]

        text_lower = text.lower()
        matches = [word for word in visual_indicators if word in text_lower]

        # Extract examples
        examples = await self._extract_examples(text, visual_indicators[:5])

        presence = min(100, len(matches) * 8)
        quality = min(100, len(matches) * 10 + len(examples) * 5)

        suggestions = []
        if presence < 30:
            suggestions.append("Add more visual descriptions - colors, lighting, shapes")
        if len(examples) < 2:
            suggestions.append("Include specific visual details and imagery")

        return SensoryAnalysis(
            modality=SensoryModality.VISUAL,
            presence=presence,
            examples=examples,
            quality_score=quality,
            suggestions=suggestions
        )

    async def _analyze_auditory(self, text: str) -> SensoryAnalysis:
        """Analyze auditory elements"""
        auditory_indicators = [
            'heard', 'sound', 'noise', 'voice', 'whisper', 'shout', 'scream',
            'music', 'silence', 'quiet', 'loud', 'soft', 'ring', 'buzz', 'hum',
            'crash', 'thud', 'clang', 'rustle', 'footstep', 'breath', 'laugh',
            'cry', 'echo', 'thunder', 'rain', 'wind', 'sang', 'said'
        ]

        text_lower = text.lower()
        matches = [word for word in auditory_indicators if word in text_lower]

        examples = await self._extract_examples(text, auditory_indicators[:5])

        presence = min(100, len(matches) * 8)
        quality = min(100, len(matches) * 10 + len(examples) * 5)

        suggestions = []
        if presence < 30:
            suggestions.append("Add auditory details - sounds, voices, ambient noise")
        if len(examples) < 2:
            suggestions.append("Include specific sounds and their qualities")

        return SensoryAnalysis(
            modality=SensoryModality.AUDITORY,
            presence=presence,
            examples=examples,
            quality_score=quality,
            suggestions=suggestions
        )

    async def _analyze_olfactory(self, text: str) -> SensoryAnalysis:
        """Analyze olfactory elements"""
        olfactory_indicators = [
            'smell', 'scent', 'odor', 'aroma', 'fragrance', 'perfume', 'stench',
            'whiff', 'nose', 'sniff', 'fresh', 'rotten', 'sweet', 'bitter',
            'flowery', 'musty', 'earthy', 'metallic', 'burnt', 'spicy'
        ]

        text_lower = text.lower()
        matches = [word for word in olfactory_indicators if word in text_lower]

        examples = await self._extract_examples(text, olfactory_indicators[:5])

        presence = min(100, len(matches) * 15)
        quality = min(100, len(matches) * 12 + len(examples) * 8)

        suggestions = []
        if presence < 20:
            suggestions.append("Add olfactory details - smells, scents, odors")

        return SensoryAnalysis(
            modality=SensoryModality.OLFACTORY,
            presence=presence,
            examples=examples,
            quality_score=quality,
            suggestions=suggestions
        )

    async def _analyze_gustatory(self, text: str) -> SensoryAnalysis:
        """Analyze gustatory elements"""
        gustatory_indicators = [
            'taste', 'flavor', 'sweet', 'sour', 'bitter', 'salty', 'umami',
            'delicious', 'tasty', 'ate', 'drank', 'swallowed', 'licked', 'bit',
            'chewed', 'savory', 'spicy', 'bland', 'rich', 'light'
        ]

        text_lower = text.lower()
        matches = [word for word in gustatory_indicators if word in text_lower]

        examples = await self._extract_examples(text, gustatory_indicators[:5])

        presence = min(100, len(matches) * 15)
        quality = min(100, len(matches) * 12 + len(examples) * 8)

        suggestions = []
        if presence < 20:
            suggestions.append("Consider adding taste/flavor descriptions if relevant")

        return SensoryAnalysis(
            modality=SensoryModality.GUSTATORY,
            presence=presence,
            examples=examples,
            quality_score=quality,
            suggestions=suggestions
        )

    async def _analyze_tactile(self, text: str) -> SensoryAnalysis:
        """Analyze tactile elements"""
        tactile_indicators = [
            'touch', 'felt', 'rough', 'smooth', 'soft', 'hard', 'cold', 'warm',
            'hot', 'texture', 'grain', 'slippery', 'sticky', 'dry', 'wet',
            'pressure', 'pain', 'tingle', 'numb', 'brushed', 'grabbed', 'held'
        ]

        text_lower = text.lower()
        matches = [word for word in tactile_indicators if word in text_lower]

        examples = await self._extract_examples(text, tactile_indicators[:5])

        presence = min(100, len(matches) * 8)
        quality = min(100, len(matches) * 10 + len(examples) * 5)

        suggestions = []
        if presence < 30:
            suggestions.append("Add tactile details - textures, temperatures, sensations")

        return SensoryAnalysis(
            modality=SensoryModality.TACTILE,
            presence=presence,
            examples=examples,
            quality_score=quality,
            suggestions=suggestions
        )

    async def _analyze_proprioceptive(self, text: str) -> SensoryAnalysis:
        """Analyze proprioceptive elements (body awareness)"""
        proprioceptive_indicators = [
            'stood', 'sat', 'lay', 'walked', 'ran', 'moved', 'turned', 'bent',
            'reached', 'stretched', 'balanced', 'fell', 'jumped', 'climbed',
            'weight', 'heavy', 'light', 'tired', 'exhausted', 'energetic'
        ]

        text_lower = text.lower()
        matches = [word for word in proprioceptive_indicators if word in text_lower]

        examples = await self._extract_examples(text, proprioceptive_indicators[:5])

        presence = min(100, len(matches) * 6)
        quality = min(100, len(matches) * 8 + len(examples) * 4)

        suggestions = []
        if presence < 20:
            suggestions.append("Add body awareness and movement descriptions")

        return SensoryAnalysis(
            modality=SensoryModality.PROPRIOCEPTIVE,
            presence=presence,
            examples=examples,
            quality_score=quality,
            suggestions=suggestions
        )

    async def _extract_examples(
        self,
        text: str,
        keywords: List[str]
    ) -> List[str]:
        """Extract example phrases containing keywords"""
        examples = []

        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            sentence = sentence.strip()
            if any(keyword in sentence.lower() for keyword in keywords):
                # Extract a snippet around the keyword
                if len(sentence) > 20:
                    examples.append(sentence[:100] + "..." if len(sentence) > 100 else sentence)
                    if len(examples) >= 3:
                        break

        return examples


class AtmosphereAnalyzer:
    """Analyze atmospheric elements in scenes"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_atmosphere(
        self,
        scene_text: str
    ) -> Dict[AtmosphereType, AtmosphereAnalysis]:
        """Analyze atmospheric elements"""

        analyses = {}

        # Lighting
        lighting = await self._analyze_lighting(scene_text)
        analyses[AtmosphereType.LIGHTING] = lighting

        # Weather
        weather = await self._analyze_weather(scene_text)
        analyses[AtmosphereType.WEATHER] = weather

        # Temperature
        temperature = await self._analyze_temperature(scene_text)
        analyses[AtmosphereType.TEMPERATURE] = temperature

        # Soundscape
        soundscape = await self._analyze_soundscape(scene_text)
        analyses[AtmosphereType.SOUNDSCAPE] = soundscape

        # Emotional tone
        emotion = await self._analyze_emotional_tone(scene_text)
        analyses[AtmosphereType.EMOTIONAL_TONE] = emotion

        return analyses

    async def _analyze_lighting(self, text: str) -> AtmosphereAnalysis:
        """Analyze lighting elements"""
        lighting_words = [
            'sun', 'moon', 'light', 'dark', 'shadow', 'bright', 'dim', 'glow',
            'flash', 'dawn', 'dusk', 'twilight', 'midnight', 'noon', 'lamp',
            'candle', 'fire', 'ray', 'beam', 'shimmer', 'gleam'
        ]

        text_lower = text.lower()
        elements = [word for word in lighting_words if word in text_lower]

        consistency = min(100, len(elements) * 15)

        suggestions = []
        if len(elements) < 2:
            suggestions.append("Specify lighting conditions to set the mood")

        return AtmosphereAnalysis(
            element_type=AtmosphereType.LIGHTING,
            detected_elements=elements,
            consistency_score=consistency,
            emotional_impact=50.0,
            suggestions=suggestions
        )

    async def _analyze_weather(self, text: str) -> AtmosphereAnalysis:
        """Analyze weather elements"""
        weather_words = [
            'rain', 'snow', 'wind', 'storm', 'cloud', 'sun', 'fog', 'mist',
            'cold', 'hot', 'humid', 'dry', 'breeze', 'gale', 'thunder',
            'lightning', 'clear', 'overcast', 'drizzle', 'blizzard'
        ]

        text_lower = text.lower()
        elements = [word for word in weather_words if word in text_lower]

        consistency = min(100, len(elements) * 20)

        suggestions = []
        if len(elements) == 0:
            suggestions.append("Consider if weather affects the scene")

        return AtmosphereAnalysis(
            element_type=AtmosphereType.WEATHER,
            detected_elements=elements,
            consistency_score=consistency,
            emotional_impact=50.0,
            suggestions=suggestions
        )

    async def _analyze_temperature(self, text: str) -> AtmosphereAnalysis:
        """Analyze temperature elements"""
        temp_words = [
            'cold', 'hot', 'warm', 'cool', 'freezing', 'boiling', 'chilly',
            'frigid', 'scorching', 'mild', 'temperature', 'heat', 'chill'
        ]

        text_lower = text.lower()
        elements = [word for word in temp_words if word in text_lower]

        consistency = min(100, len(elements) * 20)

        suggestions = []
        if len(elements) == 0:
            suggestions.append("Consider temperature for physical comfort/atmosphere")

        return AtmosphereAnalysis(
            element_type=AtmosphereType.TEMPERATURE,
            detected_elements=elements,
            consistency_score=consistency,
            emotional_impact=50.0,
            suggestions=suggestions
        )

    async def _analyze_soundscape(self, text: str) -> AtmosphereAnalysis:
        """Analyze soundscape elements"""
        sound_words = [
            'quiet', 'noisy', 'silent', 'loud', 'hum', 'buzz', 'rustle',
            'clang', 'thud', 'whisper', 'shout', 'music', 'song', 'cry',
            'laugh', 'footstep', 'breath', 'wind', 'rain'
        ]

        text_lower = text.lower()
        elements = [word for word in sound_words if word in text_lower]

        consistency = min(100, len(elements) * 12)

        suggestions = []
        if len(elements) < 2:
            suggestions.append("Add ambient sounds to create immersive atmosphere")

        return AtmosphereAnalysis(
            element_type=AtmosphereType.SOUNDSCAPE,
            detected_elements=elements,
            consistency_score=consistency,
            emotional_impact=50.0,
            suggestions=suggestions
        )

    async def _analyze_emotional_tone(self, text: str) -> AtmosphereAnalysis:
        """Analyze emotional tone"""
        emotion_words = {
            'tense': ['tense', 'nervous', 'anxious', 'worried'],
            'peaceful': ['peaceful', 'calm', 'serene', 'tranquil'],
            'ominous': ['ominous', 'threatening', 'foreboding', 'menacing'],
            'joyful': ['joyful', 'happy', 'cheerful', 'delighted'],
            'melancholy': ['sad', 'melancholy', 'sorrowful', 'gloomy']
        }

        text_lower = text.lower()
        detected = []

        for tone, words in emotion_words.items():
            if any(word in text_lower for word in words):
                detected.append(tone)

        consistency = min(100, len(detected) * 20)
        impact = min(100, len(detected) * 25)

        suggestions = []
        if len(detected) == 0:
            suggestions.append("Establish emotional tone through sensory details")

        return AtmosphereAnalysis(
            element_type=AtmosphereType.EMOTIONAL_TONE,
            detected_elements=detected,
            consistency_score=consistency,
            emotional_impact=impact,
            suggestions=suggestions
        )


class SceneAtmosphereSystem:
    """Main scene atmosphere analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.sensory_analyzer = SensoryAnalyzer(db)
        self.atmosphere_analyzer = AtmosphereAnalyzer(db)

    async def analyze_scene_description(
        self,
        content_id: str,
        chapter_number: int,
        scene_text: str,
        scene_position: int
    ) -> SceneDescriptionProfile:
        """Analyze a single scene description"""

        # Analyze sensory content
        sensory_analyses = await self.sensory_analyzer.analyze_sensory_content(scene_text)

        sensory_coverage = {}
        total_presence = 0
        modality_count = 0

        missing_modalities = []

        for modality, analysis in sensory_analyses.items():
            sensory_coverage[modality] = analysis.presence
            total_presence += analysis.presence
            if analysis.presence > 0:
                modality_count += 1
            else:
                missing_modalities.append(modality)

        sensory_richness = total_presence / len(sensory_analyses) if sensory_analyses else 0

        # Analyze atmosphere
        atmosphere_analyses = await self.atmosphere_analyzer.analyze_atmosphere(scene_text)

        atmosphere_elements = {}
        total_consistency = 0

        for elem_type, analysis in atmosphere_analyses.items():
            atmosphere_elements[elem_type] = analysis.detected_elements
            total_consistency += analysis.consistency_score

        atmosphere_consistency = total_consistency / len(atmosphere_analyses) if atmosphere_analyses else 0

        # Calculate immersion and show-dont-tell
        immersion_score = await self._calculate_immersion(sensory_analyses, atmosphere_analyses)
        show_dont_tell = await self._calculate_show_dont_tell(scene_text)

        # Overall quality
        overall_quality = (
            sensory_richness * 0.3 +
            atmosphere_consistency * 0.3 +
            immersion_score * 0.2 +
            show_dont_tell * 0.2
        )

        # Generate suggestions
        enhancement_suggestions = await self._generate_suggestions(
            sensory_analyses,
            atmosphere_analyses,
            missing_modalities
        )

        return SceneDescriptionProfile(
            profile_id=f"scene_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_number=chapter_number,
            scene_position=scene_position,
            sensory_coverage=sensory_coverage,
            sensory_richness_score=sensory_richness,
            atmosphere_elements=atmosphere_elements,
            atmosphere_consistency_score=atmosphere_consistency,
            immersion_score=immersion_score,
            show_dont_tell_score=show_dont_tell,
            overall_quality_score=overall_quality,
            missing_modalities=missing_modalities,
            enhancement_suggestions=enhancement_suggestions,
            description_sample=scene_text[:200]
        )

    async def _calculate_immersion(
        self,
        sensory_analyses: Dict[SensoryModality, SensoryAnalysis],
        atmosphere_analyses: Dict[AtmosphereType, AtmosphereAnalysis]
    ) -> float:
        """Calculate immersion score"""

        # Immersion comes from multiple sensory modalities + strong atmosphere
        modalities_present = sum(1 for a in sensory_analyses.values() if a.presence > 30)
        atmosphere_strength = sum(a.consistency_score for a in atmosphere_analyses.values()) / len(atmosphere_analyses) if atmosphere_analyses else 0

        modality_score = min(100, modalities_present * 15)

        return (modality_score + atmosphere_strength) / 2

    async def _calculate_show_dont_tell(self, text: str) -> float:
        """Calculate show-dont-tell score"""

        # Look for telling words
        telling_indicators = [
            'was angry', 'was sad', 'was happy', 'was scared', 'felt',
            'thought that', 'realized that', 'seemed', 'appeared'
        ]

        text_lower = text.lower()
        telling_count = sum(1 for indicator in telling_indicators if indicator in text_lower)

        # Look for showing (sensory details, actions)
        showing_indicators = [
            'shouted', 'whispered', 'grabbed', 'ran', 'cried', 'laughed',
            'color', 'bright', 'dark', 'cold', 'warm', 'smell', 'sound'
        ]

        showing_count = sum(1 for indicator in showing_indicators if indicator in text_lower)

        total = telling_count + showing_count
        if total == 0:
            return 50.0

        showing_ratio = (showing_count / total) * 100
        return showing_ratio

    async def _generate_suggestions(
        self,
        sensory_analyses: Dict[SensoryModality, SensoryAnalysis],
        atmosphere_analyses: Dict[AtmosphereType, AtmosphereAnalysis],
        missing_modalities: List[SensoryModality]
    ) -> List[str]:
        """Generate enhancement suggestions"""

        suggestions = []

        # Sensory suggestions
        for analysis in sensory_analyses.values():
            suggestions.extend(analysis.suggestions)

        # Atmosphere suggestions
        for analysis in atmosphere_analyses.values():
            suggestions.extend(analysis.suggestions)

        # Missing modalities
        if missing_modalities:
            modality_names = [m.value for m in missing_modalities]
            suggestions.append(f"Consider adding {', '.join(modality_names)} details for richer sensory experience")

        return list(set(suggestions))  # Remove duplicates

    async def analyze_chapter_scenes(
        self,
        content_id: str,
        chapter_number: int,
        chapter_content: str
    ) -> SceneAtmosphereReport:
        """Analyze all scenes in a chapter"""

        # Split into scenes
        scene_texts = await self._split_into_scenes(chapter_content)

        # Analyze each scene
        profiles = []
        for i, scene_text in enumerate(scene_texts):
            if len(scene_text.strip()) > 50:  # Only analyze substantial scenes
                profile = await self.analyze_scene_description(
                    content_id,
                    chapter_number,
                    scene_text,
                    i
                )
                profiles.append(profile)

        # Calculate averages
        if profiles:
            avg_sensory = sum(p.sensory_richness_score for p in profiles) / len(profiles)
            avg_atmosphere = sum(p.atmosphere_consistency_score for p in profiles) / len(profiles)
            avg_immersion = sum(p.immersion_score for p in profiles) / len(profiles)
        else:
            avg_sensory = avg_atmosphere = avg_immersion = 50.0

        # Generate recommendations
        recommendations = await self._generate_chapter_recommendations(profiles)

        # Generate summary
        summary = await self._generate_summary(profiles, avg_sensory, avg_atmosphere)

        return SceneAtmosphereReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=1,
            total_scenes=len(profiles),
            scene_profiles=profiles,
            avg_sensory_richness=avg_sensory,
            avg_atmosphere_consistency=avg_atmosphere,
            avg_immersion=avg_immersion,
            improvement_recommendations=recommendations,
            summary=summary
        )

    async def _split_into_scenes(self, content: str) -> List[str]:
        """Split chapter content into scenes"""

        # Simple scene splitting based on blank lines or scene markers
        scene_markers = ['***', '---', '###', 'Scene']

        # First try explicit markers
        for marker in scene_markers:
            if marker in content:
                return [s.strip() for s in content.split(marker) if s.strip()]

        # Fall back to paragraph breaks
        scenes = content.split('\n\n')
        return [s.strip() for s in scenes if s.strip()]

    async def _generate_chapter_recommendations(
        self,
        profiles: List[SceneDescriptionProfile]
    ) -> List[str]:
        """Generate chapter-level recommendations"""

        recommendations = []

        if not profiles:
            return recommendations

        # Check overall sensory richness
        avg_sensory = sum(p.sensory_richness_score for p in profiles) / len(profiles)
        if avg_sensory < 40:
            recommendations.append("Overall sensory richness is low - add more sensory details across scenes")

        # Check atmosphere consistency
        avg_atmosphere = sum(p.atmosphere_consistency_score for p in profiles) / len(profiles)
        if avg_atmosphere < 40:
            recommendations.append("Atmosphere needs strengthening - establish clearer mood and setting")

        # Check for variety
        all_missing = set()
        for profile in profiles:
            all_missing.update(profile.missing_modalities)

        if all_missing:
            recommendations.append(f"Consider incorporating these underused sensory modalities: {', '.join(m.value for m in all_missing)}")

        return recommendations

    async def _generate_summary(
        self,
        profiles: List[SceneDescriptionProfile],
        avg_sensory: float,
        avg_atmosphere: float
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Scene Atmosphere Analysis Report",
            f"Scenes analyzed: {len(profiles)}",
            f"Average sensory richness: {avg_sensory:.1f}/100",
            f"Average atmosphere consistency: {avg_atmosphere:.1f}/100",
            ""
        ]

        if profiles:
            lines.append("Scene-by-Scene Breakdown:")
            for i, profile in enumerate(profiles):
                lines.append(f"\nScene {i + 1}:")
                lines.append(f"  Sensory richness: {profile.sensory_richness_score:.1f}/100")
                lines.append(f"  Atmosphere consistency: {profile.atmosphere_consistency_score:.1f}/100")
                lines.append(f"  Immersion: {profile.immersion_score:.1f}/100")
                if profile.missing_modalities:
                    lines.append(f"  Missing modalities: {', '.join(m.value for m in profile.missing_modalities)}")

        return "\n".join(lines)
