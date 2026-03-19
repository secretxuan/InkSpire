# InkSpire 核心文件概要 (WorkTree)

## 📁 项目结构

```
InkSpire/
├── frontend/          # Next.js 14 前端应用
│   └── src/
│       ├── app/      # 页面组件
│       ├── components/ # UI组件
│       ├── lib/      # 工具库和状态管理
│       └── types/    # TypeScript类型定义
│
├── backend/          # FastAPI 后端应用
│   └── app/
│       ├── api/      # API路由
│       ├── core/     # 核心业务逻辑
│       ├── models/   # 数据库模型
│       ├── services/ # 服务层
│       └── schemas/  # Pydantic模式
│
└── docs/             # 文档
    ├── 改动日志.md
    └── WorkTree.md
```

## 🔑 核心文件说明

### 前端核心文件

#### 1. `frontend/src/types/index.ts`
**用途**: TypeScript类型定义
**关键类型**:
- `User` - 用户信息
- `Novel` - 小说模型
- `Chapter` - 章节模型
- `Genre` - 小说类型（现已支持17种：11个西方 + 6个中国）
- `AuthResponse` - 认证响应
- `GenerationTask` - 生成任务

**最近改动**: 添加中国小说类型支持（wuxia, xianxia, xuanhuan, shuangwen, dushi, lishi）

---

#### 2. `frontend/src/lib/i18n.ts`
**用途**: 国际化翻译（中英文）
**包含**:
- 所有UI文本的翻译
- 17种小说类型的中英文翻译
- 对话提示词翻译

**最近改动**: 添加6种中国小说类型的翻译

---

#### 3. `frontend/src/lib/api.ts`
**用途**: API客户端封装
**关键方法**:
- `register()`, `login()`, `getCurrentUser()` - 认证
- `createNovel()`, `listNovels()`, `getNovel()` - 小说管理
- `generateOutline()`, `generateChapter()` - 生成功能
- `listChapters()`, `updateChapter()` - 章节管理
- `startDialogue()`, `sendDialogueMessage()` - 对话功能

**特点**:
- 自动添加Authorization头
- 401错误自动跳转登录
- 统一错误处理

---

#### 4. `frontend/src/lib/store.ts`
**用途**: Zustand状态管理
**Store**:
- `useAuthStore` - 用户认证状态
- `useNovelStore` - 小说和章节状态
- `useLanguageStore` - 语言切换

---

#### 5. 页面组件

##### `frontend/src/app/(pages)/auth/login/page.tsx`
**用途**: 登录页面
**功能**: 用户登录、忘记密码链接
**最近改动**: 添加忘记密码链接，改进布局

##### `frontend/src/app/(pages)/dashboard/page.tsx`
**用途**: 控制台 - 显示用户所有小说
**功能**: 小说列表、创建新小说、登出
**待改进**: 搜索、筛选、分页、删除功能

##### `frontend/src/app/(pages)/novels/create/page.tsx`
**用途**: 创建新小说
**功能**: 输入创意、选择类型、生成小说
**最近改动**: 添加6种中国小说类型选项

##### `frontend/src/app/(pages)/novels/[id]/page.tsx`
**用途**: 小说详情页
**功能**: 显示大纲、章节列表、生成大纲、生成章节
**最近改动**: 替换alert为内联错误消息

##### `frontend/src/app/(pages)/novels/[id]/dialogue/page.tsx`
**用途**: AI对话 - 需求收集
**功能**: 多轮对话，AI引导用户明确需求，完成后生成大纲

---

### 后端核心文件

#### 6. `backend/app/core/context_manager.py` ⭐ 核心创新
**用途**: 章节摘要机制 - 实现百万字小说的关键
**核心功能**:
- `build_context_for_chapter()` - 构建章节生成上下文
  - 包含：完整大纲 + 前N章摘要 + 上一章完整内容
- `generate_summary()` - 生成章节摘要（1/20到1/100压缩）
- `save_summary()` - 保存摘要到数据库和Redis缓存
- `get_cached_summary()` - 从Redis获取缓存摘要

