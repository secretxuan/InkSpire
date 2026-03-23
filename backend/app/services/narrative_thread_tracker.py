"""
Narrative Thread Tracking System

This module manages and tracks multiple narrative threads in complex novels
with multiple POVs, timelines, and storylines running in parallel.

Key features:
- Narrative thread identification and tracking
- Timeline management (present, past, future)
- Thread connection analysis
- POV consistency checking
- Thread activity monitoring
- Narrative structure visualization

Round 212: 多线程叙事管理系统
"""

from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
from enum import Enum
import re
import logging

logger = logging.getLogger(__name__)


class ThreadType(str, Enum):
    """Types of narrative threads"""
    MAIN = "main"  # 主线
    SUB = "sub"  # 支线
    BACKGROUND = "background"  # 背景故事
    FLASHBACK = "flashback"  # 回忆线
    SIDE_STORY = "side_story"  # 插曲
    EPILOGUE = "epilogue"  # 后记


class ThreadStatus(str, Enum):
    """Status of narrative thread"""
    ACTIVE = "active"  # 正在发展
    PAUSED = "paused"  # 暂停
    RESOLVED = "resolved"  # 已完结
    ABANDONED = "abandoned"  # 已放弃


class POVType(str, Enum):
    """Types of POV"""
    FIRST_PERSON = "first_person"  # 我
    THIRD_PERSON_LIMITED = "third_person_limited"  # 他/她（限制）
    THIRD_PERSON_OMNISCIENT = "third_person_omniscient"  # 全知
    MULTIPLE = "multiple"  # 多重POV


@dataclass
class ThreadSegment:
    """A segment of a narrative thread"""
    thread_id: str
    chapter_number: int

    # POV information
    pov_character: str  # Whose POV this segment is from
    pov_type: POVType

    # Content
    content: str
    summary: str

    # Timeline
    timeline: str  # "present", "past", "future", "unknown"
    time_marker: Optional[str]  # e.g., "three days later"

    # Characters in this segment
    characters_present: List[str]

    # Key events
    events: List[str]

    # Connections to other threads
    references_to_threads: List[str]  # IDs of threads mentioned
    referenced_by_threads: List[str]  # IDs of threads that mention this


@dataclass
class NarrativeThread:
    """A narrative thread (storyline)"""
    thread_id: str
    thread_name: str
    thread_type: ThreadType

    # Thread metadata
    main_character: str  # Primary POV character
    supporting_characters: List[str]

    # Thread status
    status: ThreadStatus
    first_appeared: int  # Chapter number
    last_appeared: int  # Chapter number
    total_segments: int

    # All segments
    segments: List[ThreadSegment]

    # Timeline
    primary_timeline: str  # "present", "past", "future"

    # Connections
    connected_threads: List[str]  # IDs of related threads
    dependencies: List[str]  # IDs of threads this depends on

    # Plot points
    key_plot_points: List[str]
    unresolved_points: List[str]

    # Activity tracking
    chapters_since_last_appearance: int
    is_stale: bool

    # Thread quality
    coherence_score: float  # 0-1, how coherent the thread is


@dataclass
class TimelineRelationship:
    """Relationship between two timelines"""
    from_timeline: str
    to_timeline: str
    relationship_type: str  # "parallel", "sequential", "causal", "contrast"

    # Examples:
    # parallel: Present and past happening simultaneously
    # sequential: Past → Present
    # causal: Past event causes Present event
    # contrast: Present vs Past for comparison

    description: str


@dataclass
class POVTransition:
    """A POV transition between chapters"""
    from_chapter: int
    to_chapter: int

    from_pov: str
    to_pov: str

    transition_type: str  # "gradual", "abrupt", "scene_change", "time_skip"

    naturalness: float  # 0-1
    has_bridge: bool  # Whether there's a bridging element

    issues: List[str]


@dataclass
class ThreadCrossover:
    """A point where narrative threads cross"""
    crossover_id: str
    chapter_number: int

    involved_threads: List[str]  # Thread IDs that cross here

    crossover_type: str  # "merge", "split", "intersection", "contrast"

    description: str
    significance: float  # 0-1


