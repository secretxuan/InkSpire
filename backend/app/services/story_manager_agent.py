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

from app.models.character import Character, CharacterRole, CharacterRelationship
from app.models.world_setting import WorldSetting, SettingType
from app.models.chapter_dependency import ChapterDependency, DependencyType, Foreshadowing, ForeshadowingStatus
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
        existing_characters = await self._load_existing_characters(novel.id)
        open_logic = await self._load_open_logic_items(novel.id, chapter_number)
        decisions = await self._plan_decisions(novel, chapter_number, chapter_content, llm, existing_characters, open_logic)

        created_characters = await self._apply_characters(
            novel.id,
            chapter_number,
            chapter_content,
            decisions.get("characters", []),
            existing_characters,
        )

        # Reload after character apply so relationship parsing can use newly created IDs.
        refreshed_characters = await self._load_existing_characters(novel.id)

        created = {
            "characters": created_characters,
            "world_settings": await self._apply_world_settings(novel.id, chapter_number, chapter_content, decisions.get("world_settings", [])),
            "foreshadowings": await self._apply_foreshadowings(novel.id, chapter_number, chapter_content, decisions.get("foreshadowings", [])),
            "dependencies": await self._apply_dependencies(novel.id, chapter_number, chapter_content, decisions.get("dependencies", [])),
            "relationships": await self._apply_relationships(novel.id, chapter_number, chapter_content, decisions.get("relationships", []), refreshed_characters),
            "foreshadowings_paid": await self._apply_paid_foreshadowings(novel.id, chapter_number, chapter_content, decisions.get("paid_foreshadowings", [])),
            "dependencies_resolved": await self._apply_resolved_dependencies(novel.id, chapter_number, chapter_content, decisions.get("resolved_dependencies", [])),
        }

        created["auto_accepted"] = await self._auto_accept_pending_ai_decisions(novel.id)

        await self.db.commit()
        return created

    async def _plan_decisions(
        self,
        novel: Novel,
        chapter_number: int,
        chapter_content: str,
        llm: BaseLLM,
        existing_characters: List[Dict[str, Any]],
        open_logic: Dict[str, List[Dict[str, Any]]],
    ) -> Dict[str, Any]:
        system_prompt = (
            "你是小说故事管理器。你的任务不是续写文本，而是输出结构化故事管理决策。"
            "根据当前章节内容，提炼并建议需要更新的角色、世界观设定、伏笔与章节依赖。"
            "只输出 JSON，不要解释，不要 markdown 代码块。"
        )

        existing_character_lines = [
            f"- {item['name']} (importance={item['importance_score']}, first_chapter={item.get('first_appearance_chapter') or '-'})"
            for item in existing_characters[:120]
        ]
        existing_character_text = "\n".join(existing_character_lines) if existing_character_lines else "- 无"
        unresolved_dependency_lines = [
            f"- dependency_id={item['id']}, from={item['from_chapter']}, to={item['to_chapter']}, description={item['description']}"
            for item in open_logic.get("dependencies", [])[:120]
        ]
        unresolved_dependency_text = "\n".join(unresolved_dependency_lines) if unresolved_dependency_lines else "- 无"

        unpaid_foreshadowing_lines = [
            f"- foreshadowing_id={item['id']}, planted={item['planted_chapter']}, expected={item.get('expected_payoff_chapter')}, description={item['description']}"
            for item in open_logic.get("foreshadowings", [])[:120]
        ]
        unpaid_foreshadowing_text = "\n".join(unpaid_foreshadowing_lines) if unpaid_foreshadowing_lines else "- 无"

        user_prompt = f"""
小说ID: {novel.id}
类型: {novel.genre or 'general_fiction'}
章节号: {chapter_number}

    截至当前已存在人物（禁止重复创建）：
    {existing_character_text}

    待处理未解决依赖（可自动标记解决）：
    {unresolved_dependency_text}

    待处理未回收伏笔（可自动回收）：
    {unpaid_foreshadowing_text}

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
    ],
    "relationships": [
        {{
            "character_a": "人物A",
            "character_b": "人物B",
            "relationship_type": "mentor|ally|enemy|family|lover|rival|friend|colleague|other",
            "description": "关系说明",
            "intensity": 1-10,
            "necessity_score": 1-10,
            "evidence": "本章证据短语"
        }}
    ],
    "paid_foreshadowings": [
        {{
            "foreshadowing_id": 12,
            "payoff_description": "本章如何回收",
            "necessity_score": 1-10,
            "evidence": "本章证据短语"
        }}
    ],
    "resolved_dependencies": [
        {{
            "dependency_id": 99,
            "resolution_note": "本章如何解决依赖",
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
7) characters 只能包含“截至当前已存在人物”中没有的新人物。
8) characters 按重要程度从高到低排序。
9) relationships 只能使用“已存在人物 + 本次新增人物”，禁止凭空造人。
10) paid_foreshadowings 与 resolved_dependencies 只能使用给定 id，不允许编造。
11) 若本章确实完成了回收/解决，应尽量输出对应 id，实现自动闭环。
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

    async def _apply_characters(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str,
        items: List[Dict[str, Any]],
        existing_characters: List[Dict[str, Any]],
    ) -> int:
        created_or_updated = 0
        existing_names = {self._normalize_name(str(item.get("name", ""))) for item in existing_characters if item.get("name")}
        ranked_items = sorted(
            items,
            key=lambda item: self._to_int(item.get("importance_score")) or self._to_int(item.get("necessity_score")) or 0,
            reverse=True,
        )

        for item in ranked_items[:12]:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            normalized_name = self._normalize_name(name)
            if normalized_name in existing_names:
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
                importance_score = self._to_int(item.get("importance_score")) or self._to_int(item.get("necessity_score")) or 5
                decision_meta = self._build_ai_decision_meta(
                    chapter_number,
                    {
                        "importance_score": max(1, min(10, importance_score)),
                        "evidence": str(item.get("evidence", "")).strip() or None,
                    },
                )
                character = Character(
                    novel_id=novel_id,
                    name=name,
                    role=role,
                    first_appearance_chapter=chapter_number,
                    character_metadata=decision_meta,
                )
                self.db.add(character)
                created_or_updated += 1
                existing_names.add(normalized_name)

            # Do not overwrite existing user-maintained records.
            if not character.first_appearance_chapter:
                character.first_appearance_chapter = chapter_number

        return created_or_updated

    async def _apply_relationships(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str,
        items: List[Dict[str, Any]],
        known_characters: List[Dict[str, Any]],
    ) -> int:
        if not items:
            return 0

        by_name: Dict[str, Dict[str, Any]] = {}
        for item in known_characters:
            name = str(item.get("name", "")).strip()
            if not name:
                continue
            by_name[self._normalize_name(name)] = item

        existing_rel_result = await self.db.execute(
            select(CharacterRelationship)
            .where(CharacterRelationship.novel_id == novel_id)
        )
        existing_relationships = existing_rel_result.scalars().all()
        existing_keys = {
            (
                min(rel.character_id, rel.related_character_id),
                max(rel.character_id, rel.related_character_id),
                (rel.relationship_type or "").strip().lower(),
            )
            for rel in existing_relationships
        }

        created = 0
        ranked_items = sorted(
            items,
            key=lambda item: self._to_int(item.get("intensity")) or self._to_int(item.get("necessity_score")) or 0,
            reverse=True,
        )

        for item in ranked_items[:12]:
            char_a_name = str(item.get("character_a") or item.get("from_character") or "").strip()
            char_b_name = str(item.get("character_b") or item.get("to_character") or "").strip()
            if not char_a_name or not char_b_name:
                continue
            if not self._is_necessary_item(item, chapter_content, char_a_name, char_b_name, item.get("description")):
                continue

            char_a = by_name.get(self._normalize_name(char_a_name))
            char_b = by_name.get(self._normalize_name(char_b_name))
            if not char_a or not char_b:
                continue

            id_a = int(char_a["id"])
            id_b = int(char_b["id"])
            if id_a == id_b:
                continue

            relationship_type = str(item.get("relationship_type", "other")).strip() or "other"
            key = (min(id_a, id_b), max(id_a, id_b), relationship_type.lower())
            if key in existing_keys:
                continue

            rel = CharacterRelationship(
                novel_id=novel_id,
                character_id=id_a,
                related_character_id=id_b,
                relationship_type=relationship_type,
                description=str(item.get("description", "")).strip() or None,
                intensity=max(1, min(10, self._to_int(item.get("intensity")) or 5)),
                status="active",
                relationship_start_chapter=chapter_number,
            )
            self.db.add(rel)
            existing_keys.add(key)
            created += 1

        return created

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

    async def _apply_paid_foreshadowings(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str,
        items: List[Dict[str, Any]],
    ) -> int:
        if not items:
            return 0

        result = await self.db.execute(
            select(Foreshadowing)
            .where(Foreshadowing.novel_id == novel_id)
            .where(Foreshadowing.status == ForeshadowingStatus.UNPAID)
        )
        unpaid = result.scalars().all()
        by_id = {item.id: item for item in unpaid}

        resolved = 0
        for item in items[:20]:
            fs_id = self._to_int(item.get("foreshadowing_id") or item.get("id"))
            if not fs_id:
                continue
            target = by_id.get(fs_id)
            if not target:
                continue

            if not self._is_necessary_item(item, chapter_content, target.description, item.get("payoff_description")):
                continue

            target.status = ForeshadowingStatus.PAID
            target.payoff_chapter = chapter_number
            target.payoff_description = str(item.get("payoff_description", "")).strip() or "Auto paid by model decision"
            target.foreshadowing_metadata = self._merge_auto_meta(
                target.foreshadowing_metadata,
                chapter_number,
                {
                    "auto_paid": True,
                    "auto_paid_at_chapter": chapter_number,
                },
            )
            resolved += 1

        return resolved

    async def _apply_resolved_dependencies(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str,
        items: List[Dict[str, Any]],
    ) -> int:
        if not items:
            return 0

        result = await self.db.execute(
            select(ChapterDependency)
            .where(ChapterDependency.novel_id == novel_id)
            .where(ChapterDependency.is_resolved.is_(False))
        )
        unresolved = result.scalars().all()
        by_id = {item.id: item for item in unresolved}

        resolved = 0
        for item in items[:20]:
            dep_id = self._to_int(item.get("dependency_id") or item.get("id"))
            if not dep_id:
                continue
            target = by_id.get(dep_id)
            if not target:
                continue

            if not self._is_necessary_item(item, chapter_content, target.description, item.get("resolution_note")):
                continue

            target.is_resolved = True
            target.resolved_at_chapter = chapter_number
            target.dependency_metadata = self._merge_auto_meta(
                target.dependency_metadata,
                chapter_number,
                {
                    "auto_resolved": True,
                    "auto_resolution_note": str(item.get("resolution_note", "")).strip() or None,
                },
            )
            resolved += 1

        return resolved

    async def _auto_accept_pending_ai_decisions(self, novel_id: int) -> int:
        total = 0

        char_result = await self.db.execute(select(Character).where(Character.novel_id == novel_id))
        for item in char_result.scalars().all():
            new_meta, changed = self._accept_if_pending(item.character_metadata)
            if changed:
                item.character_metadata = new_meta
                total += 1

        ws_result = await self.db.execute(select(WorldSetting).where(WorldSetting.novel_id == novel_id))
        for item in ws_result.scalars().all():
            new_meta, changed = self._accept_if_pending(item.setting_metadata)
            if changed:
                item.setting_metadata = new_meta
                total += 1

        fs_result = await self.db.execute(select(Foreshadowing).where(Foreshadowing.novel_id == novel_id))
        for item in fs_result.scalars().all():
            new_meta, changed = self._accept_if_pending(item.foreshadowing_metadata)
            if changed:
                item.foreshadowing_metadata = new_meta
                total += 1

        dep_result = await self.db.execute(select(ChapterDependency).where(ChapterDependency.novel_id == novel_id))
        for item in dep_result.scalars().all():
            new_meta, changed = self._accept_if_pending(item.dependency_metadata)
            if changed:
                item.dependency_metadata = new_meta
                total += 1

        return total

    async def _load_open_logic_items(self, novel_id: int, chapter_number: int) -> Dict[str, List[Dict[str, Any]]]:
        dep_result = await self.db.execute(
            select(ChapterDependency)
            .where(ChapterDependency.novel_id == novel_id)
            .where(ChapterDependency.is_resolved.is_(False))
            .where(ChapterDependency.to_chapter <= chapter_number)
            .order_by(ChapterDependency.to_chapter, ChapterDependency.id)
            .limit(200)
        )
        dependencies = [
            {
                "id": item.id,
                "from_chapter": item.from_chapter,
                "to_chapter": item.to_chapter,
                "description": item.description,
            }
            for item in dep_result.scalars().all()
        ]

        fs_result = await self.db.execute(
            select(Foreshadowing)
            .where(Foreshadowing.novel_id == novel_id)
            .where(Foreshadowing.status == ForeshadowingStatus.UNPAID)
            .where(Foreshadowing.planted_chapter < chapter_number)
            .order_by(Foreshadowing.expected_payoff_chapter, Foreshadowing.id)
            .limit(200)
        )
        foreshadowings = [
            {
                "id": item.id,
                "planted_chapter": item.planted_chapter,
                "expected_payoff_chapter": item.expected_payoff_chapter,
                "description": item.description,
            }
            for item in fs_result.scalars().all()
        ]

        return {
            "dependencies": dependencies,
            "foreshadowings": foreshadowings,
        }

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

    async def _load_existing_characters(self, novel_id: int) -> List[Dict[str, Any]]:
        result = await self.db.execute(
            select(Character)
            .where(Character.novel_id == novel_id)
            .order_by(Character.id)
        )
        items = result.scalars().all()
        output: List[Dict[str, Any]] = []
        for item in items:
            meta = item.character_metadata or {}
            output.append({
                "id": item.id,
                "name": item.name,
                "first_appearance_chapter": item.first_appearance_chapter,
                "importance_score": self._to_int(meta.get("importance_score")) or 0,
            })
        output.sort(key=lambda x: (x.get("importance_score", 0), -(x.get("first_appearance_chapter") or 10**9)), reverse=True)
        return output

    def _normalize_name(self, raw: str) -> str:
        return re.sub(r"\s+", "", (raw or "").strip()).lower()

    def _accept_if_pending(self, meta: Optional[Dict[str, Any]]) -> tuple[Dict[str, Any], bool]:
        payload = dict(meta or {})
        status = str(payload.get("decision_status", "accepted"))
        source = str(payload.get("source", "manual"))
        if status != "pending" or source != "ai":
            return payload, False

        now = datetime.utcnow().isoformat()
        payload["decision_status"] = "accepted"
        payload["decision_updated_at"] = now
        payload["auto_accepted"] = True
        return payload, True

    def _merge_auto_meta(self, meta: Optional[Dict[str, Any]], chapter_number: int, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = dict(meta or {})
        payload.update(self._build_ai_decision_meta(chapter_number, extra))
        payload["decision_status"] = "accepted"
        payload["auto_accepted"] = True
        return payload

    def _build_ai_decision_meta(self, chapter_number: int, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        ts = datetime.utcnow().isoformat()
        payload: Dict[str, Any] = {
            "source": "ai",
            "decision_status": "accepted",
            "decision_chapter": chapter_number,
            "decision_created_at": ts,
            "decision_updated_at": ts,
            "auto_accepted": True,
        }
        if extra:
            payload.update({k: v for k, v in extra.items() if v is not None})
        return payload
