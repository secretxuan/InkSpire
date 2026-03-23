# InkSpire 产品改进循环计划
# Product & Tech Continuous Improvement Loop

## 📋 执行策略

**循环周期**: 每10分钟执行一次
**方法论**: TDD (先写测试，再写代码)
**调研工具**: 使用MCP工具进行市场调研和竞品分析

---

## 🎯 Phase 1: 内容查询工具系统增强 (Task #1)

### 当前状态分析
已有功能:
- ✅ semantic_search - 语义搜索章节片段
- ✅ get_full_chapter - 获取完整章节
- ✅ get_character_info - 获取角色信息
- ✅ get_plot_points - 获取情节要点

缺失的关键工具:
- ❌ 按角色名搜索所有出现章节
- ❌ 按时间线查看剧情发展
- ❌ 查看特定伏笔的设置和回收
- ❌ 搜索特定设定/规则描述
- ❌ 查找战斗/对话/描写的优秀范例
- ❌ 工具调用接口集成到生成流程

### 详细任务列表

#### Task 1.1: 角色踪迹追踪工具
**目标**: 让模型能够查询某个角色在哪些章节出现过，做了什么

**功能需求**:
```python
async def track_character_appearances(
    novel_id: int,
    character_name: str,
    start_chapter: Optional[int] = None,
    end_chapter: Optional[int] = None
) -> List[CharacterAppearance]:
    """
    返回角色出现的所有章节和相关活动

    Returns:
        [
            {
                "chapter_number": 5,
                "chapter_title": "初入江湖",
                "scenes": [
                    {
                        "content": "李云走出客栈...",
                        "action": "出场",
                        "dialogue_count": 3,
                        "emotion": "自信"
                    }
                ],
                "relationships_developed": ["张三", "李四"]
            }
        ]
    """
```

**验收标准**:
- 能准确识别角色在哪些章节出现
- 提取角色的主要行为和对话
- 标记角色关系的发展变化
- 性格/能力的变化轨迹

#### Task 1.2: 时间线剧情查看工具
**目标**: 让模型能够按时间顺序查看剧情发展

**功能需求**:
```python
async def get_timeline_view(
    novel_id: int,
    start_chapter: int,
    end_chapter: int,
    focus_characters: Optional[List[str]] = None
) -> TimelineView:
    """
    返回时间线上的关键事件

    Returns:
        {
            "total_chapters": 10,
            "events": [
                {
                    "chapter": 5,
                    "event_type": "battle",
                    "description": "李云击败黑风寨主",
                    "participants": ["李云", "黑风寨主"],
                    "outcome": "胜利",
                    "power_level": "炼气期五层"
                }
            ],
            "character_arcs": {
                "李云": ["炼气期三层", "炼气期五层", "筑基期一层"]
            }
        }
    """
```

**验收标准**:
- 按章节顺序展示主要事件
- 标记事件类型（战斗/对话/剧情/修炼）
- 追踪角色成长轨迹
- 显示关键转折点

#### Task 1.3: 伏笔查询和管理工具
**目标**: 让模型能够查看已设置的伏笔，确保回收

**功能需求**:
```python
async def get_foreshadowing_context(
    novel_id: int,
    current_chapter: int,
    include_paid: bool = False
) -> ForeshadowingContext:
    """
    获取当前章节需要处理的伏笔

    Returns:
        {
            "urgent_foreshadowings": [
                {
                    "id": 1,
                    "planted_chapter": 3,
                    "description": "神秘玉佩",
                    "expected_payoff": "揭示玉佩来历",
                    "urgency": "high",
                    "overdue_by": 2
                }
            ],
            "recently_planted": [
                {
                    "chapter": 8,
                    "description": "李云身世线索",
                    "expected_payoff_chapter": 15
                }
            ]
        }
    """
```

**验收标准**:
- 列出所有未支付的伏笔
- 计算紧急程度（已过期/即将到期）
- 提供伏笔设置的上下文
- 建议合适的回收时机

#### Task 1.4: 设定规则查询工具
**目标**: 让模型能够查询世界观设定，避免矛盾

**功能需求**:
```python
async def query_world_rules(
    novel_id: int,
    rule_type: str,
    keywords: Optional[List[str]] = None
) -> WorldRuleContext:
    """
    查询世界观设定

    Args:
        rule_type: "cultivation", "magic", "organization", "geography"
        keywords: ["筑基期", "金丹期"]

    Returns:
        {
            "cultivation_system": {
                "name": "太古修仙体系",
                "levels": [
                    {"name": "炼气期", "layers": 9, "description": "..."},
                    {"name": "筑基期", "layers": 3, "description": "..."}
                ],
                "special_rules": ["双修可以突破", "渡劫有九道雷劫"]
            }
        }
    """
```

