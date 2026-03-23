# InkSpire 核心文件概要 (WorkTree)

**最后更新**: 2026-03-20
**版本**: 2.0.0
**维护者**: Claude Code

## 📁 项目结构

```
InkSpire/
├── frontend/          # Next.js 14 前端应用
│   ├── src/
│   │   ├── app/      # Next.js App Router 页面
│   │   ├── components/ # React 组件
│   │   ├── lib/      # 工具库和状态管理
│   │   └── types/    # TypeScript 类型定义
│   ├── package.json
│   └── tailwind.config.ts
│
├── backend/          # FastAPI 后端应用
│   ├── app/
│   │   ├── api/v1/   # API 路由
│   │   ├── core/     # 核心业务逻辑 ⭐
│   │   ├── models/   # SQLAlchemy 数据模型
│   │   ├── schemas/  # Pydantic 数据验证模式
│   │   ├── services/ # 服务层
│   │   ├── db/       # 数据库配置
│   │   ├── utils/    # 工具函数
│   │   └── main.py   # FastAPI 应用入口
│   ├── alembic/      # 数据库迁移
│   └── requirements.txt
│
├── docker/           # Docker 配置
│   ├── docker-compose.yml
│   └── .env
│
└── docs/             # 文档
    ├── 改动日志.md
    └── WorkTree.md
```

## 🔑 核心文件说明

### 一、后端核心文件

#### 1. `backend/app/core/context_manager.py` ⭐ 核心创新
**用途**: 章节摘要机制 - 实现百万字小说的关键技术
**核心功能**:
- `build_context_for_chapter()` - 构建章节生成上下文
  - 包含：完整大纲 + 前N章摘要 + 上一章完整内容
  - 集成查询工具（角色追踪、伏笔、世界观、时间线）
- `generate_summary()` - 生成章节摘要（1/20到1/100压缩）
- `save_summary()` - 保存摘要到数据库和Redis缓存
- `get_cached_summary()` - 从Redis获取缓存摘要
- `validate_summary_quality()` - 验证摘要质量

**创新点**: 通过摘要机制解决LLM上下文爆炸问题，实现无限长度小说生成

**依赖**:
- CharacterTracker - 角色追踪
- ForeshadowingQuery - 伏笔查询
- WorldSettingQuery - 世界观设定查询
- TimelineViewer - 时间线查看器

---

#### 2. `backend/app/core/prompt_engine.py`
**用途**: 类型特定的提示词生成引擎
**核心类**:
- `Genre` - 枚举，支持17种小说类型
- `PromptEngine` - 提示词引擎
- `GenreProfile` - 类型配置系统（新）

**主要方法**:
- `get_genre_specific_prompt(genre)` - 获取类型特定的详细提示词
- `get_system_prompt(genre)` - 获取系统提示词
- `get_guidelines(genre)` - 获取写作指南
- `build_chapter_prompt()` - 构建章节生成提示词
- `build_outline_prompt()` - 构建大纲生成提示词
- `build_generation_prompt()` - 构建完整的生成提示词（带工具）

**支持类型**:
- 西方: fantasy, sci_fi, mystery, romance, thriller, horror, historical_fiction, literary_fiction, young_adult, adventure, general_fiction
- 中国: wuxia (武侠), xianxia (修仙), xuanhuan (玄幻), shuangwen (爽文), dushi (都市), lishi (历史)

**特点**:
- 支持中英文双语
- 新旧类型系统兼容
- 详细的类型特定写作指导

---

#### 3. `backend/app/core/novel_generator.py`
**用途**: 小说生成引擎 - 协调所有生成流程
**核心方法**:
- `generate_outline()` - 生成完整大纲
- `generate_chapter()` - 生成单个章节（非流式）
- `generate_chapter_stream()` - 流式生成章节（SSE）

**特点**:
- 使用ContextManager构建上下文
- 使用PromptEngine获取类型特定提示词
- 支持多种LLM提供商（Claude, OpenAI, NVIDIA）
- 自动生成并保存章节摘要
- 支持中英文双语生成