class NarrativeThreadExtractor:
    """Extract narrative threads from content"""

    def __init__(self):
        """Initialize the extractor"""
        # POV indicators
        self.first_person_indicators = ['我', '我的', '我们', '我们的']
        self.third_person_indicators = ['他', '她', '它', '他的', '她的', '它的']

        # Timeline indicators
        self.timeline_indicators = {
            'present': ['现在', '今天', '目前', '此时'],
            'past': ['回忆', '想起', '记得', '那时', '当年', '从前', '过去'],
            'future': ['将来', '未来', '日后', '以后', '最终']
        }

    def extract_thread_segment(
        self,
        content: str,
        chapter_num: int,
        thread_id: str
    ) -> Optional[ThreadSegment]:
        """Extract a thread segment from content"""
        # Determine POV
        pov_character, pov_type = self._determine_pov(content)

        # Determine timeline
        timeline = self._determine_timeline(content)
        time_marker = self._extract_time_marker(content)

        # Extract characters
        characters = self._extract_characters(content)

        # Extract events
        events = self._extract_events(content)

        # Find thread references
        references = self._extract_thread_references(content)

        # Create summary
        summary = content[:100] + "..." if len(content) > 100 else content

        return ThreadSegment(
            thread_id=thread_id,
            chapter_number=chapter_num,
            pov_character=pov_character,
            pov_type=pov_type,
            content=content,
            summary=summary,
            timeline=timeline,
            time_marker=time_marker,
            characters_present=characters,
            events=events,
            references_to_threads=references,
            referenced_by_threads=[]
        )

    def _determine_pov(self, content: str) -> Tuple[str, POVType]:
        """Determine POV character and type"""
        # Count occurrences of first person indicators
        first_person_count = sum(content.count(ind) for ind in self.first_person_indicators)

        if first_person_count >= 3:
            # First person
            # Try to extract name (if mentioned)
            name_match = re.search(r'我是([\u4e00-\u9fa5]{2,3})', content)
            if name_match:
                return name_match.group(1), POVType.FIRST_PERSON
            return "我", POVType.FIRST_PERSON
        else:
            # Third person - find most mentioned character
            characters = self._extract_characters(content)
            if characters and len(characters) > 0:
                # Return most frequent character
                from collections import Counter
                counter = Counter(characters)
                main_char = counter.most_common(1)[0][0]
                return main_char, POVType.THIRD_PERSON_LIMITED

            return "unknown", POVType.THIRD_PERSON_OMNISCIENT

    def _determine_timeline(self, content: str) -> str:
        """Determine timeline of content"""
        scores = {}
        for timeline, indicators in self.timeline_indicators.items():
            score = sum(1 for ind in indicators if ind in content)
            scores[timeline] = score

        if scores and max(scores.values()) > 0:
            return max(scores.items(), key=lambda x: x[1])[0]

        return "present"

    def _extract_time_marker(self, content: str) -> Optional[str]:
        """Extract specific time marker"""
        patterns = [
            r'([^。]{2,20})后',
            r'([^。]{2,20})前',
            r'([^。]{2,20})时',
        ]

        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                return match.group(0)

        return None

    def _extract_characters(self, content: str) -> List[str]:
        """Extract character names"""
        # Simple heuristic
        characters = re.findall(r'([\u4e00-\u9fa5]{2,3})', content)

        # Filter common non-character words and possessive particles
        exclude = {'这个', '那个', '一个', '有人', '大家', '没有',
                  '此时', '这里', '那里', '什么', '怎么', '如何',
                  '他的', '她的', '它的', '我的', '我们的', '他们的',
                  '在森林', '里遇', '遇到了', '来到了', '继续'}
        characters = [c for c in characters if c not in exclude]

        return list(set(characters))

    def _extract_events(self, content: str) -> List[str]:
        """Extract key events"""
        events = []

        # Action verbs
        action_patterns = [
            r'([^。]{5,50})(?:战斗|逃跑|追击|相遇|发现|决定|离开)',
            r'([^。]{5,50})(?:死亡|获胜|失败|成功|完成)',
        ]

        for pattern in action_patterns:
            matches = re.findall(pattern, content)
            events.extend(matches[:3])  # Limit to 3 events

        return events

    def _extract_thread_references(self, content: str) -> List[str]:
        """Extract references to other threads"""
        # Look for mentions like "正如...所说"
        references = []

        reference_patterns = [
            r'正如([^。]{2,10})所说',
            r'([^。]{2,10})提到',
            r'([^。]{2,10})曾经',
        ]

        for pattern in reference_patterns:
            matches = re.findall(pattern, content)
            references.extend(matches)

        return references