**验收标准**:
- 支持多种设定类型查询
- 返回详细的规则描述
- 提供规则之间的关系
- 标记哪些规则已经在前文使用

#### Task 1.5: 优秀片段范例工具
**目标**: 让模型参考前文的优秀写作片段

**功能需求**:
```python
async def get_exemplary_snippets(
    novel_id: int,
    snippet_type: str,  # "battle", "dialogue", "description", "emotion"
    quality_threshold: float = 0.8,
    limit: int = 5
) -> List[ExemplarySnippet]:
    """
    获取高质量片段作为参考

    Returns:
        [
            {
                "chapter": 5,
                "content": "剑光如虹，李云一剑...",
                "type": "battle",
                "quality_score": 0.92,
                "techniques": ["比喻", "动态描写", "节奏把控"]
            }
        ]
    """
```

**验收标准**:
- 根据质量评分筛选片段
- 分析使用的写作技巧
- 提供片段类型分类
- 确保风格与当前章节一致

#### Task 1.6: 工具调用集成
**目标**: 将工具系统集成到生成流程中

**实现方案**:
```python
class ToolCallingGenerationEngine:
    async def generate_with_tools(
        self,
        prompt: str,
        novel_id: int,
        current_chapter: int,
        available_tools: List[str]
    ) -> str:
        """
        让模型在生成过程中可以调用工具

        流程:
        1. 分析prompt，判断需要哪些工具
        2. 调用工具获取上下文
        3. 将工具结果融入prompt
        4. 生成内容
        5. 验证生成内容与工具查询结果的一致性
        """
```

**验收标准**:
- 模型能自主决定何时调用工具
- 工具结果能自然融入生成
- 生成内容与查询结果一致
- 不会过度依赖工具导致生硬

---

## 🎯 Phase 2: 题材特定提示词优化 (Task #2)

### 调研计划

#### 2.1 玄幻小说调研
**调研内容**:
- [ ] 起点中文网Top20玄幻小说的共同特征
- [ ] 修炼体系的常见模式和差异点
- [ ] 境界划分的命名规则（炼气、筑基、金丹...）
- [ ] 功法、法宝、丹药的设定规律
- [ ] 宗门、家族、势力架构
- [ ] 常见的爽点和节奏安排

**优化方向**:
- 境界突破的描写技巧
- 战斗场面的节奏控制
- 修炼资源的获取方式
- 世界观的宏大感营造

#### 2.2 言情小说调研
**调研内容**:
- [ ] 晋江文学城热门小说的特征
- [ ] 感情线的发展节奏
- [ ] 人物性格的常见类型
- [ ] 情感冲突的设计模式
- [ ] 甜宠、虐恋、悬疑言情的差异

**优化方向**:
- 情感细腻度的把控
- 心理描写的技巧
- 对话的自然度
- 氛围营造的方法

#### 2.3 都市小说调研
**调研内容**:
- [ ] 都市题材的细分类型（职场、商战、娱乐圈）
- [ ] 现代都市生活的真实感营造
- [ ] 职场专业性的体现
- [ ] 社会热点话题的融入

**优化方向**:
- 职场描写的专业性
- 商战逻辑的合理性
- 现代感与代入感

#### 2.4 科幻小说调研
**调研内容**:
- [ ] 硬科幻vs软科幻的区别
- [ ] 科技设定的自洽性要求
- [ ] 未来世界观的构建方法
- [ ] 科幻概念的解释技巧

**优化方向**:
- 科技设定的合理性
- 科学概念的可读性
- 未来感的营造

#### 2.5 武侠小说调研
**调研内容**:
- [ ] 金庸、古龙等经典作品的特征
- [ ] 武功体系的层次设计
- [ ] 江湖世界的规则设定
- [ ] 侠义精神的表现

**优化方向**:
- 武功描写的画面感
- 江湖气息的营造
- 侠义精神的表现

#### 2.6 悬疑小说调研
**调研内容**:
- [ ] 悬疑小说的节奏控制
- [ ] 线索铺设的技巧
- [ ] 推理逻辑的严密性
- [ ] 反转的设计方法

**优化方向**:
- 线索的隐蔽性
- 推理的可推理性
- 反转的合理性

### 提示词优化框架