**依赖**:
- ContextManager - 上下文管理
- PromptEngine - 提示词生成
- LLMFactory - LLM实例化

---

#### 4. `backend/app/core/dialogue_manager.py`
**用途**: 多轮对话管理 - 收集用户需求
**核心功能**:
- `start_dialogue()` - 开始对话，生成初始问题
- `process_response()` - 处理用户回答，生成后续问题
- `end_dialogue()` - 结束对话，生成简要大纲
- `get_dialogue_summary()` - 获取对话摘要

**特点**:
- 支持LLM动态生成问题
- LLM不可用时使用预设问题回退
- 自动检测语言（中文/英文）
- 最多10轮对话限制
- 支持用户提前结束对话

**预设问题类型**:
- 类型特定问题（fantasy, sci_fi, mystery, romance等）
- 通用问题（主角、冲突、背景等）

---

#### 5. `backend/app/services/llm/` - LLM抽象层
**文件结构**:
- `base.py` - BaseLLM抽象基类
- `claude.py` - Claude实现
- `openai.py` - OpenAI实现
- `nvidia.py` - NVIDIA实现（推荐，免费层）
- `custom_openai.py` - 自定义OpenAI兼容API
- `mock.py` - Mock实现（测试用）
- `factory.py` - LLM工厂类

**BaseLLM接口**:
- `generate()` - 生成文本
- `stream_generate()` - 流式生成
- `DEFAULT_MODEL` - 默认模型

**LLMFactory功能**:
- `create_llm()` - 创建LLM实例
- `get_available_providers()` - 获取可用提供商
- `clear_cache()` - 清除缓存
- 支持实例缓存

---

#### 6. `backend/app/models/` - 数据库模型

##### `models/user.py`
**用途**: 用户模型
**字段**:
- id, username, email, hashed_password
- is_active, avatar_path, bio
- reset_token, reset_token_expires（密码重置）
- created_at

##### `models/novel.py`
**用途**: 小说模型
**字段**:
- id, user_id, title, genre, original_idea
- status (idea, dialogue, outlining, writing, published)
- language (zh, en)
- user_responses (JSON)
- created_at, updated_at
**关系**:
- outline (一对一)
- chapters (一对多)
- generation_tasks (一对多)

##### `models/chapter.py` ⭐ 关键
**用途**: 章节模型
**字段**:
- id, novel_id, chapter_number, title, content
- **summary** - 章节摘要（核心创新字段）
- word_count, status, version
- created_at, updated_at

**关键**: `summary`字段存储压缩摘要，是整个摘要机制的核心

##### `models/outline.py`
**用途**: 大纲模型
**字段**:
- id, novel_id, content
- total_chapters
- created_at, updated_at

##### `models/generation_task.py`
**用途**: 生成任务模型
**字段**:
- id, novel_id, chapter_id
- task_type (outline, chapter)
- status (pending, processing, completed, failed)
- llm_provider
- tokens_used, error_message
- started_at, completed_at

---

#### 7. `backend/app/api/v1/` - API路由

##### `api/v1/auth.py`
**端点**:
- `POST /register` - 注册
- `POST /login` - 登录
- `GET /me` - 获取当前用户
- `PUT /me` - 更新用户信息
- `POST /change-password` - 修改密码
- `POST /forgot-password` - 请求密码重置
- `POST /reset-password` - 重置密码

##### `api/v1/novels.py`
**端点**:
- `POST /novels` - 创建小说
- `GET /novels` - 获取小说列表
- `GET /novels/{id}` - 获取小说详情
- `PUT /novels/{id}` - 更新小说
- `DELETE /novels/{id}` - 删除小说

##### `api/v1/generation.py`
**端点**:
- `POST /generation/outline` - 生成大纲
- `POST /generation/chapter` - 生成章节
- `POST /generation/stream` - SSE流式生成 ⭐
- `GET /generation/tasks/{id}` - 查询任务状态