class ThreadTracker:
    """Track narrative threads across chapters"""

    def __init__(self):
        """Initialize the tracker"""
        self.threads: Dict[str, NarrativeThread] = {}
        self.thread_segments: Dict[str, List[ThreadSegment]] = defaultdict(list)

    def create_thread(
        self,
        thread_id: str,
        thread_name: str,
        thread_type: ThreadType,
        main_character: str,
        first_chapter: int
    ) -> NarrativeThread:
        """Create a new narrative thread"""
        thread = NarrativeThread(
            thread_id=thread_id,
            thread_name=thread_name,
            thread_type=thread_type,
            main_character=main_character,
            supporting_characters=[],
            status=ThreadStatus.ACTIVE,
            first_appeared=first_chapter,
            last_appeared=first_chapter,
            total_segments=0,
            segments=[],
            primary_timeline="present",
            connected_threads=[],
            dependencies=[],
            key_plot_points=[],
            unresolved_points=[],
            chapters_since_last_appearance=0,
            is_stale=False,
            coherence_score=1.0
        )

        self.threads[thread_id] = thread
        return thread

    def add_segment(self, segment: ThreadSegment) -> None:
        """Add a segment to a thread"""
        self.thread_segments[segment.thread_id].append(segment)

        # Update thread metadata
        if segment.thread_id in self.threads:
            thread = self.threads[segment.thread_id]
            thread.last_appeared = segment.chapter_number
            thread.total_segments += 1
            thread.chapters_since_last_appearance = 0
            thread.is_stale = False

    def get_thread(self, thread_id: str) -> Optional[NarrativeThread]:
        """Get a thread by ID"""
        return self.threads.get(thread_id)

    def update_activity_status(self, current_chapter: int) -> None:
        """Update activity status for all threads"""
        for thread_id, thread in self.threads.items():
            thread.chapters_since_last_appearance = current_chapter - thread.last_appeared

            # Consider stale if not mentioned for 10+ chapters
            if thread.chapters_since_last_appearance >= 10:
                thread.is_stale = True
            elif thread.status == ThreadStatus.ACTIVE and thread.chapters_since_last_appearance >= 20:
                thread.status = ThreadStatus.PAUSED


class POVConsistencyChecker:
    """Check POV consistency across chapters"""

    def __init__(self):
        """Initialize the checker"""
        pass

    def check_pov_transitions(
        self,
        chapters: Dict[int, str]
    ) -> List[POVTransition]:
        """Check POV transitions between chapters"""
        transitions = []

        chapter_nums = sorted(chapters.keys())

        for i in range(len(chapter_nums) - 1):
            prev_num = chapter_nums[i]
            curr_num = chapter_nums[i + 1]

            # Extract POV from each chapter
            prev_pov, prev_type = self._extract_pov_info(chapters[prev_num])
            curr_pov, curr_type = self._extract_pov_info(chapters[curr_num])

            # Determine transition type
            if prev_pov != curr_pov:
                transition_type = self._determine_transition_type(
                    chapters[prev_num], chapters[curr_num]
                )

                # Calculate naturalness
                naturalness = self._calculate_transition_naturalness(
                    prev_pov, curr_pov, transition_type
                )

                # Check for bridge
                has_bridge = self._check_for_bridge(
                    chapters[prev_num], chapters[curr_num],
                    prev_pov, curr_pov
                )

                # Identify issues
                issues = self._identify_pov_issues(
                    prev_pov, curr_pov, transition_type, has_bridge
                )

                transition = POVTransition(
                    from_chapter=prev_num,
                    to_chapter=curr_num,
                    from_pov=prev_pov,
                    to_pov=curr_pov,
                    transition_type=transition_type,
                    naturalness=naturalness,
                    has_bridge=has_bridge,
                    issues=issues
                )

                transitions.append(transition)

        return transitions

    def _extract_pov_info(self, content: str) -> Tuple[str, POVType]:
        """Extract POV information from content"""
        # Count indicators
        first_person = content.count('我') + content.count('我的')
        third_person = content.count('他') + content.count('她') + content.count('他的') + content.count('她的')

        if first_person >= 3:
            return "first_person", POVType.FIRST_PERSON
        elif third_person >= 3:
            # Try to identify the character
            exclude = {'这个', '那个', '一个', '有人', '大家', '没有',
                      '此时', '这里', '那里', '什么', '怎么', '如何',
                      '他的', '她的', '它的', '我的', '我们的', '他们的'}
            characters = re.findall(r'([\u4e00-\u9fa5]{2,3})', content)
            characters = [c for c in characters if c not in exclude]
            if characters:
                from collections import Counter
                main_char = Counter(characters).most_common(1)[0][0]
                return main_char, POVType.THIRD_PERSON_LIMITED
            return "third_person", POVType.THIRD_PERSON_LIMITED
        else:
            return "unknown", POVType.THIRD_PERSON_OMNISCIENT

    def _determine_transition_type(
        self,
        prev_content: str,
        curr_content: str
    ) -> str:
        """Determine type of POV transition"""
        # Check for bridge phrases
        bridge_phrases = ['与此同时', '在另一边', '与此同时', '话说']
        has_bridge = any(phrase in curr_content for phrase in bridge_phrases)

        if has_bridge:
            return "gradual"

        # Check for scene change marker
        scene_markers = ['镜头一转', '与此同时', '话说', '而在']
        has_marker = any(marker in curr_content for marker in scene_markers)

        if has_marker:
            return "scene_change"

        # Check for time skip
        time_skips = ['几天后', '一段时间后', '后来']
        has_skip = any(skip in curr_content for skip in time_skips)

        if has_skip:
            return "time_skip"

        return "abrupt"

    def _calculate_transition_naturalness(
        self,
        prev_pov: str,
        curr_pov: str,
        transition_type: str
    ) -> float:
        """Calculate naturalness of POV transition (0-1)"""
        score = 0.5

        # Transition type bonuses
        type_scores = {
            "gradual": 0.4,
            "scene_change": 0.3,
            "time_skip": 0.2,
            "abrupt": -0.2
        }

        score += type_scores.get(transition_type, 0.0)

        # Same POV is natural
        if prev_pov == curr_pov:
            score += 0.3

        return max(0.0, min(1.0, score))

    def _check_for_bridge(
        self,
        prev_content: str,
        curr_content: str,
        prev_pov: str,
        curr_pov: str
    ) -> bool:
        """Check if there's a bridging element"""
        bridge_indicators = [
            '与此同时', '在另一边', '话说', '镜头一转',
            '而在', '此时', '而在远方'
        ]

        return any(indicator in curr_content for indicator in bridge_indicators)

    def _identify_pov_issues(
        self,
        prev_pov: str,
        curr_pov: str,
        transition_type: str,
        has_bridge: bool
    ) -> List[str]:
        """Identify POV-related issues"""
        issues = []

        if transition_type == "abrupt" and not has_bridge:
            issues.append(f"POV从{prev_pov}突兀转换到{curr_pov}，缺乏过渡")

        if prev_pov == curr_pov:
            issues.append(f"POV保持{prev_pov}，但可能需要变化")

        return issues


