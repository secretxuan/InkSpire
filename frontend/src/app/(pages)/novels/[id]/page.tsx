'use client'

import { useCallback, useEffect, useState, useRef } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useAuthStore, useLanguageStore, useNovelStore } from '@/lib/store'
import { Chapter, CharacterListItem, CharacterRelationshipListItem, ChapterDependencyListItem, UnpaidForeshadowing, WorldSettingItem, WorldSettingType } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Select } from '@/components/ui/select'
import { ArrowLeft, BookOpen, Check, FileText, Loader2, MessageSquare, Sparkles, X } from 'lucide-react'

export default function NovelDetailPage({ params }: { params: { id: string } }) {
  const router = useRouter()
  const { user, isInitialized } = useAuthStore()
  const { language } = useLanguageStore()
  const { currentNovel, setCurrentNovel } = useNovelStore()
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [featureStats, setFeatureStats] = useState({
    worldSettings: 0,
    timelineEvents: 0,
    unpaidForeshadowings: 0,
    loaded: false,
  })
  const [characters, setCharacters] = useState<CharacterListItem[]>([])
  const [worldSettings, setWorldSettings] = useState<WorldSettingItem[]>([])
  const [dependencies, setDependencies] = useState<ChapterDependencyListItem[]>([])
  const [unpaidForeshadowings, setUnpaidForeshadowings] = useState<UnpaidForeshadowing[]>([])
  const [relationships, setRelationships] = useState<CharacterRelationshipListItem[]>([])

  const [characterName, setCharacterName] = useState('')
  const [characterRole, setCharacterRole] = useState('supporting')
  const [firstAppearanceChapter, setFirstAppearanceChapter] = useState('')

  const [worldName, setWorldName] = useState('')
  const [worldType, setWorldType] = useState('history')
  const [worldDescription, setWorldDescription] = useState('')

  const [foreshadowChapter, setForeshadowChapter] = useState('')
  const [foreshadowExpected, setForeshadowExpected] = useState('')
  const [foreshadowDescription, setForeshadowDescription] = useState('')
  const [foreshadowHint, setForeshadowHint] = useState('')

  const [depFromChapter, setDepFromChapter] = useState('')
  const [depToChapter, setDepToChapter] = useState('')
  const [depType, setDepType] = useState('foreshadow')
  const [depDescription, setDepDescription] = useState('')

  const [relationshipCharId, setRelationshipCharId] = useState('')
  const [relationshipRelatedId, setRelationshipRelatedId] = useState('')
  const [relationshipType, setRelationshipType] = useState('ally')
  const [decisionActionKey, setDecisionActionKey] = useState<string | null>(null)
  const hasInitializedRef = useRef(false)

  const novelId = parseInt(params.id)
  const isZh = language === 'zh'

  const getErrorMessage = (err: unknown, fallback: string): string => {
    if (err && typeof err === 'object') {
      const obj = err as { userMessage?: string; message?: string; response?: { status?: number; data?: { detail?: string } } }
      return obj.userMessage || obj.message || fallback
    }
    return fallback
  }

  const loadNovel = useCallback(async () => {
    try {
      const novel = await api.getNovel(novelId)
      setCurrentNovel(novel)
    } catch (error: unknown) {
      console.error('Failed to load novel:', error)
      const errorMessage = getErrorMessage(error, 'Failed to load novel')
      console.error('Error details:', errorMessage)
      router.push('/dashboard')
    } finally {
      setLoading(false)
    }
  }, [novelId, router, setCurrentNovel])

  const loadChapters = useCallback(async () => {
    try {
      const data = await api.listChapters(novelId)
      setChapters(data)
    } catch (error: unknown) {
      console.error('Failed to load chapters:', error)
      const errorMessage = getErrorMessage(error, 'Failed to load chapters')
      console.error('Error details:', errorMessage)
    }
  }, [novelId])

  const loadFeatureStats = useCallback(async () => {
    try {
      const [worldSettingsResult, timelineResult, foreshadowingsResult] = await Promise.allSettled([
        api.getWorldSettings(novelId),
        api.getTimeline(novelId),
        api.getUnpaidForeshadowings(novelId),
      ])

      setFeatureStats({
        worldSettings: worldSettingsResult.status === 'fulfilled' ? worldSettingsResult.value.total : 0,
        timelineEvents: timelineResult.status === 'fulfilled' ? timelineResult.value.total : 0,
        unpaidForeshadowings: foreshadowingsResult.status === 'fulfilled' ? foreshadowingsResult.value.total : 0,
        loaded: true,
      })
    } catch (error: unknown) {
      console.error('Failed to load feature stats:', error)
      setFeatureStats((prev) => ({ ...prev, loaded: true }))
    }
  }, [novelId])

  const loadStoryManagerData = useCallback(async () => {
    try {
      const [charactersResult, worldSettingsResult, dependenciesResult, foreshadowingsResult, relationshipsResult] = await Promise.allSettled([
        api.getCharacters(novelId),
        api.getWorldSettings(novelId),
        api.getChapterDependencies(novelId, true),
        api.getUnpaidForeshadowings(novelId),
        api.getCharacterRelationships(novelId),
      ])

      if (charactersResult.status === 'fulfilled') {
        setCharacters(charactersResult.value.items)
      }
      if (worldSettingsResult.status === 'fulfilled') {
        setWorldSettings(worldSettingsResult.value.items)
      }
      if (dependenciesResult.status === 'fulfilled') {
        setDependencies(dependenciesResult.value.items)
      }
      if (foreshadowingsResult.status === 'fulfilled') {
        setUnpaidForeshadowings(foreshadowingsResult.value.items)
      }
      if (relationshipsResult.status === 'fulfilled') {
        setRelationships(relationshipsResult.value.items)
      }
    } catch (err) {
      console.error('Failed to load story manager data', err)
    }
  }, [novelId])

  useEffect(() => {
    const checkAuth = async () => {
      // Wait for auth state to be initialized
      if (!isInitialized) {
        return
      }

      // Only redirect to login if initialized and no user
      if (!user) {
        router.push('/auth/login')
        return
      }

      // Prevent multiple initializations (React 18 Strict Mode double-render)
      if (hasInitializedRef.current) {
        return
      }

      await Promise.all([loadNovel(), loadChapters(), loadFeatureStats(), loadStoryManagerData()])
      hasInitializedRef.current = true
    }
    checkAuth()
  }, [isInitialized, user, router, loadNovel, loadChapters, loadFeatureStats, loadStoryManagerData])

  const toChapterNumber = (raw: string): number | undefined => {
    const n = parseInt(raw, 10)
    return Number.isFinite(n) && n > 0 ? n : undefined
  }

  const handleCreateCharacter = async () => {
    if (!characterName.trim()) {
      setError('Character name is required')
      return
    }
    try {
      setSaving(true)
      await api.createCharacter(novelId, {
        name: characterName.trim(),
        role: characterRole as 'protagonist' | 'antagonist' | 'supporting' | 'minor' | 'cameo',
        first_appearance_chapter: toChapterNumber(firstAppearanceChapter),
      })
      setCharacterName('')
      setFirstAppearanceChapter('')
      await loadStoryManagerData()
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to create character'))
    } finally {
      setSaving(false)
    }
  }

  const handleCreateWorldSetting = async () => {
    if (!worldName.trim()) {
      setError('World setting name is required')
      return
    }
    try {
      setSaving(true)
      await api.createWorldSetting(novelId, {
        name: worldName.trim(),
        type: worldType as WorldSettingType,
        description: worldDescription.trim() || undefined,
      })
      setWorldName('')
      setWorldDescription('')
      await loadFeatureStats()
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to create world setting'))
    } finally {
      setSaving(false)
    }
  }

  const handleCreateForeshadowing = async () => {
    if (!foreshadowDescription.trim() || !toChapterNumber(foreshadowChapter)) {
      setError('Foreshadow chapter and description are required')
      return
    }
    try {
      setSaving(true)
      await api.createForeshadowing(novelId, {
        planted_chapter: toChapterNumber(foreshadowChapter)!,
        description: foreshadowDescription.trim(),
        expected_payoff_chapter: toChapterNumber(foreshadowExpected),
        payoff_hint: foreshadowHint.trim() || undefined,
      })
      setForeshadowChapter('')
      setForeshadowExpected('')
      setForeshadowDescription('')
      setForeshadowHint('')
      await Promise.all([loadFeatureStats(), loadStoryManagerData()])
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to create foreshadowing'))
    } finally {
      setSaving(false)
    }
  }

  const handlePayoffForeshadowing = async (foreshadowingId: number) => {
    const currentChapter = chapters.length > 0 ? chapters[chapters.length - 1].chapter_number : 1
    try {
      setSaving(true)
      await api.payoffForeshadowing(novelId, foreshadowingId, {
        payoff_chapter: currentChapter,
        payoff_description: 'Manually paid off from dashboard',
      })
      await Promise.all([loadFeatureStats(), loadStoryManagerData()])
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to mark payoff'))
    } finally {
      setSaving(false)
    }
  }

  const handleCreateDependency = async () => {
    const fromChapter = toChapterNumber(depFromChapter)
    const toChapter = toChapterNumber(depToChapter)
    if (!fromChapter || !toChapter || !depDescription.trim()) {
      setError('Dependency requires from chapter, to chapter, and description')
      return
    }
    try {
      setSaving(true)
      await api.createChapterDependency(novelId, {
        from_chapter: fromChapter,
        to_chapter: toChapter,
        dependency_type: depType as 'foreshadow' | 'character_arc' | 'plot_continuity' | 'setting' | 'callback' | 'continuation',
        description: depDescription.trim(),
      })
      setDepFromChapter('')
      setDepToChapter('')
      setDepDescription('')
      await loadStoryManagerData()
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to create dependency'))
    } finally {
      setSaving(false)
    }
  }

  const handleResolveDependency = async (dependencyId: number) => {
    const currentChapter = chapters.length > 0 ? chapters[chapters.length - 1].chapter_number : 1
    try {
      setSaving(true)
      await api.resolveDependency(novelId, dependencyId, {
        resolved_at_chapter: currentChapter,
      })
      await loadStoryManagerData()
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to resolve dependency'))
    } finally {
      setSaving(false)
    }
  }

  const handleCreateRelationship = async () => {
    const source = parseInt(relationshipCharId, 10)
    const target = parseInt(relationshipRelatedId, 10)
    if (!source || !target || source === target) {
      setError('Please select two different characters for relationship')
      return
    }
    try {
      setSaving(true)
      await api.createCharacterRelationship(novelId, {
        character_id: source,
        related_character_id: target,
        relationship_type: relationshipType,
      })
      setRelationshipCharId('')
      setRelationshipRelatedId('')
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to create relationship'))
    } finally {
      setSaving(false)
    }
  }

  const handleDecisionAction = async (
    entityType: 'character' | 'world_setting' | 'foreshadowing' | 'dependency',
    entityId: number,
    action: 'accept' | 'reject'
  ) => {
    const key = `${action}:${entityType}:${entityId}`
    setDecisionActionKey(key)
    try {
      if (action === 'accept') {
        await api.acceptStoryManagerDecision(novelId, entityType, entityId)
      } else {
        await api.rejectStoryManagerDecision(novelId, entityType, entityId)
      }
      await Promise.all([loadStoryManagerData(), loadFeatureStats()])
      setError('')
    } catch (e: unknown) {
      setError(getErrorMessage(e, 'Failed to update decision status'))
    } finally {
      setDecisionActionKey(null)
    }
  }

  const handleGenerateOutline = async () => {
    if (!currentNovel) return

    setError('')
    setGenerating(true)
    try {
      // Get user responses if available
      const userResponses = currentNovel.user_responses ? JSON.parse(currentNovel.user_responses) : undefined
      await api.generateOutline(novelId, userResponses)
      await loadNovel()
    } catch (error: unknown) {
      console.error('Failed to generate outline:', error)
      let errorMessage = getErrorMessage(error, 'Failed to generate outline. Please try again.')

      // Handle specific error cases
      if (error && typeof error === 'object') {
        const response = (error as { response?: { status?: number; data?: { detail?: string } } }).response
        if (response?.status === 400) {
          const detail = response?.data?.detail
          if (detail === 'Outline already exists for this novel') {
            errorMessage = 'Outline already exists. Please click View Outline to see it.'
          }
        }
      }

      setError(errorMessage)
      // Auto-clear error after 5 seconds
      setTimeout(() => setError(''), 5000)
    } finally {
      setGenerating(false)
    }
  }

  const handleStartDialogue = async () => {
    router.push(`/novels/${novelId}/dialogue`)
  }

  const handleGenerateChapter = async (chapterNumber: number) => {
    router.push(`/novels/${novelId}/chapters/${chapterNumber}/generate`)
  }

  // Calculate word count (handles both Chinese and English)
  const calculateWordCount = (text: string): number => {
    const chineseChars = (text.match(/[\u4e00-\u9fff]/g) || []).length
    const englishWords = (text.match(/[a-zA-Z]+/g) || []).length
    return chineseChars + englishWords
  }

  const sourceLabel = (source?: string) => {
    if (source === 'ai') return isZh ? 'AI' : 'AI'
    return isZh ? '手动' : 'Manual'
  }

  const sourceClassName = (source?: string) => {
    return source === 'ai' ? 'bg-blue-100 text-blue-700' : 'bg-slate-100 text-slate-700'
  }

  const decisionStatusLabel = (status?: string) => {
    if (status === 'accepted') return isZh ? '已接受' : 'Accepted'
    if (status === 'rejected') return isZh ? '已撤销' : 'Rejected'
    return isZh ? '待确认' : 'Pending'
  }

  const decisionStatusClassName = (status?: string) => {
    if (status === 'accepted') return 'bg-green-100 text-green-700'
    if (status === 'rejected') return 'bg-red-100 text-red-700'
    return 'bg-amber-100 text-amber-700'
  }

  const renderDecisionActions = (
    entityType: 'character' | 'world_setting' | 'foreshadowing' | 'dependency',
    entityId: number,
    decisionStatus?: string
  ) => {
    if (decisionStatus !== 'pending') {
      return null
    }

    const acceptKey = `accept:${entityType}:${entityId}`
    const rejectKey = `reject:${entityType}:${entityId}`
    const isAccepting = decisionActionKey === acceptKey
    const isRejecting = decisionActionKey === rejectKey
    const isWorking = isAccepting || isRejecting

    return (
      <div className="flex gap-2 mt-1">
        <Button
          size="sm"
          variant="outline"
          disabled={isWorking || saving}
          onClick={() => handleDecisionAction(entityType, entityId, 'accept')}
        >
          {isAccepting ? <Loader2 className="h-3 w-3 animate-spin mr-1" /> : <Check className="h-3 w-3 mr-1" />}
          {isZh ? '接受' : 'Accept'}
        </Button>
        <Button
          size="sm"
          variant="outline"
          disabled={isWorking || saving}
          onClick={() => handleDecisionAction(entityType, entityId, 'reject')}
        >
          {isRejecting ? <Loader2 className="h-3 w-3 animate-spin mr-1" /> : <X className="h-3 w-3 mr-1" />}
          {isZh ? '撤销' : 'Reject'}
        </Button>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-muted-foreground">Loading...</p>
        </div>
      </div>
    )
  }

  if (!currentNovel) {
    return null
  }

  const hasOutline = currentNovel.status !== 'idea' && currentNovel.status !== 'dialogue'

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <Link href="/dashboard" className="flex items-center text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="mr-2 h-4 w-4" />
            {isZh ? '返回仪表盘' : 'Back to Dashboard'}
          </Link>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        {/* Error message */}
        {error && (
          <div className="mb-6 bg-destructive/10 text-destructive px-4 py-3 rounded-md border border-destructive/20">
            <div className="flex items-center gap-2">
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
              <span>{error}</span>
            </div>
          </div>
        )}

        {/* Novel header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">{currentNovel.title || (isZh ? '无标题小说' : 'Untitled Novel')}</h1>
          <p className="text-muted-foreground mb-4">
            <span className="capitalize">{currentNovel.genre || (isZh ? '综合小说' : 'General Fiction')}</span>
            <span className="mx-2">•</span>
            <span className="capitalize">{currentNovel.status}</span>
          </p>
          <p className="text-sm">{currentNovel.original_idea}</p>
        </div>

        {/* Actions */}
        <div className="grid gap-4 md:grid-cols-3 mb-8">
          {!hasOutline ? (
            <>
              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <MessageSquare className="h-5 w-5" />
                    {isZh ? '完善创意' : 'Clarify Idea'}
                  </CardTitle>
                  <CardDescription>{isZh ? '回答问题以细化故事设定' : 'Answer questions to refine your story concept'}</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button onClick={handleStartDialogue} className="w-full">
                    {isZh ? '开始对话' : 'Start Dialogue'}
                  </Button>
                </CardContent>
              </Card>

              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <FileText className="h-5 w-5" />
                    {isZh ? '生成大纲' : 'Generate Outline'}
                  </CardTitle>
                  <CardDescription>{isZh ? '生成按章节拆分的详细大纲' : 'Create a detailed chapter-by-chapter outline'}</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button onClick={handleGenerateOutline} disabled={generating} className="w-full">
                    {generating ? (isZh ? '生成中...' : 'Generating...') : (isZh ? '立即生成' : 'Generate Now')}
                  </Button>
                </CardContent>
              </Card>
            </>
          ) : (
            <>
              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <FileText className="h-5 w-5" />
                    {isZh ? '查看大纲' : 'View Outline'}
                  </CardTitle>
                  <CardDescription>
                    {isZh ? '查看并管理你的小说大纲' : 'Review and manage your novel outline'}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Link href={`/novels/${novelId}/outline`} className="block">
                    <Button className="w-full">
                      {isZh ? '查看大纲' : 'View Outline'}
                    </Button>
                  </Link>
                </CardContent>
              </Card>

              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <Sparkles className="h-5 w-5" />
                    {isZh ? '生成下一章' : 'Generate Next Chapter'}
                  </CardTitle>
                  <CardDescription>
                    {isZh ? '使用 AI 继续创作你的小说' : 'Continue writing your novel with AI assistance'}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Button
                    onClick={() => handleGenerateChapter(chapters.length + 1)}
                    className="w-full"
                  >
                    {isZh ? `生成第 ${chapters.length + 1} 章` : `Generate Chapter ${chapters.length + 1}`}
                  </Button>
                </CardContent>
              </Card>
            </>
          )}
        </div>

        {featureStats.loaded && (
          <div className="grid gap-4 md:grid-cols-3 mb-8">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '世界观设定' : 'World Settings'}</CardTitle>
                <CardDescription>{isZh ? '可用于一致性校验的设定数据' : 'Consistency data available for this novel'}</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold">{featureStats.worldSettings}</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '时间线事件' : 'Timeline Events'}</CardTitle>
                <CardDescription>{isZh ? '已追踪的关键时间锚点' : 'Tracked chronological anchors'}</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold">{featureStats.timelineEvents}</p>
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '未回收伏笔' : 'Unpaid Foreshadowings'}</CardTitle>
                <CardDescription>{isZh ? '可能尚未回收的剧情钩子' : 'Potential unresolved plot hooks'}</CardDescription>
              </CardHeader>
              <CardContent>
                <p className="text-3xl font-bold">{featureStats.unpaidForeshadowings}</p>
              </CardContent>
            </Card>
          </div>
        )}

        <div className="mb-8">
          <h2 className="text-2xl font-bold mb-4">{isZh ? '故事管理' : 'Story Manager'}</h2>
          <div className="grid gap-4 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '创建角色' : 'Create Character'}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Input value={characterName} onChange={(e) => setCharacterName(e.target.value)} placeholder={isZh ? '角色名' : 'Character name'} />
                <div className="grid grid-cols-2 gap-3">
                  <Select
                    value={characterRole}
                    onChange={setCharacterRole}
                    options={[
                      { value: 'protagonist', label: isZh ? '主角' : 'Protagonist' },
                      { value: 'antagonist', label: isZh ? '反派' : 'Antagonist' },
                      { value: 'supporting', label: isZh ? '配角' : 'Supporting' },
                      { value: 'minor', label: isZh ? '次要角色' : 'Minor' },
                      { value: 'cameo', label: isZh ? '龙套' : 'Cameo' },
                    ]}
                  />
                  <Input
                    type="number"
                    min={1}
                    value={firstAppearanceChapter}
                    onChange={(e) => setFirstAppearanceChapter(e.target.value)}
                    placeholder={isZh ? '首次出场章节' : 'First chapter'}
                  />
                </div>
                <Button onClick={handleCreateCharacter} disabled={saving} className="w-full">{isZh ? '保存角色' : 'Save Character'}</Button>
                <div className="space-y-2">
                  {characters.slice(0, 5).map((item) => (
                    <div key={item.id} className="border rounded-md p-2 text-sm">
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <p className="font-medium line-clamp-1">
                          {item.name}
                          <span className="text-muted-foreground"> ({item.role})</span>
                          {typeof item.importance_score === 'number' ? ` · ${isZh ? '重要度' : 'Importance'} ${item.importance_score}` : ''}
                        </p>
                        <div className="flex items-center gap-1">
                          <span className={`px-2 py-0.5 rounded text-xs ${sourceClassName(item.source)}`}>
                            {sourceLabel(item.source)}
                          </span>
                          <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                            {decisionStatusLabel(item.decision_status)}
                          </span>
                        </div>
                      </div>
                      {renderDecisionActions('character', item.id, item.decision_status)}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '创建世界观设定' : 'Create World Setting'}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Input value={worldName} onChange={(e) => setWorldName(e.target.value)} placeholder={isZh ? '设定名称' : 'Setting name'} />
                <Select
                  value={worldType}
                  onChange={setWorldType}
                  options={[
                    { value: 'cultivation', label: isZh ? '修炼体系' : 'Cultivation' },
                    { value: 'organization', label: isZh ? '组织势力' : 'Organization' },
                    { value: 'geography', label: isZh ? '地理环境' : 'Geography' },
                    { value: 'magic_system', label: isZh ? '魔法体系' : 'Magic System' },
                    { value: 'technology', label: isZh ? '科技水平' : 'Technology' },
                    { value: 'culture', label: isZh ? '文化习俗' : 'Culture' },
                    { value: 'history', label: isZh ? '历史背景' : 'History' },
                    { value: 'economy', label: isZh ? '经济体系' : 'Economy' },
                    { value: 'religion', label: isZh ? '宗教信仰' : 'Religion' },
                    { value: 'politics', label: isZh ? '政治体系' : 'Politics' },
                    { value: 'other', label: isZh ? '其他' : 'Other' },
                  ]}
                />
                <Textarea value={worldDescription} onChange={(e) => setWorldDescription(e.target.value)} placeholder={isZh ? '设定描述' : 'Description'} />
                <Button onClick={handleCreateWorldSetting} disabled={saving} className="w-full">{isZh ? '保存设定' : 'Save Setting'}</Button>
                <div className="space-y-2">
                  {worldSettings.slice(0, 3).map((item) => (
                    <div key={item.id} className="border rounded-md p-2 text-sm">
                      <div className="flex items-center justify-between gap-2 flex-wrap">
                        <p className="font-medium line-clamp-1">{item.name} [{item.type}]</p>
                        <div className="flex items-center gap-1">
                          <span className={`px-2 py-0.5 rounded text-xs ${sourceClassName(item.source)}`}>
                            {sourceLabel(item.source)}
                          </span>
                          <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                            {decisionStatusLabel(item.decision_status)}
                          </span>
                        </div>
                      </div>
                      {item.description && <p className="text-muted-foreground line-clamp-1 mt-1">{item.description}</p>}
                      {renderDecisionActions('world_setting', item.id, item.decision_status)}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '种下伏笔' : 'Plant Foreshadowing'}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  <Input
                    type="number"
                    min={1}
                    value={foreshadowChapter}
                    onChange={(e) => setForeshadowChapter(e.target.value)}
                    placeholder={isZh ? '种下章节' : 'Planted chapter'}
                  />
                  <Input
                    type="number"
                    min={1}
                    value={foreshadowExpected}
                    onChange={(e) => setForeshadowExpected(e.target.value)}
                    placeholder={isZh ? '预期回收章节' : 'Expected payoff'}
                  />
                </div>
                <Textarea value={foreshadowDescription} onChange={(e) => setForeshadowDescription(e.target.value)} placeholder={isZh ? '伏笔描述' : 'Foreshadowing description'} />
                <Input value={foreshadowHint} onChange={(e) => setForeshadowHint(e.target.value)} placeholder={isZh ? '回收提示（可选）' : 'Payoff hint (optional)'} />
                <Button onClick={handleCreateForeshadowing} disabled={saving} className="w-full">{isZh ? '保存伏笔' : 'Save Foreshadowing'}</Button>
                <div className="space-y-2">
                  {unpaidForeshadowings.slice(0, 3).map((item) => (
                    <div key={item.id} className="border rounded-md p-2 text-sm flex items-center justify-between gap-2">
                      <div>
                        <p className="font-medium line-clamp-1">Ch{item.planted_chapter} - {item.description}</p>
                        <p className="text-muted-foreground">{isZh ? '预期回收：' : 'Expected: '}{item.expected_payoff_chapter || '-'}</p>
                        <div className="flex items-center gap-1 mt-1">
                          <span className={`px-2 py-0.5 rounded text-xs ${sourceClassName(item.source)}`}>
                            {sourceLabel(item.source)}
                          </span>
                          <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                            {decisionStatusLabel(item.decision_status)}
                          </span>
                        </div>
                        {renderDecisionActions('foreshadowing', item.id, item.decision_status)}
                      </div>
                      {item.decision_status === 'pending' ? null : (
                        <Button size="sm" variant="outline" onClick={() => handlePayoffForeshadowing(item.id)} disabled={saving}>{isZh ? '回收' : 'Payoff'}</Button>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '章节依赖' : 'Chapter Dependencies'}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  <Input type="number" min={1} value={depFromChapter} onChange={(e) => setDepFromChapter(e.target.value)} placeholder={isZh ? '起始章节' : 'From chapter'} />
                  <Input type="number" min={1} value={depToChapter} onChange={(e) => setDepToChapter(e.target.value)} placeholder={isZh ? '目标章节' : 'To chapter'} />
                </div>
                <Select
                  value={depType}
                  onChange={setDepType}
                  options={[
                    { value: 'foreshadow', label: isZh ? '伏笔' : 'Foreshadow' },
                    { value: 'character_arc', label: isZh ? '角色弧光' : 'Character Arc' },
                    { value: 'plot_continuity', label: isZh ? '剧情连续性' : 'Plot Continuity' },
                    { value: 'setting', label: isZh ? '设定' : 'Setting' },
                    { value: 'callback', label: isZh ? '呼应' : 'Callback' },
                    { value: 'continuation', label: isZh ? '延续' : 'Continuation' },
                  ]}
                />
                <Textarea value={depDescription} onChange={(e) => setDepDescription(e.target.value)} placeholder={isZh ? '依赖描述' : 'Dependency description'} />
                <Button onClick={handleCreateDependency} disabled={saving} className="w-full">{isZh ? '保存依赖' : 'Save Dependency'}</Button>
                <div className="space-y-2">
                  {dependencies.slice(0, 3).map((dep) => (
                    <div key={dep.id} className="border rounded-md p-2 text-sm flex items-center justify-between gap-2">
                      <div>
                        <p className="font-medium line-clamp-1">{dep.dependency_type} Ch{dep.from_chapter}→Ch{dep.to_chapter}</p>
                        <p className="text-muted-foreground line-clamp-1">{dep.description}</p>
                        <div className="flex items-center gap-1 mt-1">
                          <span className={`px-2 py-0.5 rounded text-xs ${sourceClassName(dep.source)}`}>
                            {sourceLabel(dep.source)}
                          </span>
                          <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(dep.decision_status)}`}>
                            {decisionStatusLabel(dep.decision_status)}
                          </span>
                        </div>
                        {renderDecisionActions('dependency', dep.id, dep.decision_status)}
                      </div>
                      {dep.decision_status === 'pending' ? null : (
                        <Button size="sm" variant="outline" onClick={() => handleResolveDependency(dep.id)} disabled={saving}>{isZh ? '标记解决' : 'Mark Resolved'}</Button>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card className="mt-4">
            <CardHeader>
              <CardTitle className="text-lg">{isZh ? '角色关系' : 'Character Relationships'}</CardTitle>
              <CardDescription>{isZh ? '在已有角色之间创建关系' : 'Create relation between existing characters'}</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-3 md:grid-cols-4">
              <Select
                value={relationshipCharId}
                onChange={setRelationshipCharId}
                options={[
                  { value: '', label: isZh ? '源角色' : 'Source Character' },
                  ...characters.map((item) => ({
                    value: String(item.id),
                    label: `${item.name} (#${item.id}) [${sourceLabel(item.source)}/${decisionStatusLabel(item.decision_status)}]`,
                  })),
                ]}
              />
              <Select
                value={relationshipRelatedId}
                onChange={setRelationshipRelatedId}
                options={[
                  { value: '', label: isZh ? '目标角色' : 'Target Character' },
                  ...characters.map((item) => ({
                    value: String(item.id),
                    label: `${item.name} (#${item.id}) [${sourceLabel(item.source)}/${decisionStatusLabel(item.decision_status)}]`,
                  })),
                ]}
              />
              <Input value={relationshipType} onChange={(e) => setRelationshipType(e.target.value)} placeholder={isZh ? '关系类型，如：mentor' : 'relationship type, e.g. mentor'} />
              <Button onClick={handleCreateRelationship} disabled={saving}>{isZh ? '保存关系' : 'Save Relationship'}</Button>
              <div className="md:col-span-4 space-y-2">
                {relationships.slice(0, 6).map((item) => (
                  <div key={item.id} className="border rounded-md p-2 text-sm">
                    <div className="flex items-center justify-between gap-2 flex-wrap">
                      <p className="font-medium line-clamp-1">
                        {item.character_name || item.character_id} → {item.related_character_name || item.related_character_id}
                      </p>
                      <span className="text-xs text-muted-foreground">
                        {isZh ? '强度' : 'Intensity'}: {item.intensity}
                      </span>
                    </div>
                    <p className="text-muted-foreground line-clamp-1 mt-1">{item.relationship_type} · {item.status}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Chapters */}
        <div className="mb-4">
          <h2 className="text-2xl font-bold mb-4">{isZh ? '章节' : 'Chapters'}</h2>
        </div>

        {chapters.length === 0 ? (
          <Card>
            <CardContent className="text-center py-12">
              <BookOpen className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <h3 className="text-lg font-semibold mb-2">{isZh ? '还没有章节' : 'No chapters yet'}</h3>
              <p className="text-muted-foreground mb-4">
                {!hasOutline ? (isZh ? '请先生成大纲' : 'Generate an outline first') : (isZh ? '开始生成你的第一章' : 'Start generating your first chapter')}
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4">
            {chapters.map((chapter) => (
              <Link key={chapter.id} href={`/novels/${novelId}/chapters/${chapter.chapter_number}`}>
                <Card className="hover:shadow-lg transition-shadow cursor-pointer">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <div>
                        <CardTitle>
                          {isZh ? `第 ${chapter.chapter_number} 章` : `Chapter ${chapter.chapter_number}`}: {chapter.title || (isZh ? '未命名' : 'Untitled')}
                        </CardTitle>
                        <CardDescription className="mt-1">
                          {calculateWordCount(chapter.content || '')} {isZh ? '字' : 'words'} • <span className="capitalize">{chapter.status}</span>
                        </CardDescription>
                      </div>
                      {chapter.summary && (
                        <div className="text-xs text-muted-foreground max-w-xs">
                          {chapter.summary.substring(0, 100)}...
                        </div>
                      )}
                    </div>
                  </CardHeader>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
