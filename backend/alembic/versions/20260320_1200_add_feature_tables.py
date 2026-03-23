"""add feature tables for character world dependency and preferences

Revision ID: 20260320_1200
Revises: 20260319_1800_add_language_to_novels
Create Date: 2026-03-20 12:00:00.000000
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20260320_1200"
down_revision = "add_language_novels"
branch_labels = None
depends_on = None


character_role_enum = sa.Enum(
    "PROTAGONIST",
    "ANTAGONIST",
    "SUPPORTING",
    "MINOR",
    "CAMEO",
    name="characterrole",
)
setting_type_enum = sa.Enum(
    "CULTIVATION",
    "ORGANIZATION",
    "GEOGRAPHY",
    "MAGIC_SYSTEM",
    "TECHNOLOGY",
    "CULTURE",
    "HISTORY",
    "ECONOMY",
    "RELIGION",
    "POLITICS",
    "OTHER",
    name="settingtype",
)
dependency_type_enum = sa.Enum(
    "FORESHADOW",
    "CHARACTER_ARC",
    "PLOT_CONTINUITY",
    "SETTING_REFERENCE",
    "CALLBACK",
    "CONTINUATION",
    name="dependencytype",
)
foreshadow_status_enum = sa.Enum(
    "UNPAID",
    "PARTIALLY_PAID",
    "PAID",
    "ABANDONED",
    name="foreshadowingstatus",
)
edit_type_enum = sa.Enum(
    "WORDING",
    "DESCRIPTION",
    "STRUCTURE",
    "DIALOGUE",
    "PACING",
    "LOGIC",
    "CONTENT",
    "OTHER",
    name="edittype",
)
change_type_enum = sa.Enum(
    "WORDING",
    "INSERTION",
    "DELETION",
    "RESTRUCTURING",
    "GRAMMAR",
    "STYLE",
    "CONTENT",
    "MERGE",
    name="changetype",
)
change_significance_enum = sa.Enum(
    "TRIVIAL",
    "MINOR",
    "MODERATE",
    "MAJOR",
    "SIGNIFICANT",
    name="changesignificance",
)


def upgrade() -> None:
    op.create_table(
        "characters",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("age", sa.Integer(), nullable=True),
        sa.Column("gender", sa.String(length=50), nullable=True),
        sa.Column("appearance", sa.Text(), nullable=True),
        sa.Column("personality", sa.JSON(), nullable=True),
        sa.Column("temperament", sa.String(length=200), nullable=True),
        sa.Column("background", sa.Text(), nullable=True),
        sa.Column("birthplace", sa.String(length=200), nullable=True),
        sa.Column("occupation", sa.String(length=200), nullable=True),
        sa.Column("motivation", sa.Text(), nullable=True),
        sa.Column("goal", sa.Text(), nullable=True),
        sa.Column("fear", sa.Text(), nullable=True),
        sa.Column("role", character_role_enum, nullable=False),
        sa.Column("cultivation_level", sa.String(length=100), nullable=True),
        sa.Column("martial_arts", sa.JSON(), nullable=True),
        sa.Column("special_abilities", sa.JSON(), nullable=True),
        sa.Column("romantic_interests", sa.JSON(), nullable=True),
        sa.Column("first_appearance_chapter", sa.Integer(), nullable=True),
        sa.Column("character_arc_status", sa.String(length=100), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("character_metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_characters_id", "characters", ["id"], unique=False)
    op.create_index("ix_characters_name", "characters", ["name"], unique=False)
    op.create_index("ix_characters_novel_id", "characters", ["novel_id"], unique=False)
    op.create_index("ix_character_novel_name", "characters", ["novel_id", "name"], unique=False)
    op.create_index("ix_character_role", "characters", ["novel_id", "role"], unique=False)

    op.create_table(
        "character_relationships",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("character_id", sa.Integer(), nullable=False),
        sa.Column("related_character_id", sa.Integer(), nullable=False),
        sa.Column("relationship_type", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("intensity", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("relationship_start_chapter", sa.Integer(), nullable=True),
        sa.Column("relationship_end_chapter", sa.Integer(), nullable=True),
        sa.Column("key_moments", sa.JSON(), nullable=True),
        sa.Column("current_state", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["related_character_id"], ["characters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_character_relationships_id", "character_relationships", ["id"], unique=False)
    op.create_index("ix_character_relationships_novel_id", "character_relationships", ["novel_id"], unique=False)
    op.create_index("ix_character_relationships_character_id", "character_relationships", ["character_id"], unique=False)
    op.create_index("ix_character_relationships_related_character_id", "character_relationships", ["related_character_id"], unique=False)
    op.create_index("ix_relationship_chars", "character_relationships", ["character_id", "related_character_id"], unique=False)
    op.create_index("ix_relationship_type", "character_relationships", ["novel_id", "relationship_type"], unique=False)

    op.create_table(
        "world_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("type", setting_type_enum, nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("parent_setting_id", sa.Integer(), nullable=True),
        sa.Column("level", sa.Integer(), nullable=True),
        sa.Column("first_mentioned_chapter", sa.Integer(), nullable=True),
        sa.Column("related_chapters", sa.JSON(), nullable=True),
        sa.Column("consistency_rules", sa.JSON(), nullable=True),
        sa.Column("conflicts", sa.JSON(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("setting_metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["parent_setting_id"], ["world_settings.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_world_settings_id", "world_settings", ["id"], unique=False)
    op.create_index("ix_world_settings_name", "world_settings", ["name"], unique=False)
    op.create_index("ix_world_settings_novel_id", "world_settings", ["novel_id"], unique=False)
    op.create_index("ix_world_settings_type", "world_settings", ["type"], unique=False)
    op.create_index("ix_setting_novel_type", "world_settings", ["novel_id", "type"], unique=False)
    op.create_index("ix_setting_parent", "world_settings", ["parent_setting_id"], unique=False)

    op.create_table(
        "timelines",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("event_name", sa.String(length=300), nullable=False),
        sa.Column("event_type", sa.String(length=100), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("story_time", sa.String(length=200), nullable=True),
        sa.Column("chronological_order", sa.Integer(), nullable=True),
        sa.Column("location", sa.String(length=300), nullable=True),
        sa.Column("involved_characters", sa.JSON(), nullable=True),
        sa.Column("chapter_id", sa.Integer(), nullable=True),
        sa.Column("chapter_number", sa.Integer(), nullable=True),
        sa.Column("impact_level", sa.Integer(), nullable=True),
        sa.Column("consequences", sa.JSON(), nullable=True),
        sa.Column("foreshadowing", sa.JSON(), nullable=True),
        sa.Column("event_metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["chapter_id"], ["chapters.id"]),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_timelines_id", "timelines", ["id"], unique=False)
    op.create_index("ix_timelines_novel_id", "timelines", ["novel_id"], unique=False)
    op.create_index("ix_timeline_novel_chrono", "timelines", ["novel_id", "chronological_order"], unique=False)
    op.create_index("ix_timeline_chapter", "timelines", ["chapter_id"], unique=False)

    op.create_table(
        "lore_entries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(length=100), nullable=False),
        sa.Column("fact", sa.String(length=500), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("source_chapter", sa.Integer(), nullable=True),
        sa.Column("is_confirmed", sa.Boolean(), nullable=True),
        sa.Column("confidence_level", sa.Integer(), nullable=True),
        sa.Column("related_facts", sa.JSON(), nullable=True),
        sa.Column("tags", sa.JSON(), nullable=True),
        sa.Column("contradictions", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_lore_entries_id", "lore_entries", ["id"], unique=False)
    op.create_index("ix_lore_entries_novel_id", "lore_entries", ["novel_id"], unique=False)
    op.create_index("ix_lore_entries_category", "lore_entries", ["category"], unique=False)
    op.create_index("ix_lore_novel_category", "lore_entries", ["novel_id", "category"], unique=False)
    op.create_index("ix_lore_fact", "lore_entries", ["fact"], unique=False)

    op.create_table(
        "chapter_dependencies",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("from_chapter", sa.Integer(), nullable=False),
        sa.Column("to_chapter", sa.Integer(), nullable=False),
        sa.Column("dependency_type", dependency_type_enum, nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("strength", sa.Integer(), nullable=True),
        sa.Column("related_characters", sa.JSON(), nullable=True),
        sa.Column("related_settings", sa.JSON(), nullable=True),
        sa.Column("keywords", sa.JSON(), nullable=True),
        sa.Column("is_resolved", sa.Boolean(), nullable=True),
        sa.Column("resolved_at_chapter", sa.Integer(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("dependency_metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_chapter_dependencies_id", "chapter_dependencies", ["id"], unique=False)
    op.create_index("ix_chapter_dependencies_novel_id", "chapter_dependencies", ["novel_id"], unique=False)
    op.create_index("ix_chapter_dependencies_from_chapter", "chapter_dependencies", ["from_chapter"], unique=False)
    op.create_index("ix_chapter_dependencies_to_chapter", "chapter_dependencies", ["to_chapter"], unique=False)
    op.create_index("ix_dependency_from_to", "chapter_dependencies", ["from_chapter", "to_chapter"], unique=False)
    op.create_index("ix_dependency_novel_type", "chapter_dependencies", ["novel_id", "dependency_type"], unique=False)

    op.create_table(
        "foreshadowings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("planted_chapter", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("hint_type", sa.String(length=100), nullable=True),
        sa.Column("importance", sa.Integer(), nullable=True),
        sa.Column("expected_payoff_chapter", sa.Integer(), nullable=True),
        sa.Column("payoff_hint", sa.Text(), nullable=True),
        sa.Column("status", foreshadow_status_enum, nullable=False),
        sa.Column("payoff_chapter", sa.Integer(), nullable=True),
        sa.Column("payoff_description", sa.Text(), nullable=True),
        sa.Column("related_characters", sa.JSON(), nullable=True),
        sa.Column("related_objects", sa.JSON(), nullable=True),
        sa.Column("is_critical", sa.Boolean(), nullable=True),
        sa.Column("alert_sent", sa.Boolean(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("foreshadowing_metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_foreshadowings_id", "foreshadowings", ["id"], unique=False)
    op.create_index("ix_foreshadowings_novel_id", "foreshadowings", ["novel_id"], unique=False)
    op.create_index("ix_foreshadowings_planted_chapter", "foreshadowings", ["planted_chapter"], unique=False)
    op.create_index("ix_foreshadowings_payoff_chapter", "foreshadowings", ["payoff_chapter"], unique=False)
    op.create_index("ix_foreshadowing_planted", "foreshadowings", ["planted_chapter"], unique=False)
    op.create_index("ix_foreshadowing_status", "foreshadowings", ["status"], unique=False)
    op.create_index("ix_foreshadowing_expected", "foreshadowings", ["expected_payoff_chapter"], unique=False)

    op.create_table(
        "plot_holes",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("hole_type", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.Integer(), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("detected_in_chapter", sa.Integer(), nullable=True),
        sa.Column("related_chapters", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=True),
        sa.Column("fix_suggestion", sa.Text(), nullable=True),
        sa.Column("is_auto_detected", sa.Boolean(), nullable=True),
        sa.Column("confidence_score", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_plot_holes_id", "plot_holes", ["id"], unique=False)
    op.create_index("ix_plot_holes_novel_id", "plot_holes", ["novel_id"], unique=False)

    op.create_table(
        "user_edits",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("chapter_id", sa.Integer(), nullable=False),
        sa.Column("original_text", sa.Text(), nullable=False),
        sa.Column("edited_text", sa.Text(), nullable=False),
        sa.Column("edit_type", edit_type_enum, nullable=False),
        sa.Column("position_in_chapter", sa.Integer(), nullable=True),
        sa.Column("text_length_original", sa.Integer(), nullable=True),
        sa.Column("text_length_edited", sa.Integer(), nullable=True),
        sa.Column("change_magnitude", sa.Float(), nullable=True),
        sa.Column("quality_improvement", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["chapter_id"], ["chapters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_user_edits_id", "user_edits", ["id"], unique=False)
    op.create_index("ix_user_edits_user_id", "user_edits", ["user_id"], unique=False)
    op.create_index("ix_user_edits_novel_id", "user_edits", ["novel_id"], unique=False)
    op.create_index("ix_user_edits_chapter_id", "user_edits", ["chapter_id"], unique=False)
    op.create_index("ix_user_edit_user_novel", "user_edits", ["user_id", "novel_id"], unique=False)
    op.create_index("ix_user_edit_chapter", "user_edits", ["chapter_id"], unique=False)

    op.create_table(
        "writing_styles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("style_name", sa.String(length=100), nullable=True),
        sa.Column("characteristics", sa.JSON(), nullable=True),
        sa.Column("sample_size", sa.Integer(), nullable=True),
        sa.Column("confidence_score", sa.Float(), nullable=True),
        sa.Column("last_updated", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("avg_sentence_length", sa.Float(), nullable=True),
        sa.Column("description_density", sa.Float(), nullable=True),
        sa.Column("dialogue_ratio", sa.Float(), nullable=True),
        sa.Column("vocabulary_richness", sa.Float(), nullable=True),
        sa.Column("genre_styles", sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_writing_styles_id", "writing_styles", ["id"], unique=False)
    op.create_index("ix_writing_styles_user_id", "writing_styles", ["user_id"], unique=True)

    op.create_table(
        "user_preferences",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("preferred_description_level", sa.String(length=50), nullable=True),
        sa.Column("preferred_pacing", sa.String(length=50), nullable=True),
        sa.Column("preferred_dialogue_style", sa.String(length=50), nullable=True),
        sa.Column("min_quality_score", sa.Float(), nullable=True),
        sa.Column("max_ai_content_ratio", sa.Float(), nullable=True),
        sa.Column("enable_style_learning", sa.Boolean(), nullable=True),
        sa.Column("learning_rate", sa.Float(), nullable=True),
        sa.Column("satisfaction_rating", sa.Integer(), nullable=True),
        sa.Column("last_feedback", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_user_preferences_id", "user_preferences", ["id"], unique=False)
    op.create_index("ix_user_preferences_user_id", "user_preferences", ["user_id"], unique=True)

    op.create_table(
        "edit_patterns",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("pattern_type", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("frequency", sa.Integer(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("consistency", sa.Float(), nullable=True),
        sa.Column("examples", sa.JSON(), nullable=True),
        sa.Column("suggestion", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_edit_patterns_id", "edit_patterns", ["id"], unique=False)
    op.create_index("ix_edit_patterns_user_id", "edit_patterns", ["user_id"], unique=False)
    op.create_index("ix_edit_patterns_pattern_type", "edit_patterns", ["pattern_type"], unique=False)

    op.create_table(
        "generation_quality",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("novel_id", sa.Integer(), nullable=False),
        sa.Column("chapter_id", sa.Integer(), nullable=False),
        sa.Column("ai_content_ratio", sa.Float(), nullable=True),
        sa.Column("edit_count", sa.Integer(), nullable=True),
        sa.Column("edit_intensity", sa.Float(), nullable=True),
        sa.Column("user_rating", sa.Integer(), nullable=True),
        sa.Column("accepted", sa.Boolean(), nullable=True),
        sa.Column("grammar_score", sa.Float(), nullable=True),
        sa.Column("coherence_score", sa.Float(), nullable=True),
        sa.Column("creativity_score", sa.Float(), nullable=True),
        sa.Column("overall_score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["chapter_id"], ["chapters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["novel_id"], ["novels.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_generation_quality_id", "generation_quality", ["id"], unique=False)
    op.create_index("ix_generation_quality_user_id", "generation_quality", ["user_id"], unique=False)
    op.create_index("ix_generation_quality_novel_id", "generation_quality", ["novel_id"], unique=False)
    op.create_index("ix_generation_quality_chapter_id", "generation_quality", ["chapter_id"], unique=False)

    op.create_table(
        "writing_examples",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("genre", sa.String(length=50), nullable=False),
        sa.Column("scene_type", sa.String(length=50), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("techniques", sa.JSON(), nullable=True),
        sa.Column("quality_score", sa.Float(), nullable=True),
        sa.Column("source_novel_id", sa.Integer(), nullable=True),
        sa.Column("source_chapter", sa.Integer(), nullable=True),
        sa.Column("tags", sa.JSON(), nullable=True),
        sa.Column("usage_count", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["source_novel_id"], ["novels.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_writing_examples_id", "writing_examples", ["id"], unique=False)
    op.create_index("ix_writing_examples_genre", "writing_examples", ["genre"], unique=False)
    op.create_index("ix_writing_examples_scene_type", "writing_examples", ["scene_type"], unique=False)
    op.create_index("ix_writing_examples_quality_score", "writing_examples", ["quality_score"], unique=False)

    op.create_table(
        "chapter_versions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("chapter_id", sa.Integer(), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=True),
        sa.Column("edit_summary", sa.Text(), nullable=True),
        sa.Column("parent_version_id", sa.Integer(), nullable=True),
        sa.Column("branch_name", sa.String(length=100), nullable=False),
        sa.Column("change_type", change_type_enum, nullable=False),
        sa.Column("significance", change_significance_enum, nullable=False),
        sa.Column("word_count", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["chapter_id"], ["chapters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["parent_version_id"], ["chapter_versions.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_chapter_versions_id", "chapter_versions", ["id"], unique=False)
    op.create_index("ix_chapter_versions_chapter_id", "chapter_versions", ["chapter_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_chapter_versions_chapter_id", table_name="chapter_versions")
    op.drop_index("ix_chapter_versions_id", table_name="chapter_versions")
    op.drop_table("chapter_versions")

    op.drop_index("ix_writing_examples_quality_score", table_name="writing_examples")
    op.drop_index("ix_writing_examples_scene_type", table_name="writing_examples")
    op.drop_index("ix_writing_examples_genre", table_name="writing_examples")
    op.drop_index("ix_writing_examples_id", table_name="writing_examples")
    op.drop_table("writing_examples")

    op.drop_index("ix_generation_quality_chapter_id", table_name="generation_quality")
    op.drop_index("ix_generation_quality_novel_id", table_name="generation_quality")
    op.drop_index("ix_generation_quality_user_id", table_name="generation_quality")
    op.drop_index("ix_generation_quality_id", table_name="generation_quality")
    op.drop_table("generation_quality")

    op.drop_index("ix_edit_patterns_pattern_type", table_name="edit_patterns")
    op.drop_index("ix_edit_patterns_user_id", table_name="edit_patterns")
    op.drop_index("ix_edit_patterns_id", table_name="edit_patterns")
    op.drop_table("edit_patterns")

    op.drop_index("ix_user_preferences_user_id", table_name="user_preferences")
    op.drop_index("ix_user_preferences_id", table_name="user_preferences")
    op.drop_table("user_preferences")

    op.drop_index("ix_writing_styles_user_id", table_name="writing_styles")
    op.drop_index("ix_writing_styles_id", table_name="writing_styles")
    op.drop_table("writing_styles")

    op.drop_index("ix_user_edit_chapter", table_name="user_edits")
    op.drop_index("ix_user_edit_user_novel", table_name="user_edits")
    op.drop_index("ix_user_edits_chapter_id", table_name="user_edits")
    op.drop_index("ix_user_edits_novel_id", table_name="user_edits")
    op.drop_index("ix_user_edits_user_id", table_name="user_edits")
    op.drop_index("ix_user_edits_id", table_name="user_edits")
    op.drop_table("user_edits")

    op.drop_index("ix_plot_holes_novel_id", table_name="plot_holes")
    op.drop_index("ix_plot_holes_id", table_name="plot_holes")
    op.drop_table("plot_holes")

    op.drop_index("ix_foreshadowing_expected", table_name="foreshadowings")
    op.drop_index("ix_foreshadowing_status", table_name="foreshadowings")
    op.drop_index("ix_foreshadowing_planted", table_name="foreshadowings")
    op.drop_index("ix_foreshadowings_payoff_chapter", table_name="foreshadowings")
    op.drop_index("ix_foreshadowings_planted_chapter", table_name="foreshadowings")
    op.drop_index("ix_foreshadowings_novel_id", table_name="foreshadowings")
    op.drop_index("ix_foreshadowings_id", table_name="foreshadowings")
    op.drop_table("foreshadowings")

    op.drop_index("ix_dependency_novel_type", table_name="chapter_dependencies")
    op.drop_index("ix_dependency_from_to", table_name="chapter_dependencies")
    op.drop_index("ix_chapter_dependencies_to_chapter", table_name="chapter_dependencies")
    op.drop_index("ix_chapter_dependencies_from_chapter", table_name="chapter_dependencies")
    op.drop_index("ix_chapter_dependencies_novel_id", table_name="chapter_dependencies")
    op.drop_index("ix_chapter_dependencies_id", table_name="chapter_dependencies")
    op.drop_table("chapter_dependencies")

    op.drop_index("ix_lore_fact", table_name="lore_entries")
    op.drop_index("ix_lore_novel_category", table_name="lore_entries")
    op.drop_index("ix_lore_entries_category", table_name="lore_entries")
    op.drop_index("ix_lore_entries_novel_id", table_name="lore_entries")
    op.drop_index("ix_lore_entries_id", table_name="lore_entries")
    op.drop_table("lore_entries")

    op.drop_index("ix_timeline_chapter", table_name="timelines")
    op.drop_index("ix_timeline_novel_chrono", table_name="timelines")
    op.drop_index("ix_timelines_novel_id", table_name="timelines")
    op.drop_index("ix_timelines_id", table_name="timelines")
    op.drop_table("timelines")

    op.drop_index("ix_setting_parent", table_name="world_settings")
    op.drop_index("ix_setting_novel_type", table_name="world_settings")
    op.drop_index("ix_world_settings_type", table_name="world_settings")
    op.drop_index("ix_world_settings_novel_id", table_name="world_settings")
    op.drop_index("ix_world_settings_name", table_name="world_settings")
    op.drop_index("ix_world_settings_id", table_name="world_settings")
    op.drop_table("world_settings")

    op.drop_index("ix_relationship_type", table_name="character_relationships")
    op.drop_index("ix_relationship_chars", table_name="character_relationships")
    op.drop_index("ix_character_relationships_related_character_id", table_name="character_relationships")
    op.drop_index("ix_character_relationships_character_id", table_name="character_relationships")
    op.drop_index("ix_character_relationships_novel_id", table_name="character_relationships")
    op.drop_index("ix_character_relationships_id", table_name="character_relationships")
    op.drop_table("character_relationships")

    op.drop_index("ix_character_role", table_name="characters")
    op.drop_index("ix_character_novel_name", table_name="characters")
    op.drop_index("ix_characters_novel_id", table_name="characters")
    op.drop_index("ix_characters_name", table_name="characters")
    op.drop_index("ix_characters_id", table_name="characters")
    op.drop_table("characters")

    change_significance_enum.drop(op.get_bind(), checkfirst=True)
    change_type_enum.drop(op.get_bind(), checkfirst=True)
    edit_type_enum.drop(op.get_bind(), checkfirst=True)
    foreshadow_status_enum.drop(op.get_bind(), checkfirst=True)
    dependency_type_enum.drop(op.get_bind(), checkfirst=True)
    setting_type_enum.drop(op.get_bind(), checkfirst=True)
    character_role_enum.drop(op.get_bind(), checkfirst=True)
