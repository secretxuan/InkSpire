"""
Genre-Specific Prompt Engine System

This module provides genre-specific prompts, writing styles, and characteristics
to improve novel generation quality for different genres.

Key features:
- Genre-specific writing styles and tropes
- Customized prompts based on genre characteristics
- Pacing and structure guidelines
- Character archetypes per genre
- Thematic elements and motifs

Round 177: 题材特定提示词系统
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class Genre(str, Enum):
    """Novel genres"""
    XIANXIA = "xianxia"  # 仙侠 - Immortal heroes
    FANTASY = "fantasy"  # 奇幻 - Fantasy
    URBAN = "urban"  # 都市 - Urban/Modern
    SCIFI = "scifi"  # 科幻 - Science Fiction
    ROMANCE = "romance"  # 言情 - Romance
    MYSTERY = "mystery"  # 悬疑 - Mystery/Thriller
    HORROR = "horror"  # 恐怖 - Horror
    HISTORICAL = "historical"  # 历史 - Historical
    WUXIA = "wuxia"  # 武侠 - Martial Arts
    LITRPG = "litrpg"  # 游戏 - LitRPG/Gaming


@dataclass
class GenreCharacteristics:
    """Characteristics of a genre"""
    name: str
    display_name: str
    description: str

    # Writing style
    narrative_voice: str  # First-person, third-person, etc.
    pacing: str  # Fast, medium, slow
    tone: str  # Serious, lighthearted, dark, etc.

    # Content focus
    key_elements: List[str] = field(default_factory=list)
    common_tropes: List[str] = field(default_factory=list)
    avoid_elements: List[str] = field(default_factory=list)

    # Structure
    typical_chapter_length: int = 3000  # Target words per chapter
    outline_density: str = "detailed"  # detailed, moderate, minimal

    # Character
    protagonist_archetypes: List[str] = field(default_factory=list)
    antagonist_types: List[str] = field(default_factory=list)

    # Themes
    core_themes: List[str] = field(default_factory=list)
    motivational_drivers: List[str] = field(default_factory=list)


@dataclass
class GenrePrompt:
    """Genre-specific prompt for generation"""
    genre: Genre
    system_prompt: str
    outline_prompt: str
    chapter_prompt: str
    character_prompt: str
    dialogue_prompt: str
    action_prompt: str
    description_prompt: str

    # Style guidelines
    style_guidelines: List[str] = field(default_factory=list)
    quality_checklist: List[str] = field(default_factory=list)


class GenrePromptEngine:
    """
    Engine for generating genre-specific prompts

    Provides customized prompts and guidelines based on novel genre
    to improve generation quality and authenticity.
    """

    def __init__(self):
        """Initialize GenrePromptEngine"""
        self.genre_characteristics = self._initialize_genre_characteristics()
        self.genre_prompts = self._initialize_genre_prompts()

    def _initialize_genre_characteristics(self) -> Dict[Genre, GenreCharacteristics]:
        """Initialize genre characteristics database"""
        return {
            Genre.XIANXIA: GenreCharacteristics(
                name="xianxia",
                display_name="仙侠",
                description="修真长生、逆天改命、天地大道",
                narrative_voice="第三人称",
                pacing="中速",
                tone="宏大、超然、哲理",
                key_elements=[
                    "修炼体系", "修真", "炼气", "筑基", "金丹", "元婴",
                    "境界突破", "天劫", "灵气", "法宝",
                    "宗门", "秘境", "上古传承", "道心", "飞升"
                ],
                common_tropes=[
                    "废柴逆袭", "夺舍重生", "跳崖奇遇", "秘境获得传承",
                    "退婚流", "宗门大比", "天劫考验", "飞升", "筑基成功"
                ],
                avoid_elements=[
                    "过度现代科技", "无逻辑战力崩坏", "频繁降智"
                ],
                typical_chapter_length=3000,
                outline_density="detailed",
                protagonist_archetypes=[
                    "坚毅不屈的修真者", "重生大能", "逆天改命的废材",
                    "天道主角"
                ],
                antagonist_types=[
                    "宗门败类", "魔道巨擘", "傲慢的天才",
                    "上古邪物"
                ],
                core_themes=[
                    "逆天而行", "长生久视", "因果轮回", "道法自然",
                    "弱肉强食", "守护之道"
                ],
                motivational_drivers=[
                    "追求长生", "守护亲友", "突破极限", "复仇雪恨",
                    "探寻大道"
                ]
            ),

            Genre.FANTASY: GenreCharacteristics(
                name="fantasy",
                display_name="奇幻",
                description="魔法世界、异能冒险、史诗传说",
                narrative_voice="第三人称",
                pacing="多变",
                tone="惊奇、冒险、史诗",
                key_elements=[
                    "魔法体系", "种族", "神祇", "预言", "地下城",
                    "龙", "精灵", "矮人", "魔兽"
                ],
                common_tropes=[
                    "被选中的孩子", "勇者斗恶龙", "学院成长",
                    "组队冒险", "魔王复活", "神器收集"
                ],
                avoid_elements=[
                    "魔法体系混乱", "战力无逻辑", "种族刻板印象"
                ],
                typical_chapter_length=3500,
                outline_density="detailed",
                protagonist_archetypes=[
                    "天选勇者", "魔法天才", "异世界穿越者",
                    "小人物成长"
                ],
                antagonist_types=[
                    "魔王", "邪恶巫师", "堕落神祇",
                    "背叛的同伴"
                ],
                core_themes=[
                    "勇气与友谊", "善与恶", "成长与责任",
                    "牺牲与救赎"
                ],
                motivational_drivers=[
                    "拯救世界", "保护同伴", "追寻真相",
                    "变强"
                ]
            ),

            Genre.URBAN: GenreCharacteristics(
                name="urban",
                display_name="都市",
                description="现代都市、职场生活、现实情感",
                narrative_voice="第一/第三人称",
                pacing="快节奏",
                tone="现实、接地气、情感细腻",
                key_elements=[
                    "职场", "情感", "家庭", "社交", "都市生活",
                    "事业发展", "人际关系", "现代科技"
                ],
                common_tropes=[
                    "职场升迁", "情感纠葛", "都市逆袭",
                    "豪门恩怨", "创业成功", "相亲恋爱"
                ],
                avoid_elements=[
                    "过度悬浮", "脱离现实", "逻辑硬伤"
                ],
                typical_chapter_length=2500,
                outline_density="moderate",
                protagonist_archetypes=[
                    "都市白领", "创业者", "职场新人",
                    "富二代"
                ],
                antagonist_types=[
                    "职场对手", "前男/女友", "商业竞争对手",
                    "家庭反对者"
                ],
                core_themes=[
                    "梦想与现实", "爱情与面包", "成长与选择",
                    "家庭责任"
                ],
                motivational_drivers=[
                    "事业成功", "寻找真爱", "实现自我价值",
                    "改善生活"
                ]
            ),

            Genre.SCIFI: GenreCharacteristics(
                name="scifi",
                display_name="科幻",
                description="未来科技、太空探索、人工智能",
                narrative_voice="第三人称",
                pacing="多变",
                tone="理性、思辨、未来感",
                key_elements=[
                    "高科技", "太空旅行", "AI", "基因工程",
                    "虚拟现实", "时间旅行", "外星文明"
                ],
                common_tropes=[
                    "AI觉醒", "太空歌剧", "赛博朋克",
                    "末世废土", "时间循环", "平行宇宙"
                ],
                avoid_elements=[
                    "科技设定不严谨", "硬科学错误",
                    "概念模糊"
                ],
                typical_chapter_length=3000,
                outline_density="detailed",
                protagonist_archetypes=[
                    "科学家", "太空船长", "AI研究员",
                    "时间旅行者"
                ],
                antagonist_types=[
                    "失控AI", "外星入侵者", "邪恶公司",
                    "时间罪犯"
                ],
                core_themes=[
                    "科技与人性", "探索未知", "文明进化",
                    "存在意义"
                ],
                motivational_drivers=[
                    "探索未知", "拯救人类", "科学突破",
                    "生存"
                ]
            ),

            Genre.ROMANCE: GenreCharacteristics(
                name="romance",
                display_name="言情",
                description="情感纠葛、恋爱成长、甜蜜日常",
                narrative_voice="第一人称为主",
                pacing="情感线主导",
                tone="温馨、感人、细腻",
                key_elements=[
                    "情感发展", "人物关系", "心理描写",
                    "互动细节", "氛围营造"
                ],
                common_tropes=[
                    "欢喜冤家", "青梅竹马", "一见钟情",
                    "暗恋成真", "破镜重圆", "先婚后爱"
                ],
                avoid_elements=[
                    "感情线生硬", "人物OOC", "过度虐心"
                ],
                typical_chapter_length=2000,
                outline_density="moderate",
                protagonist_archetypes=[
                    "独立女主", "温柔男主", "傲娇角色",
                    "忠犬型"
                ],
                antagonist_types=[
                    "绿茶情敌", "反对恋情的长辈",
                    "前任"
                ],
                core_themes=[
                    "真爱", "成长", "理解与包容",
                    "自我实现"
                ],
                motivational_drivers=[
                    "追求真爱", "自我成长", "获得幸福",
                    "守护爱情"
                ]
            ),

            Genre.MYSTERY: GenreCharacteristics(
                name="mystery",
                display_name="悬疑",
                description="推理破案、阴谋揭秘、心理博弈",
                narrative_voice="第一/第三人称",
                pacing="层层递进",
                tone="紧张、烧脑、压抑",
                key_elements=[
                    "谜题", "线索", "推理", "反转", "悬念",
                    "心理博弈", "阴谋"
                ],
                common_tropes=[
                    "密室杀人", "连环案件", "身份互换",
                    "记忆碎片", "不可靠叙述者", "幕后黑手"
                ],
                avoid_elements=[
                    "逻辑漏洞", "机械降神", "线索缺失"
                ],
                typical_chapter_length=2800,
                outline_density="detailed",
                protagonist_archetypes=[
                    "侦探", "法医", "心理学家",
                    "普通人卷入"
                ],
                antagonist_types=[
                    "高智商罪犯", "连环杀手", "幕后黑手",
                    "隐藏的内鬼"
                ],
                core_themes=[
                    "真相与正义", "人性复杂", "善恶边界",
                    "复仇与救赎"
                ],
                motivational_drivers=[
                    "寻找真相", "洗清冤屈", "阻止犯罪",
                    "复仇"
                ]
            ),

            Genre.HORROR: GenreCharacteristics(
                name="horror",
                display_name="恐怖",
                description="惊悚悬疑、超自然、心理恐惧",
                narrative_voice="第一人称增强代入感",
                pacing="营造紧张感",
                tone="压抑、恐惧、惊悚",
                key_elements=[
                    "恐怖氛围", "超自然现象", "心理恐惧",
                    "悬疑感", "惊吓点"
                ],
                common_tropes=[
                    "鬼怪", "诅咒", " haunted house", "连环杀手",
                    "心理崩溃", "无法逃脱"
                ],
                avoid_elements=[
                    "廉价惊吓", "逻辑硬伤", "过度血腥"
                ],
                typical_chapter_length=2500,
                outline_density="moderate",
                protagonist_archetypes=[
                    "普通受害者", "灵异体质者", "调查员",
                    "幸存者"
                ],
                antagonist_types=[
                    "怨灵", "诅咒之物", "连环杀手",
                    "邪教徒"
                ],
                core_themes=[
                    "恐惧", "生存", "人性在极端环境下",
                    "因果报应"
                ],
                motivational_drivers=[
                    "生存", "逃离", "解开诅咒",
                    "复仇"
                ]
            ),

            Genre.HISTORICAL: GenreCharacteristics(
                name="historical",
                display_name="历史",
                description="历史背景、古代权谋、传统文化",
                narrative_voice="第三人称",
                pacing="稳重",
                tone="厚重、典雅、历史感",
                key_elements=[
                    "历史背景", "权谋", "传统文化",
                    "古代礼仪", "时代风貌"
                ],
                common_tropes=[
                    "宫廷斗争", "战场谋略", "文人风骨",
                    "商贾兴衰", "江湖传奇"
                ],
                avoid_elements=[
                    "历史错误", "时代违和", "现代化用语"
                ],
                typical_chapter_length=3200,
                outline_density="detailed",
                protagonist_archetypes=[
                    "帝王将相", "文人雅士", "江湖侠客",
                    "商贾巨富"
                ],
                antagonist_types=[
                    "政敌", "敌国", "反贼", "奸臣"
                ],
                core_themes=[
                    "家国天下", "忠义", "权谋", "文化传承"
                ],
                motivational_drivers=[
                    "保家卫国", "建功立业", "守护文化",
                    "平反冤案"
                ]
            ),

            Genre.WUXIA: GenreCharacteristics(
                name="wuxia",
                display_name="武侠",
                description="江湖恩怨、武功秘籍、侠义精神",
                narrative_voice="第三人称",
                pacing="利落有力",
                tone="豪迈、侠义、江湖气",
                key_elements=[
                    "武功", "门派", "江湖", "侠义", "恩怨情仇",
                    "秘籍", "兵器"
                ],
                common_tropes=[
                    "寻仇", "护镖", "夺宝", "比武大会",
                    "师门恩怨", "退隐江湖"
                ],
                avoid_elements=[
                    "武功体系混乱", "侠义精神缺失",
                    "过度血腥"
                ],
                typical_chapter_length=2800,
                outline_density="moderate",
                protagonist_archetypes=[
                    "侠客", "少侠", "隐世高手",
                    "复仇者"
                ],
                antagonist_types=[
                    "邪派高手", "魔教", "贪官污吏",
                    "背叛者"
                ],
                core_themes=[
                    "侠义", "恩怨", "情义", "江湖道义"
                ],
                motivational_drivers=[
                    "报仇", "行侠仗义", "守护武林",
                    "称霸江湖"
                ]
            ),

            Genre.LITRPG: GenreCharacteristics(
                name="litrpg",
                display_name="游戏",
                description="虚拟游戏、系统面板、数据化战斗",
                narrative_voice="第一/第三人称",
                pacing="快速升级",
                tone="游戏化、数值化、爽文向",
                key_elements=[
                    "系统", "等级", "技能", "装备", "副本",
                    "BOSS战", "属性面板"
                ],
                common_tropes=[
                    "满级重练", "隐藏职业", "欧皇",
                    "无敌开局", "刷怪升级", "游戏bug"
                ],
                avoid_elements=[
                    "数据混乱", "游戏设定崩坏",
                    "无脑爽文"
                ],
                typical_chapter_length=2500,
                outline_density="minimal",
                protagonist_archetypes=[
                    "高端玩家", "重练大佬", "运气王",
                    "氪金玩家"
                ],
                antagonist_types=[
                    "敌对玩家", "BOSS", "游戏公司",
                    "外挂者"
                ],
                core_themes=[
                    "游戏乐趣", "竞技", "团队合作",
                    "成长升级"
                ],
                motivational_drivers=[
                    "成为最强", "通关游戏", "获得神装",
                    "击败对手"
                ]
            )
        }

    def _initialize_genre_prompts(self) -> Dict[Genre, GenrePrompt]:
        """Initialize genre-specific prompts"""
        prompts = {}

        for genre, characteristics in self.genre_characteristics.items():
            prompts[genre] = self._create_genre_prompt(genre, characteristics)

        return prompts

    def _create_genre_prompt(self, genre: Genre, chars: GenreCharacteristics) -> GenrePrompt:
        """Create prompts for a specific genre"""
        # System prompt
        system_prompt = f"""你是一位专业的{chars.display_name}小说作家，擅长创作{chars.description}类作品。

