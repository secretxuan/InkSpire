"""
Plot Coherence Checker Service

This system tracks plot threads, foreshadowing, events, and character motivations
to ensure narrative coherence in long novels.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
import logging
import re

from app.models.novel import Novel
from app.models.chapter import Chapter


logger = logging.getLogger(__name__)


@dataclass
class PlotThread:
    """A plot thread/storyline"""
    thread_id: str
    title: str
    description: str = ""

    # Tracking
    introduced_chapter: int = 0
    mentioned_chapters: List[int] = field(default_factory=list)
    resolved_chapter: Optional[int] = None
    status: str = "active"  # active, resolved, abandoned

    # Details
    characters_involved: List[str] = field(default_factory=list)
    key_events: List[str] = field(default_factory=list)

    # Foreshadowing
    is_foreshadowing: bool = False
    foreshadowing_clues: List[str] = field(default_factory=list)

    # Priority
    importance: str = "medium"  # critical, major, minor


@dataclass
class TimelineEvent:
    """An event in the story timeline"""
    event_id: str
    chapter: int
    description: str
    characters_involved: List[str] = field(default_factory=list)
    location: Optional[str] = None
    time_reference: Optional[str] = None  # "三日前", "翌日", etc.

    # Links
    related_events: List[str] = field(default_factory=list)
    causes: List[str] = field(default_factory=list)
    effects: List[str] = field(default_factory=list)


@dataclass
class CharacterMotivation:
    """Character's motivation at a point in time"""
    character_name: str
    chapter: int
    primary_motivation: str
    secondary_motivations: List[str] = field(default_factory=list)

    # Context
    motivation_source: str = ""  # What drives this motivation
    strength: str = "medium"  # weak, medium, strong, burning


