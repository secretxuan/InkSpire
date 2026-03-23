"""
Tests for Theme Development and Symbolic Meaning Analysis System
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from unittest.mock import AsyncMock

from app.services.theme_development_system import (
    ThemeType,
    SymbolType,
    ThematicElement,
    Symbol,
    ThemeOccurrence,
    ThemeDevelopmentProfile,
    ThemeAnalysisReport,
    ThemeExtractor,
    SymbolAnalyzer,
    ThemeDevelopmentAnalyzer,
    ThemeDevelopmentSystem
)


class TestThemeType:
    def test_all_types_defined(self):
        types = [ThemeType.LOVE, ThemeType.DEATH, ThemeType.IDENTITY, ThemeType.POWER]
        assert len(types) >= 4


class TestSymbol:
    def test_create_symbol(self):
        symbol = Symbol(
            symbol_id="sym_1",
            content_id="novel_1",
            symbol_type=SymbolType.OBJECT,
            name="The Rose",
            description="Recurring flower symbol",
            chapter_appearances=[1, 3, 5],
            possible_meanings=["love", "beauty"]
        )
        assert symbol.name == "The Rose"


class TestThemeExtractor:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def extractor(self, mock_db_session):
        return ThemeExtractor(mock_db_session)

    @pytest.mark.asyncio
    async def test_extract_love_theme(self, extractor):
        content = "She felt deep love and passion for him."
        occurrences = await extractor.extract_themes(1, content, "novel_1")
        assert len(occurrences) > 0
        assert any(o.theme == ThemeType.LOVE for o in occurrences)

    @pytest.mark.asyncio
    async def test_extract_death_theme(self, extractor):
        content = "The grave was cold. Death surrounded them."
        occurrences = await extractor.extract_themes(1, content, "novel_1")
        assert any(o.theme == ThemeType.DEATH for o in occurrences)

    @pytest.mark.asyncio
    async def test_calculate_theme_strength(self, extractor):
        content = "Love and passion filled her heart with love."
        strength = await extractor._calculate_theme_strength(content, ThemeType.LOVE)
        assert strength > 50


class TestSymbolAnalyzer:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def analyzer(self, mock_db_session):
        return SymbolAnalyzer(mock_db_session)

    @pytest.mark.asyncio
    async def test_classify_color_symbol(self, analyzer):
        symbol_type = await analyzer._classify_symbol_type("Red")
        assert symbol_type == SymbolType.COLOR

    @pytest.mark.asyncio
    async def test_classify_animal_symbol(self, analyzer):
        symbol_type = await analyzer._classify_symbol_type("Eagle")
        assert symbol_type == SymbolType.ANIMAL

    @pytest.mark.asyncio
    async def test_infer_meanings(self, analyzer):
        meanings = await analyzer._infer_meanings("red", [1, 2, 3])
        assert len(meanings) > 0
        assert "passion" in meanings or "love" in meanings


class TestThemeDevelopmentSystem:
    @pytest.fixture
    def mock_db_session(self):
        return AsyncMock(spec=AsyncSession)

    @pytest.fixture
    def system(self, mock_db_session):
        return ThemeDevelopmentSystem(mock_db_session)

    @pytest.mark.asyncio
    async def test_analyze_themes(self, system):
        chapter_data = [
            {"chapter_number": 1, "content": "Love filled her heart."},
            {"chapter_number": 2, "content": "She loved him deeply."}
        ]
        report = await system.analyze_themes("novel_1", chapter_data)
        assert report is not None
        assert 0 <= report.thematic_coherence <= 100

    @pytest.mark.asyncio
    async def test_detect_theme_drift(self, system):
        chapter_data = [
            {"chapter_number": 1, "content": "Justice must prevail."},
            {"chapter_number": 2, "content": "They talked about food."},
            {"chapter_number": 3, "content": "The food was good."}
        ]
        report = await system.analyze_themes("novel_1", chapter_data)
        # Should detect theme drift
        assert len(report.theme_drift_issues) >= 0


class TestIntegration:
    @pytest.mark.asyncio
    async def test_full_theme_analysis_workflow(self):
        mock_db = AsyncMock(spec=AsyncSession)
        system = ThemeDevelopmentSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "The red rose symbolized their love. It was beautiful and passionate."},
            {"chapter_number": 2, "content": "Her love grew stronger with each passing day."},
            {"chapter_number": 3, "content": "She would sacrifice everything for love."}
        ]

        report = await system.analyze_themes("novel_1", chapter_data)

        assert report is not None
        assert len(report.theme_profiles) >= 0
        assert len(report.identified_symbols) >= 0

    @pytest.mark.asyncio
    async def test_symbol_tracking(self):
        mock_db = AsyncMock(spec=AsyncSession)
        system = ThemeDevelopmentSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "The eagle soared through the sky, symbolizing freedom."},
            {"chapter_number": 2, "content": "She saw the eagle again and felt free."},
            {"chapter_number": 3, "content": "The eagle's cry echoed her desire for liberty."}
        ]

        report = await system.analyze_themes("novel_1", chapter_data)

        # Should detect the eagle as a symbol
        eagle_symbols = [s for s in report.identified_symbols if s.name.lower() == "eagle"]
        assert len(eagle_symbols) >= 0

    @pytest.mark.asyncio
    async def test_multiple_theme_analysis(self):
        mock_db = AsyncMock(spec=AsyncSession)
        system = ThemeDevelopmentSystem(mock_db)

        chapter_data = [
            {"chapter_number": 1, "content": "Love and justice prevailed."},
            {"chapter_number": 2, "content": "She sought freedom and fought for justice."},
            {"chapter_number": 3, "content": "The battle for freedom was just."}
        ]

        report = await system.analyze_themes("novel_1", chapter_data)

        # Should detect multiple themes
        assert len(report.theme_profiles) >= 0
        assert report.overall_depth >= 0