class NarrativeThreadManager:
    """Main narrative thread management system"""

    def __init__(self):
        """Initialize the manager"""
        self.extractor = NarrativeThreadExtractor()
        self.tracker = ThreadTracker()
        self.pov_checker = POVConsistencyChecker()

    def process_chapter(
        self,
        novel_id: str,
        chapter_content: str,
        chapter_num: int,
        thread_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process a chapter for narrative threads"""
        result = {
            'threads_detected': 0,
            'threads_updated': 0,
            'pov_transitions': 0,
            'stale_threads': []
        }

        # Extract thread segment
        if thread_id:
            segment = self.extractor.extract_thread_segment(
                chapter_content, chapter_num, thread_id
            )

            if segment:
                self.tracker.add_segment(segment)
                result['threads_updated'] = 1
        else:
            # Auto-detect thread based on POV character
            pov_char, _ = self.extractor._determine_pov(chapter_content)

            # Generate thread ID from POV character and chapter
            thread_id = f"{novel_id}_{pov_char}_ch{chapter_num}"

            # Create thread if new
            if thread_id not in self.tracker.threads:
                self.tracker.create_thread(
                    thread_id=thread_id,
                    thread_name=f"{pov_char}的故事线",
                    thread_type=ThreadType.MAIN,
                    main_character=pov_char,
                    first_chapter=chapter_num
                )
                result['threads_detected'] = 1

            # Add segment
            segment = self.extractor.extract_thread_segment(
                chapter_content, chapter_num, thread_id
            )

            if segment:
                self.tracker.add_segment(segment)
                result['threads_updated'] = 1

        # Update activity status
        self.tracker.update_activity_status(chapter_num)

        # Check for stale threads
        for thread_id, thread in self.tracker.threads.items():
            if thread.is_stale:
                result['stale_threads'].append(thread_id)

        return result

    def analyze_novel_structure(
        self,
        chapters: Dict[int, str],
        novel_id: str
    ) -> Dict[str, Any]:
        """Analyze overall narrative structure"""
        # Process all chapters
        for chapter_num, content in chapters.items():
            self.process_chapter(novel_id, content, chapter_num)

        # Check POV transitions
        pov_transitions = self.pov_checker.check_pov_transitions(chapters)

        # Generate report
        report = {
            'total_threads': len(self.tracker.threads),
            'threads': {},
            'pov_transitions': len(pov_transitions),
            'stale_threads': [],
            'structure_analysis': {}
        }

        # Thread details
        for thread_id, thread in self.tracker.threads.items():
            report['threads'][thread_id] = {
                'name': thread.thread_name,
                'type': thread.thread_type,
                'status': thread.status,
                'chapters': f"{thread.first_appeared}-{thread.last_appeared}",
                'segments': thread.total_segments,
                'is_stale': thread.is_stale
            }

            if thread.is_stale:
                report['stale_threads'].append(thread_id)

        # POV transition analysis
        abrupt_transitions = sum(1 for t in pov_transitions if t.transition_type == "abrupt")
        report['structure_analysis']['pov_quality'] = {
            'total_transitions': len(pov_transitions),
            'abrupt_transitions': abrupt_transitions,
            'avg_naturalness': sum(t.naturalness for t in pov_transitions) / len(pov_transitions) if pov_transitions else 0.5
        }

        return report