##### `api/v1/chapters.py`
**端点**:
- `GET /novels/{id}/chapters` - 获取章节列表
- `GET /novels/{id}/chapters/{number}` - 获取章节
- `PUT /novels/{id}/chapters/{number}` - 更新章节
- `POST /novels/{id}/chapters/{number}/regenerate` - 重新生成章节

##### `api/v1/dialogue.py`
**端点**:
- `POST /novels/{id}/dialogue/start` - 开始对话
- `POST /novels/{id}/dialogue/message` - 发送消息
- `POST /novels/{id}/dialogue/end` - 结束对话
- `GET /novels/{id}/dialogue/summary` - 获取对话摘要

##### `api/v1/users.py`
**端点**:
- `POST /users/llm-config` - 创建LLM配置
- `PUT /users/llm-config` - 更新LLM配置
- `GET /users/llm-config` - 获取LLM配置
- `DELETE /users/llm-config` - 删除LLM配置

---

#### 8. `backend/app/utils/` - 工具函数

##### `utils/language_detector.py`
**用途**: 语言检测
**方法**:
- `detect_from_string(text)` - 检测文本语言
- 支持中英文检测
- 阈值可配置

---

#### 9. `backend/app/db/` - 数据库配置

##### `db/session.py`
**用途**: 数据库会话管理
- 异步会话工厂
- 依赖注入支持

##### `db/base.py`
**用途**: 数据库基类
- Base声明
- 通用数据库方法

---

#### 10. `backend/app/main.py`
**用途**: FastAPI应用入口
**功能**:
- CORS配置
- 路由注册
- 中间件配置
- 异常处理
- 健康检查端点

---

### 二、前端核心文件

#### 1. `frontend/src/types/index.ts`
**用途**: TypeScript类型定义
**关键类型**:
- `User` - 用户信息
- `Novel` - 小说模型
- `Chapter` - 章节模型
- `Genre` - 小说类型枚举
- `AuthResponse` - 认证响应
- `GenerationTask` - 生成任务
- `DialogueMessage` - 对话消息
- `DialogueResponse` - 对话响应
- `StreamChunk` - SSE流数据块

**Genre类型** (17种):
- 西方: fantasy, sci_fi, mystery, romance, thriller, horror, historical_fiction, literary_fiction, young_adult, adventure, general_fiction
- 中国: wuxia, xianxia, xuanhuan, shuangwen, dushi, lishi

---

#### 2. `frontend/src/lib/api.ts`
**用途**: API客户端封装
**核心类**: `ApiClient`
**关键方法**:

**认证相关**:
- `register()` - 注册
- `login()` - 登录
- `getCurrentUser()` - 获取当前用户
- `forgotPassword()` - 忘记密码
- `resetPassword()` - 重置密码

**小说管理**:
- `createNovel()` - 创建小说
- `listNovels()` - 获取小说列表
- `getNovel()` - 获取小说详情
- `updateNovel()` - 更新小说
- `deleteNovel()` - 删除小说

**生成相关**:
- `generateOutline()` - 生成大纲
- `generateChapter()` - 生成章节

**章节管理**:
- `listChapters()` - 获取章节列表
- `getChapter()` - 获取章节
- `updateChapter()` - 更新章节
- `regenerateChapter()` - 重新生成章节

**对话相关**:
- `startDialogue()` - 开始对话
- `sendDialogueMessage()` - 发送消息
- `endDialogue()` - 结束对话
- `confirmOutline()` - 确认大纲
- `getDialogueSummary()` - 获取对话摘要

**LLM配置**:
- `createLLMConfig()` - 创建LLM配置
- `updateLLMConfig()` - 更新LLM配置
- `getLLMConfig()` - 获取LLM配置
- `deleteLLMConfig()` - 删除LLM配置

**特点**:
- 自动添加Authorization头
- 401错误自动跳转登录
- 统一错误处理和消息
- Axios拦截器增强

---

#### 3. `frontend/src/lib/streaming.ts` ⭐ SSE流式处理
**用途**: SSE流式章节生成
**核心函数**:
- `streamChapterGeneration()` - 流式生成章节
  - 支持实时文本块接收
  - 完整的错误处理
  - 清理函数返回
