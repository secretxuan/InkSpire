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
  user_responses?: string | null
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

export type WorldSettingType =
  | 'cultivation'
  | 'organization'
  | 'geography'
  | 'magic_system'
  | 'technology'
  | 'culture'
  | 'history'
  | 'economy'
  | 'religion'
  | 'politics'
  | 'other'

export interface CharacterAppearance {
  chapter_number: number
  chapter_title: string | null
  snippet: string
  status: ChapterStatus | string
}

export interface CharacterAppearancesResponse {
  character_name: string
  total_appearances: number
  appearances: CharacterAppearance[]
}

export interface UnpaidForeshadowing {
  id: number
  planted_chapter: number
  description: string
  expected_payoff_chapter: number
  importance: number
  status: string
  is_critical: boolean
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface UnpaidForeshadowingsResponse {
  total: number
  items: UnpaidForeshadowing[]
}

export interface WorldSettingItem {
  id: number
  name: string
  type: WorldSettingType | string
  description: string | null
  details: Record<string, unknown> | null
  first_mentioned_chapter: number | null
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface WorldSettingsResponse {
  total: number
  items: WorldSettingItem[]
}

export interface CharacterListItem {
  id: number
  name: string
  role: string
  first_appearance_chapter: number | null
  character_arc_status?: string | null
  importance_score?: number
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface CharacterListResponse {
  total: number
  items: CharacterListItem[]
}

export interface CharacterRelationshipListItem {
  id: number
  character_id: number
  character_name: string | null
  related_character_id: number
  related_character_name: string | null
  relationship_type: string
  intensity: number
  status: string
  start_chapter: number | null
  end_chapter: number | null
}

export interface CharacterRelationshipListResponse {
  total: number
  items: CharacterRelationshipListItem[]
}

export interface ChapterDependencyListItem {
  id: number
  from_chapter: number
  to_chapter: number
  dependency_type: string
  description: string
  strength: number
  is_resolved: boolean
  resolved_at_chapter: number | null
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface ChapterDependencyListResponse {
  total: number
  items: ChapterDependencyListItem[]
}

export interface TimelineItem {
  id: number
  event_name: string
  event_type: string | null
  description: string | null
  story_time: string | null
  chronological_order: number | null
  chapter_number: number | null
  impact_level: number
}

export interface TimelineResponse {
  total: number
  items: TimelineItem[]
}

export interface StoryManagerDecisionCharacter {
  id: number
  name: string
  role: string
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface StoryManagerDecisionWorldSetting {
  id: number
  name: string
  type: string
  description: string | null
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface StoryManagerDecisionForeshadowing {
  id: number
  description: string
  expected_payoff_chapter: number | null
  importance: number
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface StoryManagerDecisionDependency {
  id: number
  to_chapter: number
  dependency_type: string
  description: string
  source?: string
  decision_status?: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface StoryManagerDecisionResponse {
  chapter_number: number
  characters: StoryManagerDecisionCharacter[]
  world_settings: StoryManagerDecisionWorldSetting[]
  foreshadowings: StoryManagerDecisionForeshadowing[]
  dependencies: StoryManagerDecisionDependency[]
}

export interface StoryManagerDecisionLogItem {
  entity_type: 'character' | 'world_setting' | 'foreshadowing' | 'dependency'
  entity_id: number
  title: string
  chapter_number: number | null
  source: string
  decision_status: string
  decision_created_at?: string | null
  decision_updated_at?: string | null
}

export interface StoryManagerDecisionLogResponse {
  total: number
  items: StoryManagerDecisionLogItem[]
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