#### 题材特征库结构
```python
class GenreProfile:
    name: str
    core_elements: List[str]  # 核心要素
    writing_style: Dict[str, str]  # 文风要求
    common_pitfalls: List[str]  # 常见陷阱
    plot_structure: Dict[str, Any]  # 剧情结构
    character_archetypes: List[str]  # 人物原型
    world_building_rules: List[str]  # 世界观规则
    dialogue_style: str  # 对话风格
    pacing_guidelines: Dict[str, float]  # 节奏指南
    quality_metrics: Dict[str, str]  # 质量标准
```

#### 动态提示词生成
```python
async def build_genre_specific_prompt(
    genre: str,
    chapter_number: int,
    context: GenerationContext,
    tool_results: ToolResults
) -> str:
    """
    根据题材、章节进度、工具查询结果动态生成提示词

    考虑因素:
    - 题材特征库
    - 当前章节在整体剧情中的位置
    - 工具查询到的上下文（角色、伏笔、设定）
    - 用户历史偏好
    - 前文质量评分
    """
```

---

## 🎯 Phase 3: 持续优化循环

### 每10分钟循环任务

#### 循环步骤
1. **产品分析** (1分钟)
   - 查看用户反馈（如果有）
   - 分析测试失败原因
   - 思考潜在问题

2. **优先级排序** (1分钟)
   - 从任务列表选择最高优先级
   - 评估依赖关系
   - 确定本次循环要完成的任务

3. **TDD开发** (5-6分钟)
   - 编写测试用例
   - 实现功能代码
   - 运行测试验证
   - 重构优化

4. **文档更新** (1分钟)
   - 更新实现文档
   - 记录遇到的问题
   - 更新任务列表

5. **下一步规划** (1分钟)
   - 评估本次完成情况
   - 调整任务优先级
   - 准备下一循环

### 任务优先级矩阵

```
高价值 + 低难度 → 优先执行
高价值 + 高难度 → 分解执行
低价值 + 低难度 → 填充执行
低价值 + 高难度 → 暂缓执行
```

### 质量门禁

每个任务完成后必须满足:
- ✅ 测试覆盖率 > 80%
- ✅ 所有测试通过
- ✅ 代码审查通过
- ✅ 文档更新完成
- ✅ 不影响现有功能

---

## 📊 当前任务队列

### 立即执行（高优先级）
1. [ ] Task 1.1: 角色踪迹追踪工具
2. [ ] Task 1.3: 伏笔查询和管理工具
3. [ ] Task 2.1: 玄幻小说调研

### 短期计划（中优先级）
4. [ ] Task 1.2: 时间线剧情查看工具
5. [ ] Task 1.4: 设定规则查询工具
6. [ ] Task 2.2: 言情小说调研

### 中期计划（正常优先级）
7. [ ] Task 1.5: 优秀片段范例工具
8. [ ] Task 1.6: 工具调用集成
9. [ ] Task 2.3-2.6: 其他题材调研

### 长期优化
- [ ] A/B测试不同提示词效果
- [ ] 用户反馈收集和分析
- [ ] 性能优化
- [ ] 新功能探索

---

## 🔍 调研方法

### 使用MCP工具调研
```python
# 示例：调研玄幻小说特征
async def research_xianxia_novels():
    search_queries = [
        "起点中文网玄幻小说排行榜 2024",
        "修仙小说境界划分体系",
        "玄幻小说修炼系统设定",
        "修仙小说常见套路和爽点"
    ]

    for query in search_queries:
        results = await web_search(query)
        analyze_and_extract_patterns(results)
```

### 竞品分析
- 分析其他AI写作工具的功能
- 学习优秀的题材提示词设计
- 参考成功案例的实现

---

## 📈 成功指标

### 技术指标
- 测试覆盖率 > 80%
- API响应时间 < 500ms
- 生成质量评分 > 0.8
- 工具调用准确率 > 90%

### 产品指标
- 用户满意度 > 4.5/5
- 用户编辑率 < 30%
- 题材特征匹配度 > 85%
- 伏笔回收率 > 90%

---

## 🔄 循环执行记录

### 2026-03-19 Round 1
- ✅ 完成 Task #4: 多模型协同系统
- 📝 制定详细循环计划
- 🎯 下一轮: Task 1.1 角色踪迹追踪工具

### 待执行...
- 每轮循环记录在此
- 跟踪进度和问题
- 持续优化计划

---

**创建时间**: 2026-03-19
**版本**: v1.0
**状态**: 🚀 Ready for Loop Execution