- `isStreamingSupported()` - 检查浏览器支持

**特点**:
- 使用Fetch API和ReadableStream
- SSE协议解析
- 自动重连机制
- 错误恢复

---

#### 4. `frontend/src/lib/store.ts`
**用途**: Zustand状态管理
**Store**:

##### `useAuthStore`
**状态**:
- user: User | null
- token: string | null
- isAuthenticated: boolean

**方法**:
- setUser()
- setToken()
- logout()

##### `useNovelStore`
**状态**:
- novels: Novel[]
- currentNovel: Novel | null
- chapters: Chapter[]
- currentChapter: Chapter | null

**方法**:
- setNovels()
- setCurrentNovel()
- setChapters()
- setCurrentChapter()

##### `useLanguageStore`
**状态**:
- language: 'en' | 'zh'

**方法**:
- setLanguage()
- toggleLanguage()

---

#### 5. `frontend/src/lib/i18n.ts`
**用途**: 国际化翻译（中英文）
**包含**:
- 所有UI文本的翻译
- 17种小说类型的中英文翻译
- 错误消息翻译
- 对话提示词翻译

**函数**:
- `t(key)` - 翻译函数
- `getLanguage()` - 获取当前语言

---

#### 6. `frontend/src/lib/utils.ts`
**用途**: 通用工具函数
**函数**:
- `cn()` - 类名合并（clsx + tailwind-merge）

---

#### 7. `frontend/src/app/` - 页面组件

##### `app/layout.tsx`
**用途**: 根布局
**功能**:
- 全局样式
- Providers包装
- 语言切换器

##### `app/page.tsx`
**用途**: 首页
**功能**: 欢迎页面，登录/注册链接

##### `app/(pages)/auth/login/page.tsx`
**用途**: 登录页面
**功能**: 用户登录、忘记密码链接

##### `app/(pages)/auth/register/page.tsx`
**用途**: 注册页面
**功能**: 用户注册、表单验证

##### `app/(pages)/auth/forgot-password/page.tsx`
**用途**: 忘记密码页面
**功能**: 发送密码重置邮件

##### `app/(pages)/dashboard/page.tsx`
**用途**: 控制台
**功能**: 显示用户所有小说、创建新小说、登出

##### `app/(pages)/novels/create/page.tsx`
**用途**: 创建新小说
**功能**:
- 输入创意
- 选择类型（17种）
- 生成小说

##### `app/(pages)/novels/[id]/page.tsx`
**用途**: 小说详情页
**功能**:
- 显示大纲
- 章节列表
- 生成大纲
- 生成章节
- 内联错误消息

##### `app/(pages)/novels/[id]/dialogue/page.tsx`
**用途**: AI对话 - 需求收集
**功能**:
- 多轮对话界面
- AI引导用户明确需求
- 完成后生成大纲
- 消息历史显示

##### `app/(pages)/novels/[id]/outline/page.tsx`
**用途**: 大纲页面
**功能**:
- 显示完整大纲
- 确认/重新生成大纲

##### `app/(pages)/novels/[id]/chapters/[number]/page.tsx`
**用途**: 章节阅读页面
**功能**:
- 显示章节内容
- 章节导航

##### `app/(pages)/novels/[id]/chapters/[number]/generate/page.tsx`
**用途**: 章节生成页面
**功能**:
- SSE流式生成显示
- 实时文本输出
- 生成进度

##### `app/(pages)/novels/[id]/chapters/[number]/edit/page.tsx`
**用途**: 章节编辑页面
**功能**:
- 编辑章节内容
- 版本控制

##### `app/(pages)/settings/llm/page.tsx`
**用途**: LLM设置页面
**功能**:
- 配置自定义LLM
- 设置API密钥
- 选择模型

---

#### 8. `frontend/src/components/` - React组件

##### `components/providers.tsx`
**用途**: 应用Providers
**功能**:
- Zustand provider
- 主题provider

