"""Inspiration Capture and Creative Idea Management System"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from sqlalchemy.ext.asyncio import AsyncSession


class InspirationType(str, Enum):
    PLOT_IDEA = "plot_idea"  # 情节想法
    CHARACTER_CONCEPT = "character_concept"  # 角色概念
    DIALOGUE_SNIPPET = "dialogue_snippet"  # 对话片段
    SCENE_DESCRIPTION = "scene_description"  # 场景描述
    TWIST_IDEA = "twist_idea"  # 转折想法
    TITLE_IDEA = "title_idea"  # 标题想法
    THEME_CONCEPT = "theme_concept"  # 主题概念
    WORLD_BUILDING = "world_building"  # 世界观设定
    RANDOM_THOUGHT = "random_thought"  # 随想


class InspirationStatus(str, Enum):
    CAPTURED = "captured"  # 已捕获
    REVIEWED = "reviewed"  # 已回顾
    DEVELOPING = "developing"  # 开发中
    INTEGRATED = "integrated"  # 已整合
    DISCARDED = "discarded"  # 已放弃


@dataclass
class Inspiration:
    """A captured inspiration or idea"""
    inspiration_id: str
    user_id: str
    novel_id: str
    inspiration_type: InspirationType
    
    # Content
    title: str = ""
    content: str = ""
    notes: str = ""
    
    # Organization
    tags: List[str] = field(default_factory=list)
    category: str = ""
    
    # Linking
    related_chapters: List[int] = field(default_factory=list)
    related_characters: List[str] = field(default_factory=list)
    related_inspirations: List[str] = field(default_factory=list)
    
    # Status
    status: InspirationStatus = InspirationStatus.CAPTURED
    
    # Priority
    priority: str = "medium"  # "low", "medium", "high", "urgent"
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    captured_from: str = ""  # "app", "voice", "api", etc.
    location: str = ""  # GPS location or context
    
    # Development
    development_notes: List[str] = field(default_factory=list)
    integration_suggestions: List[str] = field(default_factory=list)


@dataclass
class InspirationCluster:
    """A cluster of related inspirations"""
    cluster_id: str
    novel_id: str
    name: str
    description: str = ""
    
    # Inspirations in this cluster
    inspirations: List[str] = field(default_factory=list)
    
    # Analysis
    common_themes: List[str] = field(default_factory=list)
    development_potential: float = 0.0
    
    # Integration
    suggested_chapter: int = 0
    integration_plan: str = ""
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class IdeaConnection:
    """Connection between two inspirations"""
    connection_id: str
    inspiration_1_id: str
    inspiration_2_id: str
    
    # Relationship
    relationship_type: str = ""  # "builds_on", "contradicts", "expands", "resolves"
    description: str = ""
    
    # Strength
    strength: float = 0.5  # 0-1, how strong is the connection
    
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CreativityPrompt:
    """Prompt to inspire new ideas"""
    prompt_id: str
    prompt_type: InspirationType
    question: str = ""
    context: str = ""
    
    # Examples
    example_answers: List[str] = field(default_factory=list)
    
    # Difficulty
    difficulty: str = "medium"  # "easy", "medium", "hard"
    
    created_at: datetime = field(default_factory=datetime.utcnow)


class InspirationSystem:
    """Inspiration capture and creative idea management system"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def capture_inspiration(
        self,
        user_id: str,
        novel_id: str,
        content: str,
        inspiration_type: InspirationType,
        title: str = ""
    ) -> Inspiration:
        """Quick capture an inspiration"""
        return Inspiration(
            inspiration_id=f"insp_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id,
            inspiration_type=inspiration_type,
            content=content,
            title=title
        )

    async def capture_voice_inspiration(
        self,
        user_id: str,
        novel_id: str,
        audio_data: str
    ) -> Tuple[Inspiration, str]:
        """Capture inspiration from voice input"""
        inspiration = Inspiration(
            inspiration_id=f"insp_{random.randint(1000, 9999)}",
            user_id=user_id,
            novel_id=novel_id,
            inspiration_type=InspirationType.RANDOM_THOUGHT,
            content=""
        )
        return inspiration, "Transcription result"

    async def organize_inspirations(
        self,
        novel_id: str
    ) -> List[InspirationCluster]:
        """Auto-organize inspirations into clusters"""
        return []

    async def find_connections(
        self,
        inspiration_id: str
    ) -> List[IdeaConnection]:
        """Find related inspirations"""
        return []

    async def suggest_integration(
        self,
        inspiration_id: str
    ) -> List[str]:
        """Suggest how to integrate this inspiration into the novel"""
        return []

    async def develop_inspiration(
        self,
        inspiration_id: str,
        development_notes: List[str]
    ) -> Inspiration:
        """Add development notes to an inspiration"""
        return Inspiration(
            inspiration_id=inspiration_id,
            user_id="",
            novel_id="",
            inspiration_type=InspirationType.PLOT_IDEA
        )

    async def mark_integrated(
        self,
        inspiration_id: str,
        chapter_number: int
    ) -> bool:
        """Mark inspiration as integrated into a chapter"""
        return True

    async def get_inspiration_by_tag(
        self,
        novel_id: str,
        tag: str
    ) -> List[Inspiration]:
        """Get all inspirations with a specific tag"""
        return []

    async def search_inspirations(
        self,
        novel_id: str,
        query: str
    ) -> List[Inspiration]:
        """Search inspirations by content"""
        return []

    async def generate_creativity_prompts(
        self,
        novel_id: str,
        inspiration_type: Optional[InspirationType] = None
    ) -> List[CreativityPrompt]:
        """Generate prompts to inspire new ideas"""
        return []

    async def combine_inspirations(
        self,
        inspiration_ids: List[str]
    ) -> Inspiration:
        """Combine multiple inspirations into a developed idea"""
        return Inspiration(
            inspiration_id=f"insp_{random.randint(1000, 9999)}",
            user_id="",
            novel_id="",
            inspiration_type=InspirationType.PLOT_IDEA
        )

    async def export_inspirations(
        self,
        novel_id: str,
        format: str = "markdown"
    ) -> str:
        """Export inspirations for review"""
        return ""

    async def get_abandoned_inspirations(
        self,
        novel_id: str,
        days_threshold: int = 30
    ) -> List[Inspiration]:
        """Get inspirations that haven't been reviewed recently"""
        return []

    async def prioritize_inspirations(
        self,
        novel_id: str
    ) -> List[Inspiration]:
        """Get inspirations ordered by priority and relevance"""
        return []

    async def create_mind_map(
        self,
        novel_id: str
    ) -> Dict:
        """Create a mind map of inspirations and connections"""
        return {
            "nodes": [],
            "edges": [],
            "clusters": []
        }

    async def track_inspiration_evolution(
        self,
        inspiration_id: str
    ) -> List[Dict]:
        """Track how an inspiration has evolved over time"""
        return []

    async def suggest_next_steps(
        self,
        inspiration_id: str
    ) -> List[str]:
        """Suggest next steps to develop this inspiration"""
        return []

    async def random_inspiration_prompt(
        self,
        novel_id: str
    ) -> CreativityPrompt:
        """Get a random creativity prompt"""
        return CreativityPrompt(
            prompt_id=f"prompt_{random.randint(1000, 9999)}",
            prompt_type=InspirationType.PLOT_IDEA,
            question="What if the protagonist's greatest strength becomes their weakness?"
        )