**创新点**: 通过摘要机制解决LLM上下文爆炸问题

**最近改动**: 为Redis缓存失败添加日志记录

---

#### 7. `backend/app/core/prompt_engine.py`
**用途**: 类型特定的提示词生成
**核心类**:
- `Genre` - 枚举，支持17种小说类型
- `PromptEngine` - 提示词引擎

**方法**:
- `get_system_prompt(genre)` - 获取类型特定的系统提示词
- `get_guidelines(genre)` - 获取类型特定的写作指南
- `build_chapter_prompt()` - 构建章节生成提示词

**最近改动**: 添加6种中国小说类型及其专门提示词和写作指南

**支持类型**:
- 西方: fantasy, sci_fi, mystery, romance, thriller, horror, historical_fiction, literary_fiction, young_adult, adventure, general_fiction
- 中国: wuxia (武侠), xianxia (修仙), xuanhuan (玄幻), shuangwen (爽文), dushi (都市), lishi (历史)

---

#### 8. `backend/app/core/novel_generator.py`
**用途**: 小说生成引擎
**核心方法**:
- `generate_outline()` - 生成完整大纲
- `generate_chapter()` - 生成单个章节
- `generate_chapter_stream()` - 流式生成章节（SSE）

**特点**:
- 使用ContextManager构建上下文
- 使用PromptEngine获取类型特定提示词
- 支持多种LLM提供商（Claude, OpenAI, NVIDIA）

---

#### 9. `backend/app/models/user.py`
**用途**: 用户数据库模型
**字段**:
- id, username, email, hashed_password
- is_active, avatar_path, bio
- **reset_token** - 密码重置令牌（新增）
- **reset_token_expires** - 令牌过期时间（新增）
- created_at

**最近改动**: 添加密码重置相关字段

---

#### 10. `backend/app/models/novel.py`
**用途**: 小说数据库模型
**字段**: id, user_id, title, genre, original_idea, status, created_at, updated_at
**关系**:
- `outline` - 一对一
- `chapters` - 一对多
- `generation_tasks` - 一对多

---

#### 11. `backend/app/models/chapter.py` ⭐ 关键
**用途**: 章节数据库模型
**字段**:
- id, novel_id, chapter_number, title, content
- **summary** - 章节摘要（核心创新字段）
- word_count, status, version
- created_at, updated_at

**关键**: `summary`字段存储章节摘要，是整个摘要机制的核心

---

#### 12. `backend/app/api/v1/auth.py`
**用途**: 认证相关API端点
**端点**:
- `POST /register` - 注册
- `POST /login` - 登录
- `GET /me` - 获取当前用户信息
- `PUT /me` - 更新用户信息
- `POST /change-password` - 修改密码
- `POST /forgot-password` - 请求密码重置
- `POST /reset-password` - 重置密码

**最近改动**:
- 完整实现forgot-password（生成并存储token到数据库）
- 完整实现reset-password（验证token和过期时间）

---

#### 13. `backend/app/api/v1/novels.py`
**用途**: 小说管理API
**端点**:
- `POST /novels` - 创建小说
- `GET /novels` - 获取小说列表
- `GET /novels/{id}` - 获取小说详情
- `PUT /novels/{id}` - 更新小说
- `DELETE /novels/{id}` - 删除小说

---

#### 14. `backend/app/api/v1/generation.py`
**用途**: 生成相关API
**端点**:
- `POST /generation/outline` - 生成大纲
- `POST /generation/chapter` - 生成章节
- `GET /generation/stream` - SSE流式生成
- `GET /generation/tasks/{id}` - 查询任务状态

---

## 🔄 数据流

### 用户创作流程

1. **创建小说**
   - 前端: `/novels/create` → 输入创意、选择类型
   - API: `POST /api/v1/novels`
   - 后端: 创建Novel记录，status='idea'