##### `components/language-switcher.tsx`
**用途**: 语言切换器
**功能**: 中英文切换

##### `components/ui/` - shadcn/ui组件
- `button.tsx` - 按钮组件
- `card.tsx` - 卡片组件
- `select.tsx` - 选择器组件
- `textarea.tsx` - 文本区域组件

---

## 🔄 数据流与用户旅程

### 完整用户创作流程

#### 1. 用户注册/登录
```
用户 → 前端登录页面 → POST /api/v1/auth/login
→ 后端验证 → 返回JWT token → 存储到localStorage
→ 自动添加到所有后续请求
```

#### 2. 创建小说
```
用户 → /novels/create → 输入创意 + 选择类型
→ POST /api/v1/novels → 后端创建Novel记录
→ novel.status='idea' → 跳转到小说详情页
```

#### 3. AI对话收集需求（可选）
```
用户 → /novels/{id}/dialogue → POST /api/v1/novels/{id}/dialogue/start
→ DialogueManager生成3-5个问题
→ 用户回答 → POST /api/v1/novels/{id}/dialogue/message
→ AI生成后续问题（最多10轮）
→ 用户结束 → POST /api/v1/novels/{id}/dialogue/end
→ 生成简要大纲 → 确认 → novel.status='dialogue'
```

#### 4. 生成大纲
```
用户 → 点击"生成大纲" → POST /api/v1/generation/outline
→ NovelGenerator.generate_outline()
→ 使用PromptEngine构建提示词
→ 调用LLM生成大纲
→ 创建Outline记录 → novel.status='outlining'
→ 解析章节数量 → 更新outline.total_chapters
```

#### 5. 生成章节（核心创新）
```
用户 → /novels/{id}/chapters/{n}/generate
→ POST /api/v1/generation/stream (SSE)

后端流程:
1. ContextManager.build_context_for_chapter()
   - 获取outline
   - 获取前N-1章的summary（从DB或Redis）
   - 获取第N-1章完整内容
   - 调用查询工具收集增强上下文：
     * CharacterTracker - 角色踪迹
     * ForeshadowingQuery - 未支付伏笔
     * WorldSettingQuery - 世界观设定
     * TimelineViewer - 近期事件

2. PromptEngine.build_chapter_prompt()
   - 构建类型特定的系统提示词
   - 添加语言要求（中文/英文）
   - 添加工具上下文

3. LLM.stream_generate()
   - 流式生成章节内容
   - 通过SSE实时返回文本块

4. 前端streaming.ts处理
   - 接收SSE事件
   - 实时显示文本
   - 完成后保存

5. ContextManager.generate_summary()
   - 生成章节摘要（1/20到1/100压缩）
   - 保存到Chapter.summary字段
   - 缓存到Redis（24小时）

→ 创建Chapter记录（content + summary）
→ novel.status='writing'
```

#### 6. 编辑章节
```
用户 → /novels/{id}/chapters/{n}/edit
→ 编辑章节内容 → PUT /api/v1/novels/{id}/chapters/{n}
→ 更新content，version+1
→ 可选：重新生成摘要
```

#### 7. 发布（待完善）
```
用户 → 点击"发布" → 创建Publication记录
→ novel.status='published'
→ 分享到社区（功能待完善）
```

---

## 📊 核心创新详解

### 章节摘要机制

#### 问题
- LLM上下文窗口有限（通常4K-128K tokens）
- 百万字小说无法全部放入上下文
- 直接截断会导致：
  - 角色不一致
  - 情节遗忘
  - 伏笔丢失
  - 世界观冲突

#### 解决方案
**三层上下文结构**:
1. **完整大纲** - 全局指导
2. **前N-1章摘要** - 累积上下文（压缩）
3. **第N-1章完整内容** - 立即连续性

**摘要压缩比**:
- 目标：1/20到1/100
- 最小：50字符
- 最大：5000字符
- 验证：compression_ratio在1/200到1/10之间

