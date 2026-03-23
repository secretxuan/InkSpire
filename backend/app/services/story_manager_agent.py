"""
Story manager agent service.

Uses LLM output to propose and apply story-management decisions after chapter generation,
including character updates, world settings, foreshadowing, and chapter dependencies.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.character import Character, CharacterRole
from app.models.world_setting import WorldSetting, SettingType
from app.models.chapter_dependency import ChapterDependency, DependencyType, Foreshadowing
from app.models.novel import Novel
from app.services.llm.base import BaseLLM, GenerationConfig


class StoryManagerAgent:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def apply_model_decisions(
        self,
        novel: Novel,
        chapter_number: int,
        chapter_content: str,
        llm: BaseLLM,
    ) -> Dict[str, int]:
        decisions = await self._plan_decisions(novel, chapter_number, chapter_content, llm)

        created = {
            "characters": await self._apply_characters(novel.id, chapter_number, chapter_content, decisions.get("characters", [])),
            "world_settings": await self._apply_world_settings(novel.id, chapter_number, chapter_content, decisions.get("world_settings", [])),
            "foreshadowings": await self._apply_foreshadowings(novel.id, chapter_number, chapter_content, decisions.get("foreshadowings", [])),
            "dependencies": await self._apply_dependencies(novel.id, chapter_number, chapter_content, decisions.get("dependencies", [])),
        }

        await self.db.commit()
        return created

    async def _plan_decisions(
        self,
        novel: Novel,
        chapter_number: int,
        chapter_content: str,
        llm: BaseLLM,
    ) -> Dict[str, Any]:
        system_prompt = (
            "你是小说故事管理器。你的任务不是续写文本，而是输出结构化故事管理决策。"
            "根据当前章节内容，提炼并建议需要更新的角色、世界观设定、伏笔与章节依赖。"
            "只输出 JSON，不要解释，不要 markdown 代码块。"
        )

        user_prompt = f"""
小说ID: {novel.id}
类型: {novel.genre or 'general_fiction'}
章节号: {chapter_number}

章节正文:
{chapter_content[:12000]}

请输出 JSON，格式如下（字段可省略，但必须是合法 JSON 对象）：
{{
  "characters": [
    {{
      "name": "角色名",
      "role": "protagonist|antagonist|supporting|minor|cameo",
      "motivation": "可选",
            "background": "可选",
            "necessity_score": 1-10,
            "evidence": "本章证据短语"
    }}
  ],
  "world_settings": [
    {{
      "name": "设定名",
      "type": "cultivation|organization|geography|magic_system|technology|culture|history|economy|religion|politics|other",
            "description": "描述",
            "necessity_score": 1-10,
            "evidence": "本章证据短语"
    }}
  ],
  "foreshadowings": [
    {{
      "description": "伏笔描述",
      "expected_payoff_chapter": 12,
      "importance": 1-10,
            "payoff_hint": "可选",
            "necessity_score": 1-10,
            "evidence": "本章证据短语"
    }}
  ],
  "dependencies": [
    {{
      "to_chapter": {chapter_number + 1},
      "dependency_type": "foreshadow|character_arc|plot_continuity|setting|callback|continuation",
      "description": "依赖描述",
      "strength": 1-10,
            "keywords": ["关键词1", "关键词2"],
            "necessity_score": 1-10,
            "evidence": "本章证据短语"
    }}
  ]
}}

