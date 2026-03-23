"""
Intelligent Theme Development and Symbolic Meaning Analysis System

This system analyzes theme development, tracks symbolic patterns, detects theme drift,
and provides suggestions for deepening thematic elements throughout the novel.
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


class ThemeType(str, Enum):
    """Types of literary themes"""
    LOVE = "love"
    DEATH = "death"
    IDENTITY = "identity"
    POWER = "power"
    JUSTICE = "justice"
    FREEDOM = "freedom"
    BETRAYAL = "betrayal"
    REDEMPTION = "redemption"
    SACRIFICE = "sacrifice"
    CORRUPTION = "corruption"
    HOPE = "hope"
    FEAR = "fear"
    FAMILY = "family"
    FRIENDSHIP = "friendship"
    NATURE = "nature"
    TECHNOLOGY = "technology"
    TRADITION = "tradition"


class SymbolType(str, Enum):
    """Types of symbols"""
    OBJECT = "object"  # Physical objects
    COLOR = "color"  # Color symbolism
    ANIMAL = "animal"  # Animal symbolism
    WEATHER = "weather"  # Weather as symbol
    NATURE = "nature"  # Natural elements
    ACTION = "action"  # Recurring actions
    DIALOGUE = "dialogue"  # Significant phrases
    NAME = "name"  # Character names with meaning
    NUMBER = "number"  # Numerical symbolism


class ThematicElement(str, Enum):
    """Types of thematic elements"""
    EXPLICIT_STATEMENT = "explicit_statement"  # Directly stated themes
    SYMBOLIC_IMAGE = "symbolic_image"  # Images representing ideas
    METAPHOR = "metaphor"  # Figurative language
    ALLEGORY = "allegory"  # Story as symbol
    IRONY = "irony"  # Thematic irony
    PARALLEL = "parallel"  # Parallel situations/themes
    CONTRAST = "contrast"  # Opposing themes
    MOTIF = "motif"  # Recurring element


@dataclass
class Symbol:
    """A symbolic element in the story"""
    symbol_id: str
    content_id: str
    symbol_type: SymbolType

    # Symbol details
    name: str  # e.g., "the rose", "the storm"
    description: str
    chapter_appearances: List[int] = field(default_factory=list)

    # Meaning
    possible_meanings: List[str] = field(default_factory=list)
    context_clues: List[str] = field(default_factory=list)

    # Consistency
    consistency_score: float = 50.0  # 0-100

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ThemeOccurrence:
    """An instance where a theme appears"""
    occurrence_id: str
    content_id: str
    theme: ThemeType
    chapter_number: int

    # Details
    context: str = ""  # Surrounding text
    strength: float = 50.0  # 0-100, how strongly theme is presented
    explicitness: float = 50.0  # 0-100, how explicitly stated
    element_type: ThematicElement = ThematicElement.EXPLICIT_STATEMENT

    # Related content
    related_symbols: List[str] = field(default_factory=list)

    # Metadata
    position: float = 0.0  # 0-100 position in chapter
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ThemeDevelopmentProfile:
    """Profile of theme development throughout novel"""
    profile_id: str
    content_id: str
    theme: ThemeType

    # Development metrics
    first_appearance: int = 1  # Chapter number
    last_appearance: int = 1
    occurrence_count: int = 0

    # Presence across chapters
    chapters_present: List[int] = field(default_factory=list)
    presence_density: float = 0.0  # Occurrences per chapter

    # Consistency
    consistency_score: float = 50.0  # 0-100
    development_quality: float = 50.0  # 0-100

    # Associated symbols
    associated_symbols: List[str] = field(default_factory=list)

    # Sample occurrences
    sample_contexts: List[str] = field(default_factory=list)

    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ThemeAnalysisReport:
    """Complete theme development analysis report"""
    report_id: str
    content_id: str
    chapter_count: int

    # Identified themes
    primary_themes: List[ThemeType] = field(default_factory=list)
    theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile] = field(default_factory=dict)

    # Symbols
    identified_symbols: List[Symbol] = field(default_factory=list)

    # Metrics
    thematic_coherence: float = 50.0  # 0-100
    symbol_integration: float = 50.0  # 0-100
    overall_depth: float = 50.0  # 0-100

    # Issues
    theme_drift_issues: List[str] = field(default_factory=list)
    inconsistent_symbols: List[str] = field(default_factory=list)

    # Recommendations
    deepening_suggestions: List[str] = field(default_factory=list)
    symbol_development_suggestions: List[str] = field(default_factory=list)

    # Summary
    summary: str = ""

    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)


class ThemeExtractor:
    """Extract themes from text"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def extract_themes(
        self,
        chapter_number: int,
        chapter_content: str,
        content_id: str
    ) -> List[ThemeOccurrence]:
        """Extract theme occurrences from chapter"""

        occurrences = []

        # Split into paragraphs
        paragraphs = [p.strip() for p in chapter_content.split('\n\n') if p.strip()]

        for i, paragraph in enumerate(paragraphs):
            # Detect themes
            detected_themes = await self._detect_themes_in_text(paragraph)

            for theme in detected_themes:
                occurrence = ThemeOccurrence(
                    occurrence_id=f"theme_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    theme=theme,
                    chapter_number=chapter_number,
                    context=paragraph[:200],
                    strength=await self._calculate_theme_strength(paragraph, theme),
                    explicitness=await self._calculate_explicitness(paragraph, theme),
                    element_type=await self._detect_element_type(paragraph),
                    position=(i / len(paragraphs)) * 100
                )
                occurrences.append(occurrence)

        return occurrences

    async def _detect_themes_in_text(self, text: str) -> List[ThemeType]:
        """Detect which themes are present in text"""

        detected = []
        text_lower = text.lower()

        # Theme keyword mappings
        theme_keywords = {
            ThemeType.LOVE: ['love', 'romance', 'passion', 'heart', 'desire', 'adore', 'affection', 'beloved'],
            ThemeType.DEATH: ['death', 'die', 'died', 'kill', 'murder', 'grave', 'funeral', 'corpse', 'mortality'],
            ThemeType.IDENTITY: ['identity', 'who am i', 'self', 'belong', 'purpose', 'meaning', 'discover myself'],
            ThemeType.POWER: ['power', 'control', 'authority', 'dominance', 'rule', 'command', 'influence'],
            ThemeType.JUSTICE: ['justice', 'fair', 'right', 'wrong', 'moral', 'ethical', 'just', 'unjust'],
            ThemeType.FREEDOM: ['freedom', 'liberty', 'free', 'escape', 'liberate', 'independence', 'choice'],
            ThemeType.BETRAYAL: ['betray', 'traitor', 'backstab', 'deceive', 'lie', 'cheat', 'unfaithful'],
            ThemeType.REDEMPTION: ['redeem', 'save', 'forgive', 'second chance', 'atone', 'make amends'],
            ThemeType.SACRIFICE: ['sacrifice', 'give up', 'selfless', 'forfeit', 'surrender', 'martyr'],
            ThemeType.HOPE: ['hope', 'wish', 'dream', 'believe', 'faith', 'optimism', 'future'],
            ThemeType.FEAR: ['fear', 'scared', 'terror', 'horror', 'dread', 'afraid', 'panic'],
            ThemeType.FAMILY: ['family', 'mother', 'father', 'sibling', 'parent', 'child', 'relative'],
            ThemeType.FRIENDSHIP: ['friend', 'friendship', 'loyal', 'companion', 'together', 'trust'],
            ThemeType.NATURE: ['nature', 'natural', 'earth', 'sky', 'forest', 'ocean', 'mountain', 'environment']
        }

        for theme, keywords in theme_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                detected.append(theme)

        return detected

    async def _calculate_theme_strength(self, text: str, theme: ThemeType) -> float:
        """Calculate how strongly theme is presented"""

        # Count theme-related words
        theme_keywords = {
            ThemeType.LOVE: ['love', 'passion', 'heart'],
            ThemeType.DEATH: ['death', 'die', 'kill'],
            ThemeType.IDENTITY: ['identity', 'self', 'who am i'],
            ThemeType.POWER: ['power', 'control', 'authority'],
            ThemeType.JUSTICE: ['justice', 'fair', 'moral'],
            ThemeType.FREEDOM: ['freedom', 'liberty', 'free'],
            ThemeType.BETRAYAL: ['betray', 'deceive', 'lie'],
            ThemeType.REDEMPTION: ['redeem', 'forgive', 'save'],
            ThemeType.SACRIFICE: ['sacrifice', 'give up', 'selfless'],
            ThemeType.HOPE: ['hope', 'wish', 'dream'],
            ThemeType.FEAR: ['fear', 'scared', 'terror'],
            ThemeType.FAMILY: ['family', 'mother', 'father'],
            ThemeType.FRIENDSHIP: ['friend', 'friendship', 'loyal'],
            ThemeType.NATURE: ['nature', 'natural', 'environment']
        }

        keywords = theme_keywords.get(theme, [])
        text_lower = text.lower()

        count = sum(1 for kw in keywords if kw in text_lower)
        strength = min(100, count * 20)

        return strength

    async def _calculate_explicitness(self, text: str, theme: ThemeType) -> float:
        """Calculate how explicitly theme is stated"""

        # Check for direct statements
        explicit_phrases = [
            f"theme of {theme.value}",
            f"story about {theme.value}",
            f"{theme.value} is"
        ]

        text_lower = text.lower()
        explicit_count = sum(1 for phrase in explicit_phrases if phrase in text_lower)

        if explicit_count > 0:
            return 80.0

        # Check for related words
        return await self._calculate_theme_strength(text, theme) * 0.6

    async def _detect_element_type(self, text: str) -> ThematicElement:
        """Detect what type of thematic element is used"""

        text_lower = text.lower()

        # Check for metaphors
        metaphor_indicators = ['like', 'as if', 'seemed', 'metaphor', 'symbolizes']
        if any(ind in text_lower for ind in metaphor_indicators):
            return ThematicElement.METAPHOR

        # Check for irony
        irony_indicators = ['ironic', 'ironically', 'contrary', 'unexpected']
        if any(ind in text_lower for ind in irony_indicators):
            return ThematicElement.IRONY

        # Check for explicit statement
        if 'theme' in text_lower or 'meaning' in text_lower:
            return ThematicElement.EXPLICIT_STATEMENT

        return ThematicElement.SYMBOLIC_IMAGE