**摘要内容保留**:
- 所有伏笔和悬念元素
- 角色变化和情感状态
- 关键情节转折和揭示
- 重要关系和冲突
- 线索和谜题
- 场景变化和氛围
- 有未来影响的对话和事件

#### 实现
```python
# 1. 构建上下文
context = await context_manager.build_context_for_chapter(
    novel_id=novel_id,
    chapter_number=chapter_number,
    llm=llm,
    genre=genre
)

# 2. 生成章节
chapter_content = await novel_generator.generate_chapter(
    novel_id=novel_id,
    chapter_number=chapter_number,
    context=context
)

# 3. 生成摘要
summary = await context_manager.generate_summary(
    chapter_content=chapter_content,
    genre=genre,
    llm=llm
)

# 4. 保存（数据库 + Redis缓存）
await context_manager.save_summary(chapter_id, summary)
```

#### 查询工具集成（新增）
**增强上下文收集**:
- CharacterTracker - 追踪角色出现次数、等级、情感
- ForeshadowingQuery - 获取未支付伏笔列表
- WorldSettingQuery - 查询世界观设定（修炼体系、组织等）
- TimelineViewer - 查看近期剧情事件

**工具上下文格式化**:
```python
tool_context = {
    "character_tracking": {
        "main_characters": {
            "张三": {"appearances": 15, "power_level": "金丹期"},
            "李四": {"appearances": 12, "power_level": "元婴期"}
        }
    },
    "foreshadowing": {
        "pending": [
            {"description": "神秘玉佩", "urgency": "high"},
            {"description": "身世之谜", "urgency": "medium"}
        ]
    },
    "world_settings": {
        "cultivation": {"name": "太上忘情诀"},
        "organization": {"name": "天剑宗"}
    },
    "timeline": {
        "recent_events": [
            {"chapter": 5, "description": "突破筑基期"},
            {"chapter": 6, "description": "获得剑意"}
        ]
    }
}
```

---

### 多轮对话系统

#### 功能
- AI生成3-5个针对性问题
- 收集用户回答
- 生成后续问题（最多10轮）
- 检测语言（中英文）
- 支持用户提前结束

#### 实现
```python
# 开始对话
questions = await dialogue_manager.start_dialogue(novel_id)

# 处理回答
follow_up = await dialogue_manager.process_response(
    novel_id=novel_id,
    question=question,
    answer=answer
)

# 结束对话
brief_outline = await dialogue_manager.end_dialogue(novel_id)
```

#### 回退机制
- LLM不可用时使用预设问题
- 类型特定问题库
- 通用问题库

---

## 🎯 功能实现状态

| 功能 | 状态 | 实现位置 | 说明 |
|------|------|----------|------|
| **章节摘要机制** | ✅ 完美实现 | ContextManager | 核心创新，支持无限长度 |
| **多轮对话需求收集** | ✅ 已实现 | DialogueManager | 支持LLM动态生成 |
| **生成大纲** | ✅ 已实现 | NovelGenerator | 支持中英文 |
| **按章节生成** | ✅ 已实现 | NovelGenerator | 非流式 |
| **SSE流式生成** | ✅ 已实现 | NovelGenerator + streaming.ts | 实时显示 |
| **用户编辑功能** | ✅ 已实现 | updateChapter() | 版本控制 |
| **17种小说类型** | ✅ 已实现 | Genre enum | 11西方 + 6中国 |
| **类型特定提示词** | ✅ 已实现 | PromptEngine | 详细写作指导 |
| **多LLM支持** | ✅ 已实现 | LLMFactory | Claude, OpenAI, NVIDIA |
| **自定义LLM** | ✅ 已实现 | CustomOpenAILLM | OpenAI兼容API |
| **密码重置** | ✅ 已实现 | auth.py | Token验证 |
| **双语支持** | ✅ 已实现 | i18n + LanguageDetector | 中英文切换 |
| **查询工具** | ✅ 已实现 | services/ | 角色追踪、伏笔等 |
| **Redis缓存** | ✅ 已实现 | ContextManager | 24小时TTL |
| **用户LLM配置** | ✅ 已实现 | users.py + 前端 | 自定义API |
| **发布功能** | ⚠️ 部分实现 | Publication模型 | 社区功能待完善 |