约束：
1) 只包含本章真正出现或明确引出的信息，且对后续一致性有实际价值。
2) 每个数组最多 5 条，避免噪音。
3) 不确定就省略，不要编造。
4) necessity_score < 7 的项不要输出。
5) 禁止“无病呻吟”式解读：不要把普通情绪波动包装成重大伏笔或依赖。
6) 如果没有必要新增，请返回空数组，不要为了凑数输出。
"""

        config = GenerationConfig(
            model=llm.DEFAULT_MODEL if hasattr(llm, "DEFAULT_MODEL") else "gpt-4o",
            temperature=0.2,
            max_tokens=1800,
        )

        response = await llm.generate(
            prompt=user_prompt,
            config=config,
            system_prompt=system_prompt,
        )

        return self._parse_json_response(response.content)

    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        text = content.strip()

        try:
            return json.loads(text)
        except Exception:
            pass

        fenced = re.search(r"```(?:json)?\s*(\{[\s\S]*\})\s*```", text)
        if fenced:
            try:
                return json.loads(fenced.group(1))
            except Exception:
                pass

        plain = re.search(r"(\{[\s\S]*\})", text)
        if plain:
            try:
                return json.loads(plain.group(1))
            except Exception:
                pass

        return {}

    async def _apply_characters(self, novel_id: int, chapter_number: int, chapter_content: str, items: List[Dict[str, Any]]) -> int:
        created_or_updated = 0
        for item in items[:5]:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            if not self._is_necessary_item(item, chapter_content, name):
                continue

            role = self._parse_character_role(item.get("role"))

            result = await self.db.execute(
                select(Character)
                .where(Character.novel_id == novel_id)
                .where(Character.name == name)
            )
            character = result.scalar_one_or_none()

            if character is None:
                decision_meta = self._build_ai_decision_meta(chapter_number)
                character = Character(
                    novel_id=novel_id,
                    name=name,
                    role=role,
                    first_appearance_chapter=chapter_number,
                    character_metadata=decision_meta,
                )
                self.db.add(character)
                created_or_updated += 1

            # Do not overwrite existing user-maintained records.
            if not character.first_appearance_chapter:
                character.first_appearance_chapter = chapter_number

        return created_or_updated

    async def _apply_world_settings(self, novel_id: int, chapter_number: int, chapter_content: str, items: List[Dict[str, Any]]) -> int:
        created_or_updated = 0
        for item in items[:5]:
            name = str(item.get("name", "")).strip()
            description = str(item.get("description", "")).strip()
            if not name or not description:
                continue
            if not self._is_necessary_item(item, chapter_content, name, description):
                continue

            setting_type = self._parse_setting_type(item.get("type"))

            result = await self.db.execute(
                select(WorldSetting)
                .where(WorldSetting.novel_id == novel_id)
                .where(WorldSetting.name == name)
            )
            setting = result.scalar_one_or_none()

            if setting is None:
                decision_meta = self._build_ai_decision_meta(chapter_number)
                setting = WorldSetting(
                    novel_id=novel_id,
                    name=name,
                    type=setting_type,
                    description=description,
                    first_mentioned_chapter=chapter_number,
                    setting_metadata=decision_meta,
                )
                self.db.add(setting)
                created_or_updated += 1

            if not setting.first_mentioned_chapter:
                setting.first_mentioned_chapter = chapter_number

        return created_or_updated

    async def _apply_foreshadowings(self, novel_id: int, chapter_number: int, chapter_content: str, items: List[Dict[str, Any]]) -> int:
        created = 0
        for item in items[:5]:
            description = str(item.get("description", "")).strip()
            if not description:
                continue

            importance = self._to_int(item.get("importance")) or 5
            expected_payoff = self._to_int(item.get("expected_payoff_chapter"))
            if importance < 6:
                continue
            if expected_payoff is not None and expected_payoff <= chapter_number:
                continue
            if not self._is_necessary_item(item, chapter_content, description, item.get("payoff_hint")):
                continue

            result = await self.db.execute(
                select(Foreshadowing)
                .where(Foreshadowing.novel_id == novel_id)
                .where(Foreshadowing.planted_chapter == chapter_number)
                .where(Foreshadowing.description == description)
            )
            existing = result.scalar_one_or_none()
            if existing:
                continue

            payoff_hint = str(item.get("payoff_hint", "")).strip() or None

            fs = Foreshadowing(
                novel_id=novel_id,
                planted_chapter=chapter_number,
                description=description,
                expected_payoff_chapter=expected_payoff,
                importance=max(1, min(10, importance)),
                payoff_hint=payoff_hint,
                foreshadowing_metadata=self._build_ai_decision_meta(chapter_number),
            )
            self.db.add(fs)
            created += 1

        return created

    async def _apply_dependencies(self, novel_id: int, chapter_number: int, chapter_content: str, items: List[Dict[str, Any]]) -> int:
        created = 0
        for item in items[:5]:
            to_chapter = self._to_int(item.get("to_chapter"))
            description = str(item.get("description", "")).strip()
            if not to_chapter or to_chapter <= chapter_number or not description:
                continue
            if to_chapter > chapter_number + 8:
                continue

            keywords = item.get("keywords") if isinstance(item.get("keywords"), list) else None
            keyword_text = " ".join(keywords or [])
            if not self._is_necessary_item(item, chapter_content, description, keyword_text):
                continue

            dep_type = self._parse_dependency_type(item.get("dependency_type"))
            strength = self._to_int(item.get("strength")) or 5

            result = await self.db.execute(
                select(ChapterDependency)
                .where(ChapterDependency.novel_id == novel_id)
                .where(ChapterDependency.from_chapter == chapter_number)
                .where(ChapterDependency.to_chapter == to_chapter)
                .where(ChapterDependency.description == description)
            )
            existing = result.scalar_one_or_none()
            if existing:
                continue

            dep = ChapterDependency(
                novel_id=novel_id,
                from_chapter=chapter_number,
                to_chapter=to_chapter,
                dependency_type=dep_type,
                description=description,
                strength=max(1, min(10, strength)),
                keywords=keywords,
                dependency_metadata=self._build_ai_decision_meta(chapter_number),
            )
            self.db.add(dep)
            created += 1

        return created

    def _parse_character_role(self, raw: Any) -> CharacterRole:
        value = str(raw or "supporting").strip().lower()
        mapping = {
            "protagonist": CharacterRole.PROTAGONIST,
            "antagonist": CharacterRole.ANTAGONIST,
            "supporting": CharacterRole.SUPPORTING,
            "minor": CharacterRole.MINOR,
            "cameo": CharacterRole.CAMEO,
        }
        return mapping.get(value, CharacterRole.SUPPORTING)

    def _parse_setting_type(self, raw: Any) -> SettingType:
        value = str(raw or "other").strip().lower()
        mapping = {
            "cultivation": SettingType.CULTIVATION,
            "organization": SettingType.ORGANIZATION,
            "geography": SettingType.GEOGRAPHY,
            "magic_system": SettingType.MAGIC_SYSTEM,
            "technology": SettingType.TECHNOLOGY,
            "culture": SettingType.CULTURE,
            "history": SettingType.HISTORY,
            "economy": SettingType.ECONOMY,
            "religion": SettingType.RELIGION,
            "politics": SettingType.POLITICS,
            "other": SettingType.OTHER,
        }
        return mapping.get(value, SettingType.OTHER)

    def _parse_dependency_type(self, raw: Any) -> DependencyType:
        value = str(raw or "continuation").strip().lower()
        mapping = {
            "foreshadow": DependencyType.FORESHADOW,
            "character_arc": DependencyType.CHARACTER_ARC,
            "plot_continuity": DependencyType.PLOT_CONTINUITY,
            "setting": DependencyType.SETTING_REFERENCE,
            "callback": DependencyType.CALLBACK,
            "continuation": DependencyType.CONTINUATION,
        }
        return mapping.get(value, DependencyType.CONTINUATION)

    def _to_int(self, raw: Any) -> Optional[int]:
        try:
            return int(raw)
        except (TypeError, ValueError):
            return None

    def _is_necessary_item(self, item: Dict[str, Any], chapter_content: str, *fallback_signals: Any) -> bool:
        score = self._to_int(item.get("necessity_score")) or self._to_int(item.get("necessity"))
        evidence = str(item.get("evidence", "")).strip()

        if score is not None and score < 7:
            return False

        if evidence and self._content_has_support(chapter_content, evidence):
            return True

        return self._content_has_support(chapter_content, *fallback_signals)

    def _content_has_support(self, chapter_content: str, *signals: Any) -> bool:
        content = (chapter_content or "").lower()
        if not content:
            return False

        for signal in signals:
            text = str(signal or "").strip().lower()
            if len(text) >= 3 and text in content:
                return True

            tokens = re.findall(r"[a-z]{3,}|[\u4e00-\u9fff]{2,}", text)
            if not tokens:
                continue

            hits = sum(1 for token in tokens[:8] if token in content)
            if hits >= 2:
                return True

        return False

    def _build_ai_decision_meta(self, chapter_number: int) -> Dict[str, Any]:
        ts = datetime.utcnow().isoformat()
        return {
            "source": "ai",
            "decision_status": "pending",
            "decision_chapter": chapter_number,
            "decision_created_at": ts,
            "decision_updated_at": ts,
        }
