"""
User Onboarding and Education System

This system provides interactive tutorials, intelligent hints,
and best practices guidance for new users.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc


class TutorialStep(str, Enum):
    """Tutorial step types"""
    WELCOME = "welcome"
    NOVEL_CREATION = "novel_creation"
    OUTLINE_GENERATION = "outline_generation"
    CHAPTER_GENERATION = "chapter_generation"
    EDITING = "editing"
    PUBLISHING = "publishing"
    ANALYTICS = "analytics"
    COLLABORATION = "collaboration"


class HintContext(str, Enum):
    """Context types for hints"""
    NOVEL_CREATE = "novel_create"
    OUTLINE_VIEW = "outline_view"
    CHAPTER_VIEW = "chapter_view"
    EDITOR = "editor"
    SETTINGS = "settings"
    DASHBOARD = "dashboard"


@dataclass
class TutorialProgress:
    """User tutorial progress"""
    user_id: int
    completed_steps: List[str] = field(default_factory=list)
    current_step: Optional[str] = None
    started_at: datetime = field(default_factory=datetime.utcnow)
    last_progress: datetime = field(default_factory=datetime.utcnow)
    is_completed: bool = False
    skip_reasons: List[str] = field(default_factory=list)


@dataclass
class Hint:
    """Contextual hint for user"""
    id: str
    context: HintContext
    title: str
    content: str
    action_type: str  # tooltip, modal, side_panel, inline
    priority: int  # 1-10, higher is more important
    dismissible: bool = True
    shown_count: int = 0
    max_shows: int = 3
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class BestPractice:
    """Best practice recommendation"""
    id: str
    category: str  # writing, technical, workflow, engagement
    title: str
    description: str
    do_list: List[str] = field(default_factory=list)
    dont_list: List[str] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    applicable_when: List[str] = field(default_factory=list)
    priority: int = 1  # 1-10
    created_at: datetime = field(default_factory=datetime.utcnow)


class InteractiveTutorial:
    """
    Interactive tutorial system

    Features:
    - Step-by-step guidance
    - Progress tracking
    - Skip functionality
    - Completion rewards
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_tutorial_steps(
        self,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """
        Get tutorial steps for user

        Args:
            user_id: User ID

        Returns:
            List of tutorial steps
        """
        steps = [
            {
                "step_id": TutorialStep.WELCOME,
                "title": "欢迎来到 InkSpire！",
                "description": "让我们带你了解如何创作你的第一部AI小说",
                "action": "view_welcome_video",
                "estimated_time": "2分钟",
                "optional": False
            },
            {
                "step_id": TutorialStep.NOVEL_CREATION,
                "title": "创建你的小说",
                "description": "输入你的创意，让AI帮你生成大纲",
                "action": "create_novel",
                "estimated_time": "5分钟",
                "optional": False
            },
            {
                "step_id": TutorialStep.OUTLINE_GENERATION,
                "title": "生成章节大纲",
                "description": "AI会根据你的创意生成详细章节规划",
                "action": "generate_outline",
                "estimated_time": "3分钟",
                "optional": False
            },
            {
                "step_id": TutorialStep.CHAPTER_GENERATION,
                "title": "生成章节内容",
                "description": "AI会根据大纲逐章生成内容",
                "action": "generate_chapter",
                "estimated_time": "每章2分钟",
                "optional": False
            },
            {
                "step_id": TutorialStep.EDITING,
                "title": "编辑和优化",
                "description": "使用编辑器调整内容，AI会给出建议",
                "action": "edit_chapter",
                "estimated_time": "灵活",
                "optional": True
            },
            {
                "step_id": TutorialStep.PUBLISHING,
                "title": "发布作品",
                "description": "一键发布到多个平台",
                "action": "publish_novel",
                "estimated_time": "5分钟",
                "optional": True
            },
            {
                "step_id": TutorialStep.ANALYTICS,
                "title": "查看数据分析",
                "description": "了解读者反馈和收益情况",
                "action": "view_analytics",
                "estimated_time": "持续",
                "optional": True
            },
            {
                "step_id": TutorialStep.COLLABORATION,
                "title": "协作功能",
                "description": "邀请其他人一起创作",
                "action": "invite_collaborators",
                "estimated_time": "灵活",
                "optional": True
            }
        ]

        return steps

    async def get_progress(
        self,
        user_id: int
    ) -> TutorialProgress:
        """
        Get user's tutorial progress

        Args:
            user_id: User ID

        Returns:
            Tutorial progress
        """
        # In production, query database
        # For now, return new progress
        return TutorialProgress(
            user_id=user_id,
            current_step=TutorialStep.WELCOME
        )

    async def mark_step_complete(
        self,
        user_id: int,
        step: TutorialStep
    ) -> bool:
        """
        Mark tutorial step as complete

        Args:
            user_id: User ID
            step: Completed step

        Returns:
            True if marked
        """
        # In production, update database
        return True

    async def skip_step(
        self,
        user_id: int,
        step: TutorialStep,
        reason: str
    ) -> bool:
        """
        Skip tutorial step

        Args:
            user_id: User ID
            step: Step to skip
            reason: Reason for skipping

        Returns:
            True if skipped
        """
        # In production, record skip
        return True


class IntelligentHintSystem:
    """
    Provide contextual hints to users

    Features:
    - Context-aware hints
    - Progressive disclosure
    - Learning from user behavior
    - Hint dismissal tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_hint_for_context(
        self,
        user_id: int,
        context: HintContext,
        user_state: Dict[str, Any]
    ) -> Optional[Hint]:
        """
        Get appropriate hint for context

        Args:
            user_id: User ID
            context: Current context
            user_state: User state and behavior

        Returns:
            Appropriate hint or None
        """
        # Define hints for each context
        hints = self._get_hints_for_context(context)

        # Filter based on user state
        filtered_hints = self._filter_hints_by_state(hints, user_state, user_id)

        # Return highest priority hint not dismissed
        if filtered_hints:
            return filtered_hints[0]

        return None

    def _get_hints_for_context(self, context: HintContext) -> List[Hint]:
        """Get hints for specific context"""
        all_hints = {
            HintContext.NOVEL_CREATE: [
                Hint(
                    id="hint_novel_1",
                    context=HintContext.NOVEL_CREATE,
                    title="💡 创意提示",
                    content="尝试从这三个角度构思：1.独特的世界观 2.有趣的人物设定 3.意想不到的情节",
                    action_type="tooltip",
                    priority=8,
                    dismissible=True,
                    max_shows=5
                ),
                Hint(
                    id="hint_novel_2",
                    context=HintContext.NOVEL_CREATE,
                    title="📚 热门题材",
                    content="热门题材包括：玄幻、仙侠、都市、言情、科幻、悬疑",
                    action_type="side_panel",
                    priority=6,
                    dismissible=True,
                    max_shows=3
                )
            ],
            HintContext.OUTLINE_VIEW: [
                Hint(
                    id="hint_outline_1",
                    context=HintContext.OUTLINE_VIEW,
                    title="📝 大纲优化",
                    content="点击大纲可以展开详细内容，支持拖拽调整章节顺序",
                    action_type="modal",
                    priority=7,
                    dismissible=True,
                    max_shows=3
                ),
                Hint(
                    id="hint_outline_2",
                    context=HintContext.OUTLINE_VIEW,
                    title="✨ 重新生成",
                    content="不满意？点击'重新生成'按钮可以生成不同版本的大纲",
                    action_type="inline",
                    priority=5,
                    dismissible=True,
                    max_shows=5
                )
            ],
            HintContext.CHAPTER_VIEW: [
                Hint(
                    id="hint_chapter_1",
                    context=HintContext.CHAPTER_VIEW,
                    title="⚡ 快捷操作",
                    content="使用 Ctrl+B 可以加粗选中的文字，Ctrl+I 斜体",
                    action_type="tooltip",
                    priority=4,
                    dismissible=True,
                    max_shows=5
                ),
                Hint(
                    id="hint_chapter_2",
                    context=HintContext.CHAPTER_VIEW,
                    title="🔄 AI续写",
                    content="将光标放在章节末尾，点击'AI续写'可以自动生成下一段",
                    action_type="inline",
                    priority=9,
                    dismissible=False,
                    max_shows=3
                ),
                Hint(
                    id="hint_chapter_3",
                    context=HintContext.CHAPTER_VIEW,
                    title="📊 查阅分析",
                    content="右侧面板显示章节分析，包括字数、阅读时间、质量评分",
                    action_type="side_panel",
                    priority=6,
                    dismissible=True,
                    max_shows=3
                )
            ],
            HintContext.EDITOR: [
                Hint(
                    id="hint_editor_1",
                    context=HintContext.EDITOR,
                    title="🎯 版本控制",
                    content="每次编辑都会自动保存，可以在历史记录中查看和恢复",
                    action_type="tooltip",
                    priority=7,
                    dismissible=True,
                    max_shows=3
                ),
                Hint(
                    id="hint_editor_2",
                    context=HintContext.EDITOR,
                    title="💬 协作编辑",
                    content="可以点击右上角的'共享'按钮邀请他人协作编辑",
                    action_type="modal",
                    priority=5,
                    dismissible=True,
                    max_shows=3
                )
            ],
            HintContext.DASHBOARD: [
                Hint(
                    id="hint_dashboard_1",
                    context=HintContext.DASHBOARD,
                    title="📈 数据分析",
                    content="点击各作品卡片可以查看详细数据和趋势图",
                    action_type="tooltip",
                    priority=6,
                    dismissible=True,
                    max_shows=2
                ),
                Hint(
                    id="hint_dashboard_2",
                    context=HintContext.DASHBOARD,
                    title="🎯 快速操作",
                    content="作品卡片右上角有快捷菜单：继续写作、查看分析、发布",
                    action_type="inline",
                    priority=5,
                    dismissible=True,
                    max_shows=3
                )
            ]
        }

        return all_hints.get(context, [])

    def _filter_hints_by_state(
        self,
        hints: List[Hint],
        user_state: Dict[str, Any],
        user_id: int
    ) -> List[Hint]:
        """Filter hints based on user state and behavior"""
        filtered = []

        for hint in hints:
            # Check if hint should be shown
            if hint.shown_count >= hint.max_shows:
                continue

            # Check if hint is relevant to user's current state
            if self._is_hint_relevant(hint, user_state):
                filtered.append(hint)

        # Sort by priority
        filtered.sort(key=lambda h: h.priority, reverse=True)

        return filtered

    def _is_hint_relevant(
        self,
        hint: Hint,
        user_state: Dict[str, Any]
    ) -> bool:
        """Check if hint is relevant to user's current state"""
        # Simple heuristic-based relevance check
        # In production, use more sophisticated logic

        # Example: Don't show collaboration hint if user is alone
        if hint.id == "hint_editor_2" and user_state.get("is_free_tier", False):
            return False

        return True


class BestPracticesEngine:
    """
    Provide best practices recommendations

    Features:
    - Writing best practices
    - Technical best practices
    - Workflow optimization
    - Reader engagement tips
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_best_practices(
        self,
        category: str,
        user_context: Dict[str, Any]
    ) -> List[BestPractice]:
        """
        Get best practices for category

        Args:
            category: Practice category
            user_context: User context

        Returns:
            List of best practices
        """
        practices = self._get_practices_by_category(category)

        # Filter by applicability
        filtered = [
            p for p in practices
            if self._is_practice_applicable(p, user_context)
        ]

        # Sort by priority
        filtered.sort(key=lambda p: p.priority, reverse=True)

        return filtered[:5]  # Top 5

    def _get_practices_by_category(self, category: str) -> List[BestPractice]:
        """Get practices by category"""
        all_practices = {
            "writing": [
                BestPractice(
                    id="practice_write_1",
                    category="writing",
                    title="展示而非讲述",
                    description="通过场景和对话展现情节，而不是直接告诉读者",
                    do_list=[
                        "使用具体细节而非抽象描述",
                        "通过人物动作和对话表现情绪",
                        "让读者通过线索自己得出结论"
                    ],
                    dont_list=[
                        "直接说'他很生气'",
                        "用大量形容词堆砌",
                        "作者跳出来说教"
                    ],
                    examples=["不要说'他很生气'，写'他摔门而去'"],
                    applicable_when=["novel_created", "chapter_editing"],
                    priority=9
                ),
                BestPractice(
                    id="practice_write_2",
                    category="writing",
                    title="节奏变化",
                    description="混合快慢节奏，保持读者兴趣",
                    do_list=[
                        "在紧张场景后加入反思时刻",
                        "用短句加快节奏，长句放慢节奏",
                        "每3-5章设置一个高潮"
                    ],
                    dont_list=[
                        "全程快节奏导致读者疲劳",
                        "全程慢节奏失去吸引力"
                    ],
                    examples=["战斗场面用短句，情感描写用长句"],
                    applicable_when=["chapter_editing"],
                    priority=8
                ),
                BestPractice(
                    id="practice_write_3",
                    category="writing",
                    title="人物声音",
                    description="每个人物应该有独特的说话方式",
                    do_list=[
                        "为每个人物设定语言习惯",
                        "保持角色声音一致性",
                        "通过用词和句式体现性格"
                    ],
                    dont_list=[
                        "所有人物说话都一样",
                        "人物性格前后矛盾"
                    ],
                    examples=["教授用学术语言，少年用口语"],
                    applicable_when=["novel_created", "character_introduced"],
                    priority=9
                )
            ],
            "technical": [
                BestPractice(
                    id="practice_tech_1",
                    category="technical",
                    title="定期保存",
                    description="养成随时保存的习惯，避免丢失工作",
                    do_list=[
                        "每写一段就点击保存",
                        "利用自动保存功能",
                        "重要里程碑创建版本"
                    ],
                    dont_list=[
                        "写了很多再保存导致丢失",
                        "依赖浏览器自动保存"
                    ],
                    examples=["完成每个章节后点击'保存'按钮"],
                    applicable_when=["always"],
                    priority=10
                ),
                BestPractice(
                    id="practice_tech_2",
                    category="technical",
                    title="大纲先行",
                    description="先写大纲再写正文，保持故事连贯",
                    do_list=[
                        "使用AI生成大纲作为起点",
                        "根据实际写作调整大纲",
                        "定期回顾大纲确保一致性"
                    ],
                    dont_list=[
                        "没有大纲随意创作导致后期混乱",
                        "完全偏离原始设定"
                    ],
                    examples=["在'大纲'标签页查看整体规划"],
                    applicable_when=["novel_created"],
                    priority=9
                )
            ],
            "workflow": [
                BestPractice(
                    id="practice_workflow_1",
                    category="workflow",
                    title="持续更新",
                    description="保持规律更新，培养读者习惯",
                    do_list=[
                        "设定固定更新时间（如每日8am）",
                        "提前储备几章存稿",
                        "如需请假提前通知读者"
                    ],
                    dont_list=[
                        "更新不规律导致读者流失",
                        "长期断更"
                    ],
                    examples=["中国网文：每日更新；日本轻小说：每月一卷"],
                    applicable_when=["publishing"],
                    priority=9
                ),
                BestPractice(
                    id="practice_workflow_2",
                    category="workflow",
                    title="读者互动",
                    description="积极回复评论，建立读者社群",
                    do_list=[
                        "回复每条评论",
                        "在章节末尾添加互动问题",
                        "根据读者反馈调整情节"
                    ],
                    dont_list=[
                        "忽视读者评论",
                        "对所有批评反应过度"
                    ],
                    examples=["章节末尾：'你觉得XX怎么样？'"],
                    applicable_when=["chapter_published"],
                    priority=7
                )
            ],
            "engagement": [
                BestPractice(
                    id="practice_engage_1",
                    category="engagement",
                    title="开篇黄金三章",
                    description="前三章最重要，决定读者是否继续",
                    do_list=[
                        "前三章必须精彩",
                        "快速建立人物和世界观",
                        "设置悬念吸引继续阅读"
                    ],
                    dont_list=[
                        "前三章平淡无奇",
                        "世界观介绍过于冗长"
                    ],
                    examples=["第一章就进入冲突，不做过长背景介绍"],
                    applicable_when=["first_chapters"],
                    priority=10
                ),
                BestPractice(
                    id="practice_engage_2",
                    category="engagement",
                    title="章节长度",
                    description="章节长度适中，符合平台习惯",
                    do_list=[
                        "中国网文：2000-3000字",
                        "日本轻小说：10000-15000字/卷",
                        "西方网文：3000-5000字"
                    ],
                    dont_list=[
                        "章节过长或过短不符合读者预期"
                    ],
                    examples=["根据目标市场调整章节长度"],
                    applicable_when=["chapter_generation"],
                    priority=8
                )
            ]
        }

        return all_practices.get(category, [])

    def _is_practice_applicable(
        self,
        practice: BestPractice,
        user_context: Dict[str, Any]
    ) -> bool:
        """Check if practice is applicable to user context"""
        # Check if practice applies to current situation
        applicable_conditions = practice.applicable_when

        for condition in applicable_conditions:
            if condition == "always":
                return True
            elif condition == "novel_created" and user_context.get("has_novel"):
                return True
            elif condition == "chapter_editing" and user_context.get("editing_chapter"):
                return True
            elif condition == "publishing" and user_context.get("publishing"):
                return True
            elif condition == "first_chapters" and user_context.get("chapter_count", 0) <= 3:
                return True
            elif condition == "chapter_generation" and user_context.get("generating_chapter"):
                return True

        return False


class OnboardingChecker:
    """
    Check if user needs onboarding

    Features:
    - User state analysis
    - Onboarding completion detection
    - Skill gap identification
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def needs_onboarding(
        self,
        user_id: int
    ) -> bool:
        """
        Check if user needs onboarding

        Args:
            user_id: User ID

        Returns:
            True if onboarding needed
        """
        # Check if user has completed any tutorial
        # In production, query database

        # Simple heuristic: new users need onboarding
        # Users with novels or activity don't need onboarding
        return True  # For now, always suggest onboarding

    async def get_skill_gaps(
        self,
        user_id: int,
        user_activity: Dict[str, Any]
    ) -> List[str]:
        """
        Identify skill gaps

        Args:
            user_id: User ID
            user_activity: User activity data

        Returns:
            List of skill gaps
        """
        gaps = []

        # Check if user has created novels
        if not user_activity.get("has_novel"):
            gaps.append("novel_creation")

        # Check if user has generated chapters
        if not user_activity.get("has_chapters"):
            gaps.append("chapter_generation")

        # Check if user has published
        if not user_activity.get("has_published"):
            gaps.append("publishing")

        # Check if user has used advanced features
        if not user_activity.get("used_collaboration"):
            gaps.append("collaboration")

        return gaps


class UserEducationSystem:
    """
    Main user education system

    Features:
    - Tutorial orchestration
    - Hint delivery
    - Best practices recommendation
    - Progress tracking
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.tutorial = InteractiveTutorial(db)
        self.hints = IntelligentHintSystem(db)
        self.practices = BestPracticesEngine(db)
        self.checker = OnboardingChecker(db)

    async def get_onboarding_content(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get onboarding content for user

        Args:
            user_id: User ID

        Returns:
            Onboarding content
        """
        # Check if onboarding needed
        needs_onboarding = await self.checker.needs_onboarding(user_id)

        if not needs_onboarding:
            return {
                "needs_onboarding": False,
                "message": "你已经掌握了基础操作"
            }

        # Get tutorial steps
        steps = await self.tutorial.get_tutorial_steps(user_id)

        # Get progress
        progress = await self.tutorial.get_progress(user_id)

        return {
            "needs_onboarding": True,
            "steps": steps,
            "progress": progress,
            "completion_percentage": len(progress.completed_steps) / len(steps) * 100 if steps else 0
        }

    async def get_contextual_hint(
        self,
        user_id: int,
        context: HintContext,
        user_state: Dict[str, Any]
    ) -> Optional[Hint]:
        """
        Get contextual hint for user

        Args:
            user_id: User ID
            context: Current context
            user_state: User state

        Returns:
            Appropriate hint or None
        """
        return await self.hints.get_hint_for_context(
            user_id, context, user_state
        )

    async def get_best_practices(
        self,
        user_id: int,
        context: Dict[str, Any]
    ) -> Dict[str, List[BestPractice]]:
        """
        Get relevant best practices

        Args:
            user_id: User ID
            context: Current context

        Returns:
            Best practices by category
        """
        practices = {}

        # Get practices for different categories
        categories = ["writing", "technical", "workflow", "engagement"]

        for category in categories:
            category_practices = await self.practices.get_best_practices(
                category, context
            )
            practices[category] = category_practices

        return practices

    async def dismiss_hint(
        self,
        user_id: int,
        hint_id: str
    ) -> bool:
        """
        Dismiss a hint

        Args:
            user_id: User ID
            hint_id: Hint ID

        Returns:
            True if dismissed
        """
        # In production, record dismissal
        return True

    async def complete_tutorial_step(
        self,
        user_id: int,
        step: TutorialStep
    ) -> bool:
        """
        Mark tutorial step as complete

        Args:
            user_id: User ID
            step: Completed step

        Returns:
            True if marked
        """
        return await self.tutorial.mark_step_complete(user_id, step)

    async def get_user_progress_summary(
        self,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Get comprehensive user progress summary

        Args:
            user_id: User ID

        Returns:
            Progress summary
        """
        # Get tutorial progress
        progress = await self.tutorial.get_progress(user_id)

        # Get skill gaps
        # In production, analyze user activity
        skill_gaps = await self.checker.get_skill_gaps(
            user_id, {}
        )

        return {
            "tutorial_progress": {
                "completed_steps": progress.completed_steps,
                "current_step": progress.current_step,
                "is_completed": progress.is_completed,
                "completion_percentage": len(progress.completed_steps) / 8 * 100  # 8 total steps
            },
            "skill_gaps": skill_gaps,
            "recommendations": []
        }