写作风格：
- 叙事视角：{chars.narrative_voice}
- 节奏把控：{chars.pacing}
- 基调氛围：{chars.tone}

核心元素：{', '.join(chars.key_elements[:5])}

主题：{', '.join(chars.core_themes[:3])}

请确保作品符合{chars.display_name}类型的特点，注重{chars.key_elements[0]}和{chars.key_elements[1]}的描写。"""

        # Outline prompt
        outline_prompt = f"""请为这部{chars.display_name}小说创作详细大纲。

要求：
1. 大纲要体现{chars.display_name}的特点：{chars.description}
2. 每章{chars.typical_chapter_length}字左右
3. 融入核心元素：{', '.join(chars.key_elements[:4])}
4. 体现主题：{chars.core_themes[0]}
5. 角色成长符合{chars.protagonist_archetypes[0]}的设定

常见套路可以借鉴：{chars.common_tropes[0]}、{chars.common_tropes[1]}
避免：{chars.avoid_elements[0]}

请创作章节大纲，每章包含：章节标题、主要情节、角色发展、伏笔设置。"""

        # Chapter prompt
        chapter_prompt = f"""请根据大纲创作第{{chapter_number}}章节内容。

{chars.display_name}写作要点：
- 风格：{chars.tone}
- 节奏：{chars.pacing}
- 本章节字数：约{{target_word_count}}字