class SymbolAnalyzer:
    """Analyze symbolic elements"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_symbols(
        self,
        content_id: str,
        chapter_data: List[Dict[str, Any]]
    ) -> List[Symbol]:
        """Analyze symbols across all chapters"""

        # Collect potential symbols
        potential_symbols = await self._extract_potential_symbols(chapter_data)

        # Analyze each symbol
        symbols = []
        for symbol_name, appearances in potential_symbols.items():
            if len(appearances) >= 2:  # Only symbols appearing multiple times
                symbol = Symbol(
                    symbol_id=f"symbol_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    symbol_type=await self._classify_symbol_type(symbol_name),
                    name=symbol_name,
                    description=f"Recurring element appearing {len(appearances)} times",
                    chapter_appearances=appearances,
                    possible_meanings=await self._infer_meanings(symbol_name, appearances),
                    consistency_score=await self._calculate_symbol_consistency(symbol_name, chapter_data),
                    context_clues=await self._extract_context_clues(symbol_name, chapter_data[:3])
                )
                symbols.append(symbol)

        return symbols

    async def _extract_potential_symbols(
        self,
        chapter_data: List[Dict[str, Any]]
    ) -> Dict[str, List[int]]:
        """Extract elements that could be symbols"""

        # Look for capitalized words (potential symbols)
        symbol_appearances = defaultdict(list)

        for chapter in chapter_data:
            chapter_num = chapter["chapter_number"]
            content = chapter["content"]

            # Extract potential symbols (capitalized words, colors, animals, etc.)
            words = content.split()

            for word in words:
                # Clean the word
                clean_word = word.strip('.,!?;:"').strip()

                # Check if it could be a symbol
                if await self._is_potential_symbol(clean_word):
                    if chapter_num not in symbol_appearances[clean_word]:
                        symbol_appearances[clean_word].append(chapter_num)

        return symbol_appearances

    async def _is_potential_symbol(self, word: str) -> bool:
        """Check if word could be a symbolic element"""

        # Colors
        colors = ['red', 'blue', 'green', 'yellow', 'black', 'white', 'gold', 'silver']
        if word.lower() in colors:
            return True

        # Animals
        animals = ['bird', 'dog', 'cat', 'lion', 'eagle', 'snake', 'wolf', 'dove', 'raven']
        if word.lower() in animals:
            return True

        # Natural elements
        nature = ['rose', 'storm', 'sun', 'moon', 'star', 'ocean', 'river', 'mountain', 'tree']
        if word.lower() in nature:
            return True

        # Capitalized words (could be proper symbols)
        if len(word) > 3 and word[0].isupper():
            return True

        return False

    async def _classify_symbol_type(self, symbol_name: str) -> SymbolType:
        """Classify the type of symbol"""

        name_lower = symbol_name.lower()

        if name_lower in ['red', 'blue', 'green', 'yellow', 'black', 'white', 'gold', 'silver']:
            return SymbolType.COLOR
        elif name_lower in ['bird', 'dog', 'cat', 'lion', 'eagle', 'snake', 'wolf', 'dove']:
            return SymbolType.ANIMAL
        elif name_lower in ['storm', 'rain', 'sun', 'wind', 'snow']:
            return SymbolType.WEATHER
        elif name_lower in ['rose', 'tree', 'ocean', 'river', 'mountain']:
            return SymbolType.NATURE
        else:
            return SymbolType.OBJECT

    async def _infer_meanings(
        self,
        symbol_name: str,
        appearances: List[int]
    ) -> List[str]:
        """Infer possible meanings of symbol"""

        meanings = []

        # Color meanings
        color_meanings = {
            'red': ['passion', 'danger', 'love', 'violence'],
            'blue': ['sadness', 'calm', 'truth', 'cold'],
            'green': ['nature', 'growth', 'envy', 'life'],
            'white': ['purity', 'innocence', 'death', 'peace'],
            'black': ['death', 'evil', 'mystery', 'power'],
            'gold': ['wealth', 'value', 'success', 'corruption']
        }

        # Animal meanings
        animal_meanings = {
            'eagle': ['freedom', 'power', 'vision'],
            'dove': ['peace', 'love', 'innocence'],
            'snake': ['evil', 'temptation', 'wisdom', 'betrayal'],
            'lion': ['courage', 'power', 'royalty']
        }

        name_lower = symbol_name.lower()

        if name_lower in color_meanings:
            meanings.extend(color_meanings[name_lower])
        elif name_lower in animal_meanings:
            meanings.extend(animal_meanings[name_lower])

        # Add generic meaning if no specific one
        if not meanings:
            meanings.append("thematic significance")

        return meanings[:3]  # Top 3 meanings

    async def _calculate_symbol_consistency(
        self,
        symbol_name: str,
        chapter_data: List[Dict[str, Any]]
    ) -> float:
        """Calculate how consistently symbol is used"""

        # Check if symbol appears in multiple chapters with similar context
        appearances = 0
        total_chapters = len(chapter_data)

        for chapter in chapter_data:
            if symbol_name.lower() in chapter["content"].lower():
                appearances += 1

        if appearances == 0:
            return 0

        # Consistency = appears in good proportion of chapters
        density = appearances / total_chapters
        consistency = min(100, density * 50)

        return consistency

    async def _extract_context_clues(
        self,
        symbol_name: str,
        chapter_data: List[Dict[str, Any]]
    ) -> List[str]:
        """Extract context clues around symbol"""

        clues = []

        for chapter in chapter_data[:3]:  # First 3 chapters
            content = chapter["content"]

            # Find sentences containing the symbol
            sentences = re.split(r'[.!?]+', content)
            for sentence in sentences:
                if symbol_name.lower() in sentence.lower():
                    if len(sentence.strip()) > 10:
                        clues.append(sentence.strip()[:100])
                        if len(clues) >= 3:
                            break

        return clues


class ThemeDevelopmentAnalyzer:
    """Analyze theme development over time"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_theme_development(
        self,
        content_id: str,
        theme_occurrences: List[ThemeOccurrence]
    ) -> Dict[ThemeType, ThemeDevelopmentProfile]:
        """Analyze how themes develop across novel"""

        # Group by theme
        theme_occurrences_dict = defaultdict(list)
        for occurrence in theme_occurrences:
            theme_occurrences_dict[occurrence.theme].append(occurrence)

        # Build profiles
        profiles = {}
        for theme, occurrences in theme_occurrences_dict.items():
            if len(occurrences) >= 1:  # Only themes appearing at least once
                profile = ThemeDevelopmentProfile(
                    profile_id=f"profile_{random.randint(1000, 9999)}",
                    content_id=content_id,
                    theme=theme,
                    first_appearance=min(o.chapter_number for o in occurrences),
                    last_appearance=max(o.chapter_number for o in occurrences),
                    occurrence_count=len(occurrences),
                    chapters_present=sorted(list(set(o.chapter_number for o in occurrences))),
                    presence_density=len(occurrences) / len(set(o.chapter_number for o in occurrences)),
                    development_quality=await self._calculate_development_quality(occurrences),
                    sample_contexts=[o.context for o in occurrences[:3]]
                )
                profiles[theme] = profile

        return profiles

    async def _calculate_development_quality(
        self,
        occurrences: List[ThemeOccurrence]
    ) -> float:
        """Calculate how well theme is developed"""

        if len(occurrences) < 2:
            return 30.0

        # Check spread across chapters
        chapters = list(set(o.chapter_number for o in occurrences))
        chapter_span = max(chapters) - min(chapters) + 1

        if chapter_span == 0:
            return 40.0

        # Good development: appears in multiple chapters with some gaps
        density = len(occurrences) / chapter_span

        if 0.5 <= density <= 2.0:
            return 80.0
        elif density > 2.0:
            return 60.0  # Too dense, might be repetitive
        else:
            return 40.0  # Too sparse