---

## 🛠️ 开发指南

### 添加新小说类型

#### 1. 前端类型定义
**文件**: `frontend/src/types/index.ts`
```typescript
export type Genre =
  | 'fantasy'
  | 'sci_fi'
  | 'your_new_genre'  // 添加新类型
```

#### 2. 前端翻译
**文件**: `frontend/src/lib/i18n.ts`
```typescript
const translations = {
  en: {
    genres: {
      your_new_genre: 'Your New Genre'
    }
  },
  zh: {
    genres: {
      your_new_genre: '你的新类型'
    }
  }
}
```

#### 3. 前端选择器
**文件**: `frontend/src/app/(pages)/novels/create/page.tsx`
```typescript
const GENRES = [
  { value: 'fantasy', label: 'Fantasy' },
  { value: 'your_new_genre', label: 'Your New Genre' },
]
```

#### 4. 后端枚举
**文件**: `backend/app/core/prompt_engine.py`
```python
class Genre(str, Enum):
    YOUR_NEW_GENRE = "your_new_genre"
```

#### 5. 后端提示词
**文件**: `backend/app/core/prompt_engine.py`
```python
GENRE_SYSTEM_PROMPTS: Dict[Genre, str] = {
    Genre.YOUR_NEW_GENRE: """You are an expert in your new genre...""",
}
```

#### 6. 后端指南
**文件**: `backend/app/core/prompt_engine.py`
```python
GENRE_GUIDELINES: Dict[Genre, str] = {
    Genre.YOUR_NEW_GENRE: """Focus on:
- Element 1
- Element 2
""",
}
```

---

### 添加新API端点

#### 1. 后端路由
**文件**: `backend/app/api/v1/your_endpoint.py`
```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter()

@router.post("/your-endpoint")
async def your_endpoint(
    db: AsyncSession = Depends(get_db)
):
    # 实现逻辑
    pass
```

#### 2. 注册路由
**文件**: `backend/app/main.py`
```python
from app.api.v1 import your_endpoint
app.include_router(your_endpoint.router, prefix="/api/v1")
```

#### 3. 前端客户端
**文件**: `frontend/src/lib/api.ts`
```typescript
async yourEndpoint(params: YourParams) {
  const response = await this.client.post('/your-endpoint', params)
  return response.data
}
```

---

### 数据库模型变更

#### 1. 修改模型
**文件**: `backend/app/models/your_model.py`
```python
class YourModel(Base):
    __tablename__ = "your_table"

    new_field = Column(String(255))
```

#### 2. 创建迁移
```bash
cd backend
alembic revision --autogenerate -m "Add new field to YourModel"
```

#### 3. 应用迁移
```bash
alembic upgrade head
```

---

## 📚 技术栈详解

### 后端技术栈

**核心框架**:
- FastAPI 0.104+ - 现代异步Web框架
- Python 3.11+ - 类型注解、异步支持
- SQLAlchemy 2.0+ - 异步ORM
- Alembic - 数据库迁移工具

**数据库**:
- PostgreSQL 15 - 生产数据库
- SQLite - 开发数据库
- Redis 7 - 缓存层

**LLM集成**:
- Anthropic Claude API
- OpenAI API
- NVIDIA API（推荐，免费层）
- 自定义OpenAI兼容API

**认证**:
- JWT (PyJWT)
- bcrypt - 密码哈希
- Python-Jose - JWT处理

**API文档**:
- OpenAPI 3.0
- Swagger UI
- ReDoc

---

### 前端技术栈

**核心框架**:
- Next.js 14 (App Router) - React框架
- React 18+ - UI库
- TypeScript 5+ - 类型安全

**样式**:
- Tailwind CSS 3+ - 实用CSS框架
- shadcn/ui - 高质量组件库
- clsx + tailwind-merge - 类名工具