@dataclass
class CoherenceIssue:
    """Detected coherence issue"""
    issue_id: str
    issue_type: str  # unresolved_foreshadowing, plot_hole, timeline_conflict, motivation_change, etc.
    severity: str  # critical, warning, info

    chapter_from: int
    chapter_to: int

    description: str
    details: Dict[str, Any] = field(default_factory=dict)

    # Suggestion
    suggestion: str = ""

    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class PlotCoherenceChecker:
    """
    Plot coherence checker for long novels

    Tracks:
    - Plot threads and storylines
    - Foreshadowing and callbacks
    - Event timelines and causality
    - Character motivations and arcs
    - Narrative consistency
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize PlotCoherenceChecker

        Args:
            db: Database session
        """
        self.db = db
        self.plot_threads: Dict[str, PlotThread] = {}
        self.timeline_events: List[TimelineEvent] = []
        self.character_motivations: Dict[str, List[CharacterMotivation]] = {}
        self.issues: List[CoherenceIssue] = []

    async def extract_plot_elements(
        self,
        novel_id: int,
        chapter_number: int,
        chapter_content: str,
        chapter_title: str = ""
    ) -> Dict[str, Any]:
        """
        Extract plot elements from chapter

        Args:
            novel_id: The novel ID
            chapter_number: Chapter number
            chapter_content: Chapter content
            chapter_title: Chapter title

        Returns:
            Extracted plot elements
        """
        elements = {
            "plot_threads": [],
            "events": [],
            "motivations": [],
            "foreshadowing": [],
            "references": []
        }

        # Extract plot threads (major storylines)
        threads = await self._extract_plot_threads(chapter_content, chapter_number)
        elements["plot_threads"] = threads

        # Extract events
        events = await self._extract_events(chapter_content, chapter_number)
        elements["events"] = events

        # Extract character motivations
        motivations = await self._extract_motivations(chapter_content, chapter_number)
        elements["motivations"] = motivations

        # Extract foreshadowing clues
        foreshadowing = await self._extract_foreshadowing(chapter_content, chapter_number)
        elements["foreshadowing"] = foreshadowing

        # Extract references to past events
        references = await self._extract_time_references(chapter_content, chapter_number)
        elements["references"] = references

        return elements

    async def check_coherence(
        self,
        novel_id: int,
        current_chapter: int,
        current_content: str
    ) -> List[CoherenceIssue]:
        """
        Check plot coherence for new chapter

        Args:
            novel_id: The novel ID
            current_chapter: Current chapter number
            current_content: Current chapter content

        Returns:
            List of coherence issues found
        """
        self.issues = []

        # Load existing plot data
        await self._load_plot_data(novel_id)

        # Extract current chapter elements
        current_elements = await self.extract_plot_elements(
            novel_id=novel_id,
            chapter_number=current_chapter,
            chapter_content=current_content
        )

        # Check for unresolved foreshadowing
        await self._check_unresolved_foreshadowing(current_chapter)

        # Check for plot holes
        await self._check_plot_holes(current_elements, current_chapter)

        # Check timeline consistency
        await self._check_timeline_consistency(current_elements, current_chapter)

        # Check motivation consistency
        await self._check_motivation_consistency(current_elements, current_chapter)

        # Check for abandoned plot threads
        await self._check_abandoned_threads(current_chapter)

        return self.issues

    async def _check_unresolved_foreshadowing(self, current_chapter: int):
        """Check for unresolved foreshadowing"""
        unresolved_threshold = 30  # Chapters

        for thread_id, thread in self.plot_threads.items():
            if thread.is_foreshadowing and thread.status == "active":
                chapters_since_introduction = current_chapter - thread.introduced_chapter

                if chapters_since_introduction > unresolved_threshold:
                    if thread.resolved_chapter is None:
                        self.issues.append(CoherenceIssue(
                            issue_id=f"unresolved_{thread_id}",
                            issue_type="unresolved_foreshadowing",
                            severity="warning",
                            chapter_from=thread.introduced_chapter,
                            chapter_to=current_chapter,
                            description=f"伏笔'{thread.title}'引入{chapters_since_introduction}章后仍未回收",
                            details={
                                "thread_title": thread.title,
                                "chapters_since": chapters_since_introduction,
                                "clues": thread.foreshadowing_clues
                            },
                            suggestion=f"建议在{current_chapter}章或后续章节中回收此伏笔，或明确标记为长期伏笔。"
                        ))

    async def _check_plot_holes(self, current_elements: Dict[str, Any], current_chapter: int):
        """Check for plot holes and logical inconsistencies"""
        # Check for impossible situations
        content = "\n".join([e.get("description", "") for e in current_elements["events"]])

        # Look for keywords indicating impossible escapes/resolutions
        hole_patterns = [
            (r"逃脱|逃离|冲出", "impossible_escape", "被困后无解释逃脱"),
            (r"获得|找到|发现", "deus_ex_machina", "突然获得关键物品无铺垫"),
            (r"想起|记起|回忆起", "sudden_memory", "突然想起关键信息无铺垫"),
            (r"原来|竟然|没想到", "unrealized_twist", "缺乏伏笔的反转")
        ]

        for pattern, hole_type, description in hole_patterns:
            if re.search(pattern, content):
                # This is a simple heuristic - would need NLP for accuracy
                self.issues.append(CoherenceIssue(
                    issue_id=f"plothole_{hole_type}_{current_chapter}",
                    issue_type="potential_plot_hole",
                    severity="info",
                    chapter_from=current_chapter,
                    chapter_to=current_chapter,
                    description=f"检测到可能的情节漏洞：{description}",
                    details={
                        "hole_type": hole_type,
                        "pattern": pattern
                    },
                    suggestion=f"请检查此情节是否有充分铺垫和合理解释。"
                ))

    async def _check_timeline_consistency(self, current_elements: Dict[str, Any], current_chapter: int):
        """Check for timeline conflicts"""
        current_refs = current_elements.get("references", [])

        for ref in current_refs:
            ref_description = ref.get("description", "")
            ref_time = ref.get("time_reference", "")

            # Check if reference conflicts with established timeline
            for event in self.timeline_events:
                if event.chapter < current_chapter:
                    # Simple check: if reference is vague but event is recent
                    if any(keyword in ref_description for keyword in ["三日前", "前几天", "不久前"]):
                        if current_chapter - event.chapter > 10:
                            self.issues.append(CoherenceIssue(
                                issue_id=f"timeline_{current_chapter}_{event.event_id}",
                                issue_type="timeline_vagueness",
                                severity="info",
                                chapter_from=event.chapter,
                                chapter_to=current_chapter,
                                description=f"时间引用模糊：'{ref_description}'引用{event.chapter}章事件",
                                details={
                                    "reference": ref_description,
                                    "referenced_event": event.description,
                                    "chapter_gap": current_chapter - event.chapter
                                },
                                suggestion=f"建议明确时间跨度，或说明是回忆场景。"
                            ))

    async def _check_motivation_consistency(self, current_elements: Dict[str, Any], current_chapter: int):
        """Check for character motivation inconsistencies"""
        current_motivations = current_elements.get("motivations", [])

        for motivation in current_motivations:
            character = motivation.get("character", "")
            primary = motivation.get("primary_motivation", "")

            if not character or not primary:
                continue

            # Check against previous motivations
            if character in self.character_motivations:
                prev_motivations = self.character_motivations[character]

                for prev_mot in prev_motivations:
                    # Check if motivation completely changed
                    if prev_mot.primary_motivation != primary:
                        # Check if there was a transition
                        chapters_diff = current_chapter - prev_mot.chapter

                        if chapters_diff > 20:  # Significant time gap without transition
                            self.issues.append(CoherenceIssue(
                                issue_id=f"motivation_{character}_{current_chapter}",
                                issue_type="motivation_change",
                                severity="warning",
                                chapter_from=prev_mot.chapter,
                                chapter_to=current_chapter,
                                description=f"{character}的动机从'{prev_mot.primary_motivation}'变为'{primary}'",
                                details={
                                    "character": character,
                                    "previous_motivation": prev_mot.primary_motivation,
                                    "current_motivation": primary,
                                    "chapters_gap": chapters_diff
                                },
                                suggestion=f"动机转变需要过渡剧情，建议增加内心挣扎或触发事件。"
                            ))

    async def _check_abandoned_threads(self, current_chapter: int):
        """Check for abandoned plot threads"""
        abandonment_threshold = 50  # Chapters

        for thread_id, thread in self.plot_threads.items():
            if thread.status == "active":
                chapters_since_mention = current_chapter - max(thread.mentioned_chapters + [thread.introduced_chapter])

                if chapters_since_mention > abandonment_threshold:
                    if thread.importance in ["critical", "major"]:
                        self.issues.append(CoherenceIssue(
                            issue_id=f"abandoned_{thread_id}",
                            issue_type="abandoned_thread",
                            severity="warning",
                            chapter_from=thread.introduced_chapter,
                            chapter_to=current_chapter,
                            description=f"重要情节线'{thread.title}'已{chapters_since_mention}章未被提及",
                            details={
                                "thread_title": thread.title,
                                "importance": thread.importance,
                                "chapters_since": chapters_since_mention
                            },
                            suggestion=f"建议在后续章节中重新提起此情节线，或明确其已结束。"
                        ))

    async def _extract_plot_threads(self, content: str, chapter_number: int) -> List[Dict[str, Any]]:
        """Extract plot threads from content"""
        threads = []

        # Keywords indicating plot threads
        thread_keywords = [
            "主线", "任务", "目标", "计划", "阴谋", "秘密", "谜团",
            "探索", "寻找", "调查", "追查", "复仇", "修炼", "突破"
        ]

        for keyword in thread_keywords:
            if keyword in content:
                # Extract surrounding context
                sentences = re.split(r'[。！？]', content)
                for sentence in sentences:
                    if keyword in sentence:
                        threads.append({
                            "type": "plot_thread",
                            "keyword": keyword,
                            "context": sentence.strip(),
                            "chapter": chapter_number
                        })

        return threads

    async def _extract_events(self, content: str, chapter_number: int) -> List[Dict[str, Any]]:
        """Extract events from content"""
        events = []

        # Action verbs indicating events
        event_patterns = [
            r"(.{2,10})开始(.{2,20})",
            r"(.{2,10})决定(.{2,20})",
            r"(.{2,10})发现(.{2,20})",
            r"(.{2,10})遭遇(.{2,20})",
            r"(.{2,10})击败(.{2,20})"
        ]

        for pattern in event_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                if len(match.groups()) >= 2:
                    events.append({
                        "description": f"{match.group(1)}{match.group(2)}",
                        "actor": match.group(1),
                        "action": match.group(2),
                        "chapter": chapter_number
                    })

        return events

    async def _extract_motivations(self, content: str, chapter_number: int) -> List[Dict[str, Any]]:
        """Extract character motivations from content"""
        motivations = []

        # Motivation indicators
        motivation_patterns = [
            r"(.{2,5})想要(.{2,20})",
            r"(.{2,5})的目标是(.{2,20})",
            r"(.{2,5})决心(.{2,20})",
            r"(.{2,5})为了(.{2,20})",
            r"(.{2,5})必须(.{2,20})"
        ]

        for pattern in motivation_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                if len(match.groups()) >= 2:
                    motivations.append({
                        "character": match.group(1),
                        "primary_motivation": match.group(2),
                        "context": match.group(0),
                        "chapter": chapter_number
                    })

        return motivations

    async def _extract_foreshadowing(self, content: str, chapter_number: int) -> List[Dict[str, Any]]:
        """Extract foreshadowing clues from content"""
        foreshadowing = []

        # Foreshadowing indicators
        foreshadow_patterns = [
            r"(.{2,20})似乎(.{2,20})",
            r"(.{2,20})预感(.{2,20})",
            r"(.{2,20})暗示(.{2,20})",
            r"(.{2,20})感觉(.{2,10})不简单",
            r"(.{2,20})总觉得(.{2,20})"
        ]

        for pattern in foreshadow_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                if len(match.groups()) >= 2:
                    foreshadowing.append({
                        "description": match.group(0),
                        "subject": match.group(1),
                        "foreshadowing": match.group(2),
                        "chapter": chapter_number
                    })

        return foreshadowing

    async def _extract_time_references(self, content: str, chapter_number: int) -> List[Dict[str, Any]]:
        """Extract time references from content"""
        references = []

        # Time reference patterns
        time_patterns = [
            (r"(.{2,30})三日前", "三日前"),
            (r"(.{2,30})前几天", "前几天"),
            (r"(.{2,30})昨日", "昨日"),
            (r"(.{2,30})翌日", "翌日"),
            (r"(.{2,30})次日", "次日"),
            (r"(.{2,30})不久前", "不久前")
        ]

        for pattern, time_ref in time_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                references.append({
                    "description": match.group(1),
                    "time_reference": time_ref,
                    "chapter": chapter_number
                })

        return references

    async def generate_coherence_report(
        self,
        novel_id: int
    ) -> Dict[str, Any]:
        """
        Generate comprehensive coherence report

        Args:
            novel_id: The novel ID

        Returns:
            Coherence report
        """
        await self._load_plot_data(novel_id)

        report = {
            "novel_id": novel_id,
            "total_plot_threads": len(self.plot_threads),
            "total_events": len(self.timeline_events),
            "total_motivations": sum(len(mots) for mots in self.character_motivations.values()),
            "issues": {
                "critical": len([i for i in self.issues if i.severity == "critical"]),
                "warning": len([i for i in self.issues if i.severity == "warning"]),
                "info": len([i for i in self.issues if i.severity == "info"])
            },
            "issues_by_type": {},
            "unresolved_foreshadowing": [],
            "abandoned_threads": [],
            "recommendations": []
        }

        # Group issues by type
        for issue in self.issues:
            if issue.issue_type not in report["issues_by_type"]:
                report["issues_by_type"][issue.issue_type] = 0
            report["issues_by_type"][issue.issue_type] += 1

            if issue.issue_type == "unresolved_foreshadowing":
                report["unresolved_foreshadowing"].append(issue.details.get("thread_title", "Unknown"))

            if issue.issue_type == "abandoned_thread":
                report["abandoned_threads"].append(issue.details.get("thread_title", "Unknown"))

        # Generate recommendations
        if report["issues"]["critical"] > 0:
            report["recommendations"].append(
                f"发现{report['issues']['critical']}个严重连贯性问题，建议优先修复"
            )

        if len(report["unresolved_foreshadowing"]) > 5:
            report["recommendations"].append(
                f"有{len(report['unresolved_foreshadowing'])}个伏笔未回收，建议在后续章节中逐步解决"
            )

        return report

    async def get_plot_timeline(
        self,
        novel_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get chronological plot timeline

        Args:
            novel_id: The novel ID

        Returns:
            Timeline of plot events
        """
        await self._load_plot_data(novel_id)

        timeline = []
        for event in self.timeline_events:
            timeline.append({
                "chapter": event.chapter,
                "description": event.description,
                "characters": event.characters_involved,
                "location": event.location
            })

        return sorted(timeline, key=lambda x: x["chapter"])

    async def suggest_plot_improvements(
        self,
        issue_id: str
    ) -> List[str]:
        """
        Suggest improvements for a coherence issue

        Args:
            issue_id: The issue ID

        Returns:
            List of improvement suggestions
        """
        issue = next((i for i in self.issues if i.issue_id == issue_id), None)

        if not issue:
            return []

        suggestions = []

        if issue.issue_type == "unresolved_foreshadowing":
            thread_title = issue.details.get("thread_title", "")
            suggestions = [
                f"在后续章节中明确提及'{thread_title}'",
                f"增加一个场景让角色回忆起'{thread_title}'",
                f"设计一个情节高潮，让'{thread_title}'发挥作用"
            ]

        elif issue.issue_type == "motivation_change":
            character = issue.details.get("character", "")
            suggestions = [
                f"增加{character}内心挣扎的描写",
                f"设计一个触发事件，合理化动机转变",
                f"在章节间增加过渡剧情"
            ]

        elif issue.issue_type == "abandoned_thread":
            thread_title = issue.details.get("thread_title", "")
            suggestions = [
                f"在后续章节中重新提起'{thread_title}'",
                f"设计一个情节线将'{thread_title}'重新引入主线",
                f"明确说明'{thread_title}'已结束或不再重要"
            ]

        elif issue.issue_type == "potential_plot_hole":
            suggestions = [
                "检查前文是否有足够铺垫",
                "增加关键物品/信息的获取过程",
                "设计合理的逃脱/解决方案"
            ]

        return suggestions

    # Helper methods

    async def _load_plot_data(self, novel_id: int):
        """Load plot data from database"""
        # Get all chapters
        result = await self.db.execute(
            select(Chapter).where(
                and_(
                    Chapter.novel_id == novel_id,
                    Chapter.status == "published"
                )
            ).order_by(Chapter.chapter_number)
        )
        chapters = result.scalars().all()

        # Extract plot elements from each chapter
        for chapter in chapters:
            elements = await self.extract_plot_elements(
                novel_id=novel_id,
                chapter_number=chapter.chapter_number,
                chapter_content=chapter.content,
                chapter_title=chapter.title or ""
            )

            # Store plot threads
            for thread_data in elements["plot_threads"]:
                thread_id = f"thread_{chapter.chapter_number}_{hash(thread_data['context']) % 1000}"
                if thread_id not in self.plot_threads:
                    self.plot_threads[thread_id] = PlotThread(
                        thread_id=thread_id,
                        title=thread_data["context"][:50],
                        introduced_chapter=chapter.chapter_number
                    )
                self.plot_threads[thread_id].mentioned_chapters.append(chapter.chapter_number)

            # Store events
            for event_data in elements["events"]:
                event = TimelineEvent(
                    event_id=f"event_{chapter.chapter_number}_{hash(event_data['description']) % 1000}",
                    chapter=chapter.chapter_number,
                    description=event_data["description"],
                    characters_involved=[event_data.get("actor", "")]
                )
                self.timeline_events.append(event)

            # Store motivations
            for motivation_data in elements["motivations"]:
                character = motivation_data["character"]
                if character not in self.character_motivations:
                    self.character_motivations[character] = []

                motivation = CharacterMotivation(
                    character_name=character,
                    chapter=chapter.chapter_number,
                    primary_motivation=motivation_data["primary_motivation"]
                )
                self.character_motivations[character].append(motivation)