本章要求：
1. 推进情节发展
2. 突出{chars.key_elements[0]}
3. 展现{chars.protagonist_archetypes[0]}的特质
4. 体现{chars.core_themes[0]}的主题
5. 适当使用{chars.display_name}的常用元素

注意：
- 描写要生动形象
- 对话要符合角色性格
- 节奏要{chars.pacing}
- 避免出现{chars.avoid_elements[0]}"""

        # Character prompt
        character_prompt = f"""请创建{chars.display_name}小说角色。

角色类型：{{role_type}}
要求：
- 符合{chars.protagonist_archetypes[0]}的设定（或根据角色类型调整）
- 体现{chars.display_name}世界观的特点
- 拥有明确的动机：{chars.motivational_drivers[0]}
- 性格要与{chars.core_themes[0]}主题相符
- 背景、能力、关系网要详细设定

角色要素：姓名、年龄、外貌、性格、背景、能力、动机、人际关系。"""

        # Dialogue prompt
        dialogue_prompt = f"""请创作{chars.display_name}风格的角色对话。

场景：{{scene_description}}
参与角色：{{characters}}
对话要求：
- 符合{chars.display_name}的语言风格
- 体现{chars.tone}的基调
- 推进情节发展
- 展现角色性格
- 融入{chars.key_elements[0]}相关内容