**状态管理**:
- Zustand - 轻量状态管理

**HTTP客户端**:
- Axios - HTTP请求库

**实时通信**:
- Server-Sent Events (SSE) - 流式生成

**国际化**:
- 自定义i18n系统 - 中英文支持

---

## 🚀 部署指南

### Docker部署（推荐）

#### 1. 配置环境变量
**文件**: `docker/.env`
```env
# LLM API Keys
ANTHROPIC_API_KEY=sk-ant-xxx
OPENAI_API_KEY=sk-xxx
NVIDIA_API_KEY=nvapi-xxx

# Default LLM
DEFAULT_LLM_PROVIDER=nvidia
DEFAULT_LLM_MODEL=qwen/qwen3.5-122b-a10b

# Database
DATABASE_URL=postgresql+asyncpg://inkspire:password@postgres:5432/inkspire
REDIS_URL=redis://redis:6379/0

# Security
SECRET_KEY=your-secret-key
CORS_ORIGINS=http://localhost:3000
```

#### 2. 启动服务
```bash
./docker-start.sh start
```

#### 3. 运行迁移
```bash
./docker-start.sh migrate
```

#### 4. 访问应用
- 前端: http://localhost:3000
- 后端: http://localhost:8000
- API文档: http://localhost:8000/docs

---

### 本地开发

#### 后端
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 设置环境变量
export DATABASE_URL="sqlite+aiosqlite:///./data/inkspire.db"
export ANTHROPIC_API_KEY="your-key"

# 运行迁移
alembic upgrade head

# 启动服务器
uvicorn app.main:app --reload --port 8000
```

#### 前端
```bash
cd frontend
npm install

# 设置环境变量
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# 启动开发服务器
npm run dev
```

---

## 🔍 故障排除

### 常见问题

#### 1. LLM API错误
**问题**: API调用失败
**解决**:
- 检查API密钥是否正确
- 验证API额度是否充足
- 检查网络连接
- 查看后端日志

#### 2. 数据库连接错误
**问题**: 无法连接数据库
**解决**:
- 检查DATABASE_URL是否正确
- 确认PostgreSQL服务运行
- 验证数据库凭据

#### 3. Redis缓存失败
**问题**: Redis连接失败
**影响**: 摘要缓存不工作，但不影响核心功能
**解决**:
- 检查REDIS_URL
- 确认Redis服务运行
- 查看Redis日志

#### 4. 前端401错误
**问题**: 自动跳转登录
**解决**:
- 清除localStorage
- 重新登录
- 检查token有效性

---

## 📈 性能优化

### 已实现的优化

1. **Redis缓存** - 章节摘要缓存24小时
2. **异步数据库** - SQLAlchemy 2.0异步
3. **连接池** - 数据库连接复用
4. **流式生成** - SSE实时输出，改善用户体验
5. **LLM实例缓存** - Factory模式缓存实例

### 待优化项

1. **批量生成** - 一次生成多个章节
2. **后台任务** - Celery任务队列
3. **CDN** - 静态资源分发
4. **数据库索引** - 优化查询性能
5. **前端缓存** - React Query/SWR

---

## 🧪 测试

### 后端测试
```bash
cd backend
pytest tests/
```

### 前端测试
```bash
cd frontend
npm test
```

### E2E测试
```bash
# 使用Playwright或Cypress
npm run test:e2e
```

---

## 📝 更新日志

### v2.0.0 (2026-03-20)
- ✅ 完整的WorkTree文档
- ✅ 17种小说类型支持
- ✅ 查询工具集成
- ✅ 自定义LLM配置
- ✅ 密码重置功能
- ✅ 双语支持完善

### v1.0.0 (2026-03-19)
- ✅ 核心章节摘要机制
- ✅ 多轮对话系统
- ✅ SSE流式生成
- ✅ 基础LLM支持

---

**文档维护**: 本文档应随代码变更及时更新
**问题反馈**: 请在项目issue中提出
**贡献指南**: 欢迎提交PR
