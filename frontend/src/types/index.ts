// User types
export interface User {
  id: number
  username: string
  email: string
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
}

// Novel types
export type NovelStatus = 'idea' | 'dialogue' | 'outlining' | 'writing' | 'completed' | 'published'

export type Genre =
  | 'fantasy'
  | 'sci_fi'
  | 'mystery'
  | 'romance'
  | 'thriller'
  | 'horror'
  | 'historical_fiction'
  | 'literary_fiction'
  | 'young_adult'
  | 'adventure'
  | 'general_fiction'
  // 中国小说类型
  | 'wuxia'  // 武侠
  | 'xianxia'  // 修仙
  | 'xuanhuan'  // 玄幻
  | 'shuangwen'  // 爽文
  | 'dushi'  // 都市
  | 'lishi'  // 历史（中国风）

export interface Novel {
  id: number
  user_id: number
  title: string | null
  genre: Genre | null
  original_idea: string
  status: NovelStatus
  created_at: string
  updated_at: string
}

export interface NovelCreate {
  title?: string
  genre?: Genre
  original_idea: string
}

// Outline types
export interface Outline {
  id: number
  novel_id: number
  content: string
  total_chapters: number
  created_at: string
  updated_at: string
}

// Chapter types
export type ChapterStatus = 'pending' | 'generating' | 'completed' | 'failed'

export interface Chapter {
  id: number
  novel_id: number
  chapter_number: number
  title: string | null
  content: string | null
  summary: string | null
  word_count: number
  status: ChapterStatus
  version: number
  created_at: string
  updated_at: string
}

// Generation types
export interface GenerationRequest {
  llm_provider?: string
  target_word_count?: number
  additional_instructions?: string
}

export interface GenerationTask {
  id: number
  novel_id: number
  chapter_id: number | null
  task_type: 'outline' | 'chapter' | 'summary'
  status: 'pending' | 'processing' | 'completed' | 'failed'
  llm_provider: string | null
  llm_model: string | null
  tokens_used: number
  error_message: string | null
  started_at: string | null
  completed_at: string | null
  created_at: string
}

// Dialogue types
export interface DialogueMessage {
  question: string
  answer: string
}

export interface DialogueResponse {
  follow_up_question: string | null
  dialogue_complete: boolean
}

// SSE types
export interface StreamChunk {
  chunk: string
  status?: 'complete' | 'error'
  error?: string
}