对话要生动自然，符合角色身份和关系。"""

        # Action prompt
        action_prompt = f"""请描写{chars.display_name}风格的动作/战斗场景。

场景：{{scene_description}}
要求：
- 符合{chars.display_name}的特点
- 突出{chars.key_elements[0]}
- 动作描写要{chars.pacing}有力
- 体现{chars.core_themes[0]}
- 节奏{chars.pacing}

{chars.display_name}动作描写要点：
- 注重动作细节和技巧
- 突出能力或实力的展现
- 营造紧张感或震撼感"""

        # Description prompt
        description_prompt = f"""请描写{chars.display_name}风格的环境/物品。

对象：{{target}}
要求：
- 符合{chars.display_name}世界观
- 体现{chars.tone}的氛围
- 突出{chars.key_elements[0]}的特点
- 描写要生动形象，有画面感
- 融入{chars.core_themes[0]}的元素

{chars.display_name}描写风格：
- 注重感官体验
- 营造氛围
- 突出特色"""

        # Style guidelines
        style_guidelines = [
            f"采用{chars.narrative_voice}叙事",
            f"保持{chars.tone}的基调",
            f"节奏{chars.pacing}",
            f"突出{chars.key_elements[0]}的描写",
            f"体现{chars.core_themes[0]}主题",
            f"避免{chars.avoid_elements[0]}"
        ]

        # Quality checklist
        quality_checklist = [
            f"是否符合{chars.display_name}类型特点",
            f"是否体现{chars.key_elements[0]}",
            f"角色是否符合{chars.protagonist_archetypes[0]}设定",
            f"主题是否围绕{chars.core_themes[0]}",
            f"节奏是否{chars.pacing}",
            f"是否避免了{chars.avoid_elements[0]}",
            "情节是否逻辑自洽",
            "描写是否生动形象"
        ]

        return GenrePrompt(
            genre=genre,
            system_prompt=system_prompt,
            outline_prompt=outline_prompt,
            chapter_prompt=chapter_prompt,
            character_prompt=character_prompt,
            dialogue_prompt=dialogue_prompt,
            action_prompt=action_prompt,
            description_prompt=description_prompt,
            style_guidelines=style_guidelines,
            quality_checklist=quality_checklist
        )

    def get_genre_characteristics(self, genre: Genre) -> Optional[GenreCharacteristics]:
        """
        Get characteristics for a specific genre

        Args:
            genre: Genre enum

        Returns:
            GenreCharacteristics or None if genre not found
        """
        return self.genre_characteristics.get(genre)

    def get_genre_prompt(self, genre: Genre) -> Optional[GenrePrompt]:
        """
        Get prompts for a specific genre

        Args:
            genre: Genre enum

        Returns:
            GenrePrompt or None if genre not found
        """
        return self.genre_prompts.get(genre)

    def get_system_prompt(self, genre: Genre) -> str:
        """
        Get system prompt for a genre

        Args:
            genre: Genre enum

        Returns:
            System prompt string
        """
        prompt = self.get_genre_prompt(genre)
        return prompt.system_prompt if prompt else "你是一位专业小说作家。"

    def get_outline_prompt(self, genre: Genre) -> str:
        """Get outline generation prompt for a genre"""
        prompt = self.get_genre_prompt(genre)
        return prompt.outline_prompt if prompt else "请创作小说大纲。"

    def get_chapter_prompt(self, genre: Genre) -> str:
        """Get chapter generation prompt for a genre"""
        prompt = self.get_genre_prompt(genre)
        return prompt.chapter_prompt if prompt else "请创作章节内容。"

    def get_character_prompt(self, genre: Genre, role_type: str) -> str:
        """
        Get character creation prompt for a genre

        Args:
            genre: Genre enum
            role_type: Type of role (protagonist, antagonist, supporting, etc.)

        Returns:
            Character creation prompt string
        """
        prompt = self.get_genre_prompt(genre)
        if prompt:
            return prompt.character_prompt.replace("{role_type}", role_type)
        return f"请创建{role_type}角色。"

    def get_dialogue_prompt(self, genre: Genre, scene_description: str, characters: str) -> str:
        """Get dialogue generation prompt for a genre"""
        prompt = self.get_genre_prompt(genre)
        if prompt:
            return (prompt.dialogue_prompt
                    .replace("{scene_description}", scene_description)
                    .replace("{characters}", characters))
        return f"请创作对话：{scene_description}，角色：{characters}"

    def get_action_prompt(self, genre: Genre, scene_description: str) -> str:
        """Get action scene prompt for a genre"""
        prompt = self.get_genre_prompt(genre)
        if prompt:
            return prompt.action_prompt.replace("{scene_description}", scene_description)
        return f"请描写动作场景：{scene_description}"

    def get_description_prompt(self, genre: Genre, target: str) -> str:
        """Get description prompt for a genre"""
        prompt = self.get_genre_prompt(genre)
        if prompt:
            return prompt.description_prompt.replace("{target}", target)
        return f"请描写：{target}"

    def get_style_guidelines(self, genre: Genre) -> List[str]:
        """Get style guidelines for a genre"""
        prompt = self.get_genre_prompt(genre)
        return prompt.style_guidelines if prompt else []

    def get_quality_checklist(self, genre: Genre) -> List[str]:
        """Get quality checklist for a genre"""
        prompt = self.get_genre_prompt(genre)
        return prompt.quality_checklist if prompt else []

    def format_prompt_with_context(
        self,
        genre: Genre,
        prompt_type: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Format a prompt with additional context

        Args:
            genre: Genre enum
            prompt_type: Type of prompt (outline, chapter, character, etc.)
            context: Additional context variables

        Returns:
            Formatted prompt string
        """
        # Handle methods that require parameters
        if prompt_type == "character":
            return self.get_character_prompt(genre, context.get("role_type", "主角"))
        elif prompt_type == "dialogue":
            return self.get_dialogue_prompt(
                genre,
                context.get("scene_description", ""),
                context.get("characters", "")
            )
        elif prompt_type == "action":
            return self.get_action_prompt(genre, context.get("scene_description", ""))
        elif prompt_type == "description":
            return self.get_description_prompt(genre, context.get("target", ""))

        # For methods without parameters (outline, chapter)
        base_prompt = getattr(self, f"get_{prompt_type}_prompt")(genre)

        # Replace placeholders
        for key, value in context.items():
            placeholder = f"{{{key}}}"
            if placeholder in base_prompt:
                base_prompt = base_prompt.replace(placeholder, str(value))

        return base_prompt

    def get_all_genres(self) -> List[Genre]:
        """Get list of all supported genres"""
        return list(Genre)

    def get_genre_info(self, genre: Genre) -> Optional[Dict[str, Any]]:
        """
        Get comprehensive information about a genre

        Args:
            genre: Genre enum

        Returns:
            Dictionary with genre information
        """
        chars = self.get_genre_characteristics(genre)
        if not chars:
            return None

        return {
            "name": chars.name,
            "display_name": chars.display_name,
            "description": chars.description,
            "narrative_voice": chars.narrative_voice,
            "pacing": chars.pacing,
            "tone": chars.tone,
            "key_elements": chars.key_elements,
            "common_tropes": chars.common_tropes,
            "avoid_elements": chars.avoid_elements,
            "typical_chapter_length": chars.typical_chapter_length,
            "outline_density": chars.outline_density,
            "protagonist_archetypes": chars.protagonist_archetypes,
            "antagonist_types": chars.antagonist_types,
            "core_themes": chars.core_themes,
            "motivational_drivers": chars.motivational_drivers
        }

    def recommend_genre(self, description: str) -> List[Genre]:
        """
        Recommend genre based on description

        Args:
            description: Story idea description

        Returns:
            List of recommended genres, sorted by relevance
        """
        scores = {}

        for genre, chars in self.genre_characteristics.items():
            score = 0

            # Check key elements - more flexible matching
            for element in chars.key_elements:
                # Check if element is in description
                if element in description:
                    score += 3
                else:
                    # Check for partial matches by splitting element into words
                    # For example, "修炼体系" -> check for "修炼" or "体系"
                    import re
                    # Split into 2-character chunks (common for Chinese)
                    chunks = [element[i:i+2] for i in range(len(element)-1)]
                    for chunk in chunks:
                        if chunk in description:
                            score += 1
                            break

            # Check themes
            for theme in chars.core_themes:
                if theme in description:
                    score += 2

            # Check display name
            if chars.display_name in description:
                score += 5

            # Check description keywords
            for keyword in chars.description.split('、'):
                if keyword in description:
                    score += 2

            # Check common tropes
            for trope in chars.common_tropes:
                if trope in description:
                    score += 1

            if score > 0:
                scores[genre] = score

        # Sort by score
        sorted_genres = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [genre for genre, score in sorted_genres]
