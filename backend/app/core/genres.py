"""
Genre System - Novel Type Definitions and Profiles

This module defines the genre classification system and detailed genre profiles
that guide the AI in writing style-appropriate content for different novel types.

Based on 2025 market research and genre analysis.
"""

from enum import Enum
from typing import Dict, List, Any


class Genre(Enum):
    """Novel genre classification"""

    FANTASY = "玄幻"  # Chinese fantasy with cultivation systems
    ROMANCE = "言情"  # Romance and emotional relationships
    SCIFI = "科幻"    # Science fiction
    MYSTERY = "悬疑"  # Mystery and suspense
    WUXIA = "武侠"    # Martial arts
    URBAN = "都市"    # Urban contemporary


class GenreProfile:
    """
    Detailed genre profiles based on market research and genre analysis

    Each profile includes:
    - Writing style guidelines
    - Key elements and tropes
    - Common patterns to follow
    - Pitfalls to avoid
    """

    _PROFILES = {
        Genre.FANTASY: {
            'name': '玄幻/修真',
            'cultivation_systems': [
                '炼气期', '筑基期', '金丹期', '元婴期', '化神期',
                '炼虚期', '合体期', '大乘期', '渡劫期'
            ],
            'world_building': [
                '宗门势力（正道、魔道、中立）',
                '秘境探险（上古遗迹、洞天福地）',
                '传承体系（功法、法宝、血脉）',
                '种族设定（人族、妖族、魔族、灵族）',
                '地理环境（九州、三千道州、上界）'
            ],
            'combat_style': [
                '招式描写要华丽（剑气、法术、神通）',
                '法宝灵气要生动（飞剑、法宝、灵宝）',
                '场面要宏大（天地变色、威压恐怖）',
                '战斗要有策略（试探、底牌、反杀）'
            ],
            'growth_pattern': [
                '主角从弱到强的成长曲线',
                '奇遇连连（秘境、传承、宝物）',
                '废柴逆袭或天才崛起',
                '突破境界的瓶颈与感悟',
                '越级战斗的合理性'
            ],
            'key_elements': [
                '修炼体系：等级分明，每个境界有独特特征',
                '世界观：宗门、秘境、上古传承',
                '战斗场面：招式华丽、法宝生动',
                '成长曲线：废柴逆袭、奇遇连连',
                '伏笔回应：重要设定前后呼应'
            ],
            'pitfalls': [
                '战斗力崩坏（前期强敌后期弱鸡）',
                '修炼逻辑不自洽（突破太随意）',
                '配角没血有肉（工具人）',
                '世界观不统一（前后矛盾）'
            ],
            'writing_tips': [
                '保持修炼体系逻辑自洽',
                '重要配角要有独立故事线',
                '伏笔要合理回收',
                '避免战斗力膨胀失控'
            ]
        },

        Genre.ROMANCE: {
            'name': '言情',
            'emotional_depth': [
                '心理活动描写细腻',
                '情感变化层次丰富',
                '情绪转折要自然合理',
                '内心独白推动情节'
            ],
            'character_relationships': [
                '家族关系（恩怨情仇）',
                '误会与解开（不要无脑虐）',
                '感情发展（慢热 vs 一见钟情）',
                '配角感情线（副CP）'
            ],
            'pacing': [
                '甜虐交织（不要全程甜或全程虐）',
                '节奏控制（感情发展要合理）',
                '高潮设置（表白、误会、和解）',
                '结局走向（HE/BE开放式）'
            ],
            'detail_crafting': [
                '眼神交流（深情、躲闪、坚定）',
                '身体接触（触碰、拥抱、亲吻）',
                '心跳反应（紧张、害羞、心动）',
                '环境烘托（雨天、夕阳、夜景）'
            ],
            'key_elements': [
                '情感描写：心理活动、情感变化',
                '人物关系：家族、恩怨、误会',
                '情节节奏：甜虐交织、误会解开',
                '细节刻画：眼神、触碰、心跳'
            ],
            'pitfalls': [
                '无脑虐（误会不合理）',
                '主角OOC（性格崩坏）',
                '感情发展太快（没有铺垫）',
                '配角工具化'
            ],
            'writing_tips': [
                '误会要有合理性',
                '感情发展要有铺垫',
                '配角要有独立人格',
                '细节决定成败'
            ]
        },

        Genre.SCIFI: {
            'name': '科幻',
            'technology': [
                '科技设定要严谨（基于科学原理）',
                '技术细节要合理（不自创伪科学）',
                '未来展望有逻辑（技术发展轨迹）',
                '科学伦理探讨（AI、基因、太空）'
            ],
            'logic_consistency': [
                '设定要自洽（不前后矛盾）',
                '技术要有代价（不万能）',
                '逻辑要严密（科学方法）',
                '推演要合理（基于前提）'
            ],
            'themes': [
                '人性探讨（技术对人的影响）',
                '社会反思（科技与社会关系）',
                '哲学思考（存在、意识、现实）',
                '未来警示（技术风险）'
            ],
            'world_building': [
                '未来社会结构（政治、经济、文化）',
                '科技水平（不同领域的发展）',
                '宇宙设定（太空文明、外星接触）',
                '历史脉络（从现在到未来）'
            ],
            'key_elements': [
                '科技设定：严谨的科学原理',
                '逻辑自洽：技术细节合理',
                '主题深度：人性探讨、社会反思',
                '推演合理：基于设定的逻辑'
            ],
            'pitfalls': [
                '伪科学（违背基本科学）',
                '设定崩坏（前后矛盾）',
                '技术万能（没有代价）',
                '说教味重（主题表达生硬）'
            ],
            'writing_tips': [
                '科学原理要准确',
                '设定要前后一致',
                '技术要有局限性',
                '主题要通过情节展现'
            ]
        },

        Genre.WUXIA: {
            'name': '武侠',
            'jianghu_setting': [
                '江湖势力（门派、帮会、镖局）',
                '武林规矩（江湖道义、恩怨情仇）',
                '地理环境（名山大川、古镇客栈）',
                '社会结构（武林与朝廷关系）'
            ],
            'martial_arts': [
                '武功招式（拳法、剑法、轻功）',
                '内功心法（内力、真气、经脉）',
                '武学境界（三流、二流、一流、绝顶）',
                '兵器谱（剑、刀、枪、棍）'
            ],
            'themes': [
                '侠义精神（路见不平、行侠仗义）',
                '恩怨情仇（复仇、报恩、情债）',
                '江湖道义（信守承诺、快意恩仇）',
                '成长历练（初入江湖、历练成熟）'
            ],
            'key_elements': [
                '江湖设定：门派势力、武林规矩',
                '武功招式：拳法剑法、内功心法',
                '侠义精神：行侠仗义、快意恩仇',
                '恩怨情仇：复仇报恩、情债难偿'
            ],
            'pitfalls': [
                '武功崩坏（战力不稳定）',
                '江湖逻辑不通（规矩混乱）',
                '侠义精神缺失（主角自私）',
                '招式描写重复'
            ],
            'writing_tips': [
                '武功体系要统一',
                '江湖规矩要清晰',
                '侠义精神要体现',
                '招式描写要精彩'
            ]
        },

        Genre.MYSTERY: {
            'name': '悬疑',
            'plot_structure': [
                '线索布局（明线、暗线、红鲱鱼）',
                '节奏控制（悬念、反转、高潮）',
                '推理逻辑（严密、合理、意外）',
                '谜题设计（层次、难度、解答）'
            ],
            'suspense_techniques': [
                '信息不对称（读者vs角色）',
                '时间错位（过去、现在交织）',
                '视角限制（不可靠叙述者）',
                '氛围营造（紧张、诡异、压抑）'
            ],
            'key_elements': [
                '线索布局：明线暗线、红鲱鱼',
                '节奏控制：悬念反转、高潮迭起',
                '推理逻辑：严密合理、意外合理',
                '谜题解答：自圆其说、恍然大悟'
            ],
            'pitfalls': [
                '逻辑漏洞（推理不严密）',
                '线索缺失（解答突兀）',
                '反转生硬（刻意意外）',
                '节奏拖沓（悬念疲软）'
            ],
            'writing_tips': [
                '线索要合理分布',
                '推理要严密',
                '反转要有铺垫',
                '解答要合理'
            ]
        },

        Genre.URBAN: {
            'name': '都市',
            'reality_basis': [
                '现实背景（职场、生活、社会）',
                '时代特征（当代社会、流行文化）',
                '社会问题（职场竞争、房价压力）',
                '生活细节（日常琐事、人际关系）'
            ],
            'character_types': [
                '职场人士（白领、创业者、老板）',
                '普通人（小人物、逆袭者）',
                '关系网络（同事、朋友、恋人）',
                '成长轨迹（奋斗、成功、挫折）'
            ],
            'key_elements': [
                '现实背景：职场生活、社会问题',
                '人物成长：奋斗逆袭、成功失败',
                '情感线索：爱情友情、家庭关系',
                '时代特征：当代社会、流行文化'
            ],
            'pitfalls': [
                '脱离现实（剧情悬浮）',
                '人物脸谱化（刻板印象）',
                '价值观扭曲（拜金、功利）',
                '细节失真（职场、生活）'
            ],
            'writing_tips': [
                '保持真实感',
                '人物要有血肉',
                '价值观要正确',
                '细节要准确'
            ]
        }
    }

    @classmethod
    def get_profile(cls, genre: Genre) -> Dict[str, Any]:
        """
        Get profile for a specific genre

        Args:
            genre: The genre to get profile for

        Returns:
            Dictionary containing genre profile data
        """
        return cls._PROFILES.get(genre, {})

    @classmethod
    def get_all_genres(cls) -> List[Genre]:
        """Get list of all available genres"""
        return list(Genre)

    @classmethod
    def get_genre_name(cls, genre: Genre) -> str:
        """Get display name for genre"""
        profile = cls.get_profile(genre)
        return profile.get('name', genre.value)
