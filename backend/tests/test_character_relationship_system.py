"""Tests for Character Relationship System"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock
from app.services.character_relationship_system import (
    RelationshipType,
    RelationshipStatus,
    FamilyRelationType,
    Relationship,
    RelationshipGroup,
    RelationshipGraph,
    RelationshipConflict,
    RelationshipEvolution,
    CharacterRelationshipSystem
)


class TestRelationshipType:
    def test_all_types(self):
        assert RelationshipType.FAMILY == "family"
        assert RelationshipType.FRIEND == "friend"
        assert RelationshipType.ENEMY == "enemy"
        assert RelationshipType.RIVAL == "rival"
        assert RelationshipType.MENTOR == "mentor"
        assert RelationshipType.STUDENT == "student"
        assert RelationshipType.ROMANTIC == "romantic"
        assert RelationshipType.COLLEAGUE == "colleague"
        assert RelationshipType.ALLY == "ally"
        assert RelationshipType.NEUTRAL == "neutral"
        assert RelationshipType.UNKNOWN == "unknown"


class TestRelationshipStatus:
    def test_all_statuses(self):
        assert RelationshipStatus.STRONG == "strong"
        assert RelationshipStatus.MODERATE == "moderate"
        assert RelationshipStatus.WEAK == "weak"
        assert RelationshipStatus.DETERIORATING == "deteriorating"
        assert RelationshipStatus.IMPROVING == "improving"
        assert RelationshipStatus.COMPLEX == "complex"


class TestFamilyRelationType:
    def test_all_types(self):
        assert FamilyRelationType.PARENT == "parent"
        assert FamilyRelationType.CHILD == "child"
        assert FamilyRelationType.SIBLING == "sibling"
        assert FamilyRelationType.SPOUSE == "spouse"
        assert FamilyRelationType.GRANDPARENT == "grandparent"
        assert FamilyRelationType.GRANDCHILD == "grandchild"
        assert FamilyRelationType.AUNT_UNCLE == "aunt_uncle"
        assert FamilyRelationType.NEPHEW_NIECE == "nephew_niece"
        assert FamilyRelationType.COUSIN == "cousin"


class TestRelationship:
    def test_create_relationship(self):
        rel = Relationship(
            relationship_id="rel_1",
            novel_id="novel_1",
            character_1_id="char_1",
            character_2_id="char_2",
            relationship_type=RelationshipType.FRIEND
        )
        assert rel.novel_id == "novel_1"
        assert rel.relationship_type == RelationshipType.FRIEND


class TestRelationshipGroup:
    def test_create_group(self):
        group = RelationshipGroup(
            group_id="group_1",
            novel_id="novel_1",
            name="The Fellowship"
        )
        assert group.name == "The Fellowship"


class TestRelationshipGraph:
    def test_create_graph(self):
        graph = RelationshipGraph(
            graph_id="graph_1",
            novel_id="novel_1"
        )
        assert graph.novel_id == "novel_1"


class TestRelationshipConflict:
    def test_create_conflict(self):
        conflict = RelationshipConflict(
            conflict_id="conflict_1",
            novel_id="novel_1",
            conflict_type="romantic_triangle"
        )
        assert conflict.conflict_type == "romantic_triangle"


class TestRelationshipEvolution:
    def test_create_evolution(self):
        evolution = RelationshipEvolution(
            evolution_id="evol_1",
            relationship_id="rel_1",
            chapter=10,
            event_description="First meeting"
        )
        assert evolution.chapter == 10


# Async tests

@pytest.mark.asyncio
async def test_create_relationship():
    system = CharacterRelationshipSystem(AsyncMock())
    rel = await system.create_relationship(
        "novel_1",
        "char_1",
        "char_2",
        RelationshipType.MENTOR,
        "Teacher-student bond"
    )
    assert rel.relationship_type == RelationshipType.MENTOR


@pytest.mark.asyncio
async def test_update_relationship():
    system = CharacterRelationshipSystem(AsyncMock())
    rel = await system.update_relationship("rel_1", {"status": RelationshipStatus.STRONG})
    assert rel.relationship_id == "rel_1"


@pytest.mark.asyncio
async def test_delete_relationship():
    system = CharacterRelationshipSystem(AsyncMock())
    result = await system.delete_relationship("rel_1")
    assert result is True


@pytest.mark.asyncio
async def test_get_relationships_for_character():
    system = CharacterRelationshipSystem(AsyncMock())
    rels = await system.get_relationships_for_character("char_1")
    assert isinstance(rels, list)


@pytest.mark.asyncio
async def test_get_relationship_between():
    system = CharacterRelationshipSystem(AsyncMock())
    rel = await system.get_relationship_between("char_1", "char_2")
    assert rel is None or isinstance(rel, Relationship)


@pytest.mark.asyncio
async def test_build_relationship_graph():
    system = CharacterRelationshipSystem(AsyncMock())
    graph = await system.build_relationship_graph("novel_1")
    assert graph.novel_id == "novel_1"


@pytest.mark.asyncio
async def test_visualize_graph():
    system = CharacterRelationshipSystem(AsyncMock())
    viz = await system.visualize_graph("novel_1", "circular")
    assert isinstance(viz, dict)


@pytest.mark.asyncio
async def test_analyze_network():
    system = CharacterRelationshipSystem(AsyncMock())
    analysis = await system.analyze_network("novel_1")
    assert isinstance(analysis, dict)


@pytest.mark.asyncio
async def test_detect_relationship_conflicts():
    system = CharacterRelationshipSystem(AsyncMock())
    conflicts = await system.detect_relationship_conflicts("novel_1")
    assert isinstance(conflicts, list)


@pytest.mark.asyncio
async def test_suggest_relationship_developments():
    system = CharacterRelationshipSystem(AsyncMock())
    suggestions = await system.suggest_relationship_developments("rel_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_check_consistency():
    system = CharacterRelationshipSystem(AsyncMock())
    issues = await system.check_consistency("novel_1")
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_find_unconnected_characters():
    system = CharacterRelationshipSystem(AsyncMock())
    chars = await system.find_unconnected_characters("novel_1")
    assert isinstance(chars, list)


@pytest.mark.asyncio
async def test_create_family_tree():
    system = CharacterRelationshipSystem(AsyncMock())
    tree = await system.create_family_tree("char_1")
    assert isinstance(tree, dict)


@pytest.mark.asyncio
async def test_trace_relationship_evolution():
    system = CharacterRelationshipSystem(AsyncMock())
    evolutions = await system.trace_relationship_evolution("rel_1")
    assert isinstance(evolutions, list)


@pytest.mark.asyncio
async def test_add_relationship_event():
    system = CharacterRelationshipSystem(AsyncMock())
    evolution = await system.add_relationship_event(
        "rel_1",
        15,
        "Betrayal",
        RelationshipStatus.DETERIORATING
    )
    assert evolution.chapter == 15


@pytest.mark.asyncio
async def test_get_character_groups():
    system = CharacterRelationshipSystem(AsyncMock())
    groups = await system.get_character_groups("novel_1")
    assert isinstance(groups, list)


@pytest.mark.asyncio
async def test_create_group():
    system = CharacterRelationshipSystem(AsyncMock())
    group = await system.create_group(
        "novel_1",
        "Hero's Party",
        "friend_group",
        ["char_1", "char_2", "char_3"]
    )
    assert group.name == "Hero's Party"


@pytest.mark.asyncio
async def test_analyze_group_dynamics():
    system = CharacterRelationshipSystem(AsyncMock())
    dynamics = await system.analyze_group_dynamics("group_1")
    assert isinstance(dynamics, dict)


@pytest.mark.asyncio
async def test_suggest_new_relationships():
    system = CharacterRelationshipSystem(AsyncMock())
    suggestions = await system.suggest_new_relationships("novel_1", "char_1")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_calculate_emotional_distance():
    system = CharacterRelationshipSystem(AsyncMock())
    distance = await system.calculate_emotional_distance("char_1", "char_2")
    assert distance == 0.5


@pytest.mark.asyncio
async def test_find_triadic_relationships():
    system = CharacterRelationshipSystem(AsyncMock())
    triads = await system.find_triadic_relationships("novel_1")
    assert isinstance(triads, list)


@pytest.mark.asyncio
async def test_get_relationship_strength_trend():
    system = CharacterRelationshipSystem(AsyncMock())
    trend = await system.get_relationship_strength_trend("rel_1")
    assert isinstance(trend, list)


@pytest.mark.asyncio
async def test_identify_key_relationship_moments():
    system = CharacterRelationshipSystem(AsyncMock())
    moments = await system.identify_key_relationship_moments("rel_1")
    assert isinstance(moments, list)


@pytest.mark.asyncio
async def test_generate_relationship_report():
    system = CharacterRelationshipSystem(AsyncMock())
    report = await system.generate_relationship_report("novel_1")
    assert isinstance(report, dict)


@pytest.mark.asyncio
async def test_suggest_reconciliation():
    system = CharacterRelationshipSystem(AsyncMock())
    suggestions = await system.suggest_reconciliation("char_1", "char_2")
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_find_mentorship_pairs():
    system = CharacterRelationshipSystem(AsyncMock())
    pairs = await system.find_mentorship_pairs("novel_1")
    assert isinstance(pairs, list)


@pytest.mark.asyncio
async def test_analyze_romantic_subplots():
    system = CharacterRelationshipSystem(AsyncMock())
    subplots = await system.analyze_romantic_subplots("novel_1")
    assert isinstance(subplots, list)


@pytest.mark.asyncio
async def test_check_family_tree_consistency():
    system = CharacterRelationshipSystem(AsyncMock())
    issues = await system.check_family_tree_consistency("novel_1")
    assert isinstance(issues, list)


@pytest.mark.asyncio
async def test_suggest_character_introductions():
    system = CharacterRelationshipSystem(AsyncMock())
    suggestions = await system.suggest_character_introductions("novel_1", "char_1", 5)
    assert isinstance(suggestions, list)


@pytest.mark.asyncio
async def test_find_missing_connections():
    system = CharacterRelationshipSystem(AsyncMock())
    chars = await system.find_missing_connections("novel_1", "char_1")
    assert isinstance(chars, list)
