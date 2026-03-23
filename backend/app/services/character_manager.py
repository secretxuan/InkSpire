"""
Character Manager Service

This module provides services for managing characters and their relationships
in novels, ensuring consistency and providing useful queries.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
import logging

from app.models.character import Character, CharacterRelationship, CharacterRole
from app.models.novel import Novel

logger = logging.getLogger(__name__)


class CharacterManager:
    """
    Service for managing characters and relationships

    Provides functionality for:
    - Creating and updating character cards
    - Managing character relationships
    - Validating character consistency
    - Exporting character data
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize CharacterManager

        Args:
            db: Database session
        """
        self.db = db

    async def create_character(
        self,
        novel_id: int,
        name: str,
        age: Optional[int] = None,
        gender: Optional[str] = None,
        appearance: Optional[str] = None,
        personality: Optional[List[str]] = None,
        background: Optional[str] = None,
        motivation: Optional[str] = None,
        role: CharacterRole = CharacterRole.SUPPORTING,
        **kwargs
    ) -> Character:
        """
        Create a new character

        Args:
            novel_id: The novel ID
            name: Character name
            age: Character age
            gender: Character gender
            appearance: Physical appearance description
            personality: List of personality traits
            background: Character backstory
            motivation: Character motivation/goal
            role: Character role in story
            **kwargs: Additional character attributes

        Returns:
            Created Character object

        Raises:
            ValueError: If character with same name exists
        """
        # Check if character already exists
        existing = await self.db.execute(
            select(Character).where(
                and_(
                    Character.novel_id == novel_id,
                    Character.name == name
                )
            )
        )
        if existing.scalar_one_or_none():
            raise ValueError(f"Character '{name}' already exists in novel {novel_id}")

        # Create character
        character = Character(
            novel_id=novel_id,
            name=name,
            age=age,
            gender=gender,
            appearance=appearance,
            personality=personality or [],
            background=background,
            motivation=motivation,
            role=role,
            **kwargs
        )

        self.db.add(character)
        await self.db.commit()
        await self.db.refresh(character)

        logger.info(f"Created character: {name} in novel {novel_id}")
        return character

    async def get_character_by_name(
        self,
        novel_id: int,
        name: str
    ) -> Optional[Character]:
        """
        Get character by name

        Args:
            novel_id: The novel ID
            name: Character name

        Returns:
            Character object or None
        """
        result = await self.db.execute(
            select(Character)
            .options(selectinload(Character.relationships_as_source))
            .options(selectinload(Character.relationships_as_target))
            .where(
                and_(
                    Character.novel_id == novel_id,
                    Character.name == name
                )
            )
        )
        return result.scalar_one_or_none()

    async def update_relationships(
        self,
        character_id: int,
        novel_id: int,
        relationships: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Update character relationships

        Args:
            character_id: The character ID
            novel_id: The novel ID
            relationships: List of relationship data

        Returns:
            List of created/updated relationships
        """
        result_relationships = []

        for rel_data in relationships:
            related_name = rel_data.get("related_character_name")
            if not related_name:
                continue

            # Get or create related character
            related_char = await self.get_character_by_name(novel_id, related_name)
            if not related_char:
                related_char = await self.create_character(
                    novel_id=novel_id,
                    name=related_name,
                    role=CharacterRole.MINOR
                )

            # Create or update relationship
            relationship = CharacterRelationship(
                novel_id=novel_id,
                character_id=character_id,
                related_character_id=related_char.id,
                relationship_type=rel_data.get("relationship_type", "unknown"),
                description=rel_data.get("description"),
                intensity=rel_data.get("intensity", 5),
                status=rel_data.get("status", "active")
            )

            self.db.add(relationship)
            result_relationships.append({
                "related_character": related_name,
                "relationship_type": relationship.relationship_type,
                "intensity": relationship.intensity
            })

        await self.db.commit()
        return result_relationships

    async def get_character_network(
        self,
        novel_id: int,
        character_name: str
    ) -> Dict[str, Any]:
        """
        Get character relationship network

        Args:
            novel_id: The novel ID
            character_name: Character name

        Returns:
            Dictionary with character info and relationships
        """
        character = await self.get_character_by_name(novel_id, character_name)
        if not character:
            return {
                "character_name": character_name,
                "error": "Character not found",
                "relationships": []
            }

        # Get relationships where character is source
        result = await self.db.execute(
            select(CharacterRelationship)
            .where(
                and_(
                    CharacterRelationship.novel_id == novel_id,
                    CharacterRelationship.character_id == character.id
                )
            )
        )
        relationships = result.scalars().all()

        # Build network data
        network = {
            "character_name": character.name,
            "character_id": character.id,
            "role": character.role.value,
            "relationships": []
        }

        for rel in relationships:
            # Get related character name
            related_result = await self.db.execute(
                select(Character).where(Character.id == rel.related_character_id)
            )
            related_char = related_result.scalar_one_or_none()

            network["relationships"].append({
                "related_character": related_char.name if related_char else "Unknown",
                "relationship_type": rel.relationship_type,
                "intensity": rel.intensity,
                "status": rel.status,
                "description": rel.description
            })

        return network

    async def validate_consistency(
        self,
        novel_id: int,
        character_data: Dict[str, Any]
    ) -> List[str]:
        """
        Validate character consistency

        Checks for:
        - Age vs cultivation level consistency
        - Power level progression
        - Timeline consistency

        Args:
            novel_id: The novel ID
            character_data: Character data to validate

        Returns:
            List of consistency issues (empty if valid)
        """
        issues = []

        # Check age vs cultivation level
        age = character_data.get("age")
        cultivation = character_data.get("cultivation_level")
        timeline = character_data.get("timeline", {})

        if age and cultivation:
            # Define reasonable age-cultivation mappings
            cultivation_min_ages = {
                "炼气一层": 10,
                "筑基期": 30,
                "金丹期": 50,
                "元婴期": 100,
                "化神期": 200
            }

            min_age = cultivation_min_ages.get(cultivation)
            if min_age and age < min_age:
                issues.append(
                    f"年龄不符：{cultivation}通常需要至少{min_age}岁，当前角色{age}岁"
                )

        # Check timeline consistency
        if timeline:
            for chapter, level in timeline.items():
                if chapter == "chapter_1" and level in ["金丹期", "元婴期", "化神期"]:
                    issues.append(
                        f"突破过快：第1章就是{level}，可能缺乏成长空间"
                    )

        return issues

    async def export_character_cards(
        self,
        novel_id: int
    ) -> List[Dict[str, Any]]:
        """
        Export all character cards as structured data

        Args:
            novel_id: The novel ID

        Returns:
            List of character card dictionaries
        """
        result = await self.db.execute(
            select(Character)
            .where(Character.novel_id == novel_id)
            .order_by(Character.first_appearance_chapter)
        )
        characters = result.scalars().all()

        cards = []
        for char in characters:
            cards.append({
                "id": char.id,
                "name": char.name,
                "age": char.age,
                "gender": char.gender,
                "appearance": char.appearance,
                "personality": char.personality,
                "background": char.background,
                "motivation": char.motivation,
                "role": char.role.value,
                "cultivation_level": char.cultivation_level,
                "first_appearance": char.first_appearance_chapter
            })

        return cards

    async def get_characters_by_role(
        self,
        novel_id: int,
        role: CharacterRole
    ) -> List[Character]:
        """
        Get characters by role

        Args:
            novel_id: The novel ID
            role: Character role filter

        Returns:
            List of characters with specified role
        """
        result = await self.db.execute(
            select(Character)
            .where(
                and_(
                    Character.novel_id == novel_id,
                    Character.role == role
                )
            )
            .order_by(Character.first_appearance_chapter)
        )
        return result.scalars().all()

    async def update_character_arc_status(
        self,
        character_id: int,
        arc_status: str
    ) -> Character:
        """
        Update character arc status

        Args:
            character_id: The character ID
            arc_status: New arc status

        Returns:
            Updated character
        """
        result = await self.db.execute(
            select(Character).where(Character.id == character_id)
        )
        character = result.scalar_one_or_none()

        if character:
            character.character_arc_status = arc_status
            await self.db.commit()
            await self.db.refresh(character)

        return character