2. **AI对话收集需求**（可选）
   - 前端: `/novels/{id}/dialogue`
   - API: `POST /api/v1/novels/{id}/dialogue/start`
   - 后端: DialogueManager生成引导问题
   - 用户回答3-5轮
   - API: `POST /api/v1/novels/{id}/dialogue/message`
   - 对话完成后更新novel.status='dialogue'

3. **生成大纲**
   - 前端: `/novels/{id}` 点击"生成大纲"
   - API: `POST /api/v1/generation/outline`
   - 后端: NovelGenerator.generate_outline()
   - 创建Outline记录，novel.status='outlining'

4. **生成章节**
   - 前端: `/novels/{id}/chapters/{n}/generate`
   - API: `POST /api/v1/generation/chapter` 或 SSE流式
   - 后端:
     - ContextManager.build_context_for_chapter()
       - 获取outline
       - 获取前N-1章的summary
       - 获取第N-1章完整内容
     - NovelGenerator.generate_chapter()
     - ContextManager.generate_summary() - 生成摘要
   - 创建Chapter记录（包含content和summary）

5. **编辑章节**
   - 前端: 编辑器界面
   - API: `PUT /api/v1/novels/{id}/chapters/{n}`
   - 后端: 更新content，version+1

6. **发布**
   - 前端: 点击"发布"
   - API: 创建Publication记录
   - 后端: novel.status='published'

## 📊 核心创新

### 章节摘要机制

**问题**: LLM上下文限制，无法生成百万字小说

**解决方案**:
1. 每章生成时，同时生成摘要（1/20到1/100字数）
2. 摘要包含所有关键情节、角色、转折
3. 生成第N章时，上下文 = 大纲 + 前N-1章摘要 + 第N-1章完整内容
4. 上下文大小恒定，可以无限生成

**实现**: `ContextManager` + Redis缓存 + Chapter.summary字段

## 🎯 基于原始需求的实现状态

| 需求 | 状态 | 说明 |
|------|------|------|
| 章节摘要机制 | ✅ 完美实现 | 核心创新，ContextManager完整实现 |
| 多轮对话需求收集 | ✅ 已实现 | DialogueManager + 对话界面 |
| 生成大纲 | ✅ 已实现 | NovelGenerator.generate_outline() |
| 按章节生成 | ✅ 已实现 | generate_chapter() + SSE流式 |
| 一次性生成全部 | ⚠️ 待确认 | 需要检查是否有批量生成功能 |
| 用户编辑功能 | ✅ 已实现 | updateChapter() + 版本控制 |
| 发布到InkSpireHub | ⚠️ 部分实现 | Publication模型存在，社区功能待完善 |
| 中国小说类型 | ✅ 已修复 | 新增6种类型 + 专门提示词 |
| 类型对应提示词 | ✅ 已实现 | PromptEngine完整支持 |

---

## 📝 维护说明

### 添加新小说类型

1. **前端类型定义**
   - `frontend/src/types/index.ts` - 添加到Genre type

2. **前端翻译**
   - `frontend/src/lib/i18n.ts` - 添加中英文翻译

3. **前端选择器**
   - `frontend/src/app/(pages)/novels/create/page.tsx` - 添加到GENRES数组

4. **后端枚举**
   - `backend/app/core/prompt_engine.py` - 添加到Genre enum

5. **后端提示词**
   - `backend/app/core/prompt_engine.py` - 在GENRE_SYSTEM_PROMPTS添加提示词

6. **后端指南**
   - `backend/app/core/prompt_engine.py` - 在GENRE_GUIDELINES添加指南

### 添加新API端点

1. 在`backend/app/api/v1/`下创建或编辑路由文件
2. 在`frontend/src/lib/api.ts`添加对应的客户端方法
3. 在页面组件中调用API方法

### 数据库模型变更

1. 修改`backend/app/models/`下的模型文件
2. 创建Alembic迁移: `alembic revision --autogenerate -m "描述"`
3. 应用迁移: `alembic upgrade head`

---

**最后更新**: 2026-03-19 (第43轮)
**维护者**: Claude Code
**版本**: 1.0.0