class ThemeDevelopmentSystem:
    """Main theme development analysis system"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.theme_extractor = ThemeExtractor(db)
        self.symbol_analyzer = SymbolAnalyzer(db)
        self.development_analyzer = ThemeDevelopmentAnalyzer(db)

    async def analyze_themes(
        self,
        content_id: str,
        chapter_data: List[Dict[str, str]]  # [{"chapter_number": 1, "content": "..."}, ...]
    ) -> ThemeAnalysisReport:
        """Analyze themes across entire novel"""

        # Extract themes from all chapters
        all_occurrences = []
        for chapter in chapter_data:
            occurrences = await self.theme_extractor.extract_themes(
                chapter["chapter_number"],
                chapter["content"],
                content_id
            )
            all_occurrences.extend(occurrences)

        # Analyze theme development
        theme_profiles = await self.development_analyzer.analyze_theme_development(
            content_id,
            all_occurrences
        )

        # Identify primary themes
        primary_themes = await self._identify_primary_themes(theme_profiles)

        # Analyze symbols
        symbols = await self.symbol_analyzer.analyze_symbols(content_id, chapter_data)

        # Calculate metrics
        coherence = await self._calculate_thematic_coherence(theme_profiles)
        symbol_integration = await self._calculate_symbol_integration(symbols, theme_profiles)
        depth = await self._calculate_overall_depth(theme_profiles, symbols)

        # Identify issues
        drift_issues = await self._detect_theme_drift(theme_profiles)
        inconsistent_symbols = await self._detect_inconsistent_symbols(symbols)

        # Generate recommendations
        theme_suggestions = await self._generate_theme_suggestions(theme_profiles, drift_issues)
        symbol_suggestions = await self._generate_symbol_suggestions(symbols, inconsistent_symbols)

        # Generate summary
        summary = await self._generate_summary(theme_profiles, symbols, primary_themes, coherence)

        return ThemeAnalysisReport(
            report_id=f"report_{random.randint(1000, 9999)}",
            content_id=content_id,
            chapter_count=len(chapter_data),
            primary_themes=primary_themes,
            theme_profiles=theme_profiles,
            identified_symbols=symbols,
            thematic_coherence=coherence,
            symbol_integration=symbol_integration,
            overall_depth=depth,
            theme_drift_issues=drift_issues,
            inconsistent_symbols=inconsistent_symbols,
            deepening_suggestions=theme_suggestions,
            symbol_development_suggestions=symbol_suggestions,
            summary=summary
        )

    async def _identify_primary_themes(
        self,
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile]
    ) -> List[ThemeType]:
        """Identify the primary themes of the novel"""

        # Sort by occurrence count and presence
        sorted_themes = sorted(
            theme_profiles.items(),
            key=lambda x: (x[1].occurrence_count, x[1].chapters_present),
            reverse=True
        )

        # Return top themes
        primary = [theme for theme, profile in sorted_themes[:5] if profile.occurrence_count >= 2]
        return primary

    async def _calculate_thematic_coherence(
        self,
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile]
    ) -> float:
        """Calculate how coherently themes are developed"""

        if not theme_profiles:
            return 50.0

        # Check if themes are developed throughout
        total_span = 0
        total_density = 0

        for profile in theme_profiles.values():
            if profile.chapters_present:
                span = profile.last_appearance - profile.first_appearance + 1
                total_span += span
                total_density += profile.presence_density

        if not theme_profiles:
            return 50.0

        avg_span = total_span / len(theme_profiles)
        avg_density = total_density / len(theme_profiles)

        # Higher span and moderate density = better coherence
        coherence = (avg_span * 0.5 + min(100, avg_density * 30)) * 0.5
        return min(100, coherence)

    async def _calculate_symbol_integration(
        self,
        symbols: List[Symbol],
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile]
    ) -> float:
        """Calculate how well symbols integrate with themes"""

        if not symbols:
            return 50.0

        # Check if symbols have clear meanings
        meaningful_symbols = sum(1 for s in symbols if s.possible_meanings)
        integration = (meaningful_symbols / len(symbols)) * 100 if symbols else 0

        return integration

    async def _calculate_overall_depth(
        self,
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile],
        symbols: List[Symbol]
    ) -> float:
        """Calculate overall thematic depth"""

        # Depth comes from: number of themes, symbol integration, development quality

        theme_count_score = min(100, len(theme_profiles) * 15)
        symbol_score = await self._calculate_symbol_integration(symbols, theme_profiles)

        avg_development = 0
        if theme_profiles:
            avg_development = sum(p.development_quality for p in theme_profiles.values()) / len(theme_profiles)

        depth = (theme_count_score * 0.3 + symbol_score * 0.3 + avg_development * 0.4)
        return depth

    async def _detect_theme_drift(
        self,
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile]
    ) -> List[str]:
        """Detect themes that drift or are abandoned"""

        issues = []

        for theme, profile in theme_profiles.items():
            # Check if theme appears early but not late
            if profile.last_appearance < len(profile.chapters_present) * 0.7:
                issues.append(
                    f"Theme '{theme.value}' appears in early chapters (ch {profile.first_appearance}-{profile.last_appearance}) "
                    f"but may be abandoned - consider reintroducing it"
                )

            # Check for low presence density
            if profile.presence_density < 0.3:
                issues.append(
                    f"Theme '{theme.value}' has low presence density - consider strengthening its role"
                )

        return issues

    async def _detect_inconsistent_symbols(
        self,
        symbols: List[Symbol]
    ) -> List[str]:
        """Detect symbols with inconsistent usage"""

        issues = []

        for symbol in symbols:
            if symbol.consistency_score < 30:
                issues.append(
                    f"Symbol '{symbol.name}' appears inconsistently - consider regularizing its appearances"
                )

        return issues

    async def _generate_theme_suggestions(
        self,
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile],
        drift_issues: List[str]
    ) -> List[str]:
        """Generate suggestions for deepening themes"""

        suggestions = []

        if not theme_profiles:
            suggestions.append("Consider developing clear themes to give your novel deeper meaning")
            return suggestions

        # Suggest deepening primary themes
        primary_themes = sorted(
            theme_profiles.items(),
            key=lambda x: x[1].occurrence_count,
            reverse=True
        )[:3]

        for theme, profile in primary_themes:
            if profile.development_quality < 60:
                suggestions.append(
                    f"Deepen '{theme.value}' theme by exploring different aspects and perspectives"
                )

        # Add drift issues as suggestions
        suggestions.extend(drift_issues)

        return list(set(suggestions))[:10]

    async def _generate_symbol_suggestions(
        self,
        symbols: List[Symbol],
        inconsistent_symbols: List[str]
    ) -> List[str]:
        """Generate suggestions for symbol development"""

        suggestions = []

        if not symbols:
            suggestions.append("Consider using symbolic elements to add depth to your narrative")
            return suggestions

        # Suggest developing symbols with multiple meanings
        for symbol in symbols:
            if len(symbol.possible_meanings) >= 2:
                suggestions.append(
                    f"Symbol '{symbol.name}' has rich potential - ensure it's used consistently"
                )

        # Add inconsistency issues
        suggestions.extend(inconsistent_symbols)

        return list(set(suggestions))[:8]

    async def _generate_summary(
        self,
        theme_profiles: Dict[ThemeType, ThemeDevelopmentProfile],
        symbols: List[Symbol],
        primary_themes: List[ThemeType],
        coherence: float
    ) -> str:
        """Generate report summary"""

        lines = [
            f"Theme Development Analysis Report",
            f"Themes identified: {len(theme_profiles)}",
            f"Primary themes: {', '.join(t.value for t in primary_themes)}",
            f"Symbols identified: {len(symbols)}",
            f"Thematic coherence: {coherence:.1f}/100",
            ""
        ]

        if theme_profiles:
            lines.append("Theme Development:")
            for theme, profile in sorted(theme_profiles.items(), key=lambda x: -x[1].occurrence_count)[:5]:
                lines.append(f"\n{theme.value}:")
                lines.append(f"  Occurrences: {profile.occurrence_count}")
                lines.append(f"  Chapters: {', '.join(map(str, profile.chapters_present))}")
                lines.append(f"  Development quality: {profile.development_quality:.1f}/100")

        if symbols:
            lines.append("\nSymbolic Elements:")
            for symbol in symbols[:5]:
                lines.append(f"\n{symbol.name}:")
                lines.append(f"  Type: {symbol.symbol_type.value}")
                lines.append(f"  Meanings: {', '.join(symbol.possible_meanings)}")

        return "\n".join(lines)
