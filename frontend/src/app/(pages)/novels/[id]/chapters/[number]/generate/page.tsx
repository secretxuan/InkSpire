'use client'

import { useEffect, useState, useRef } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { streamChapterGeneration } from '@/lib/streaming'
import { useChapterStore, useLanguageStore } from '@/lib/store'
import { Chapter, StoryManagerDecisionLogItem, StoryManagerDecisionResponse } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, Sparkles, Loader2, RefreshCw, Check, X } from 'lucide-react'

export default function GenerateChapterPage({
  params,
}: {
  params: { id: string; number: string }
}) {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'
  const {
    generatedContent,
    isGenerating,
    setGenerating,
    appendContent,
    clearContent,
    setCurrentChapter,
  } = useChapterStore()

  const [loading, setLoading] = useState(true)
  const [existingChapter, setExistingChapter] = useState<Chapter | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [isComplete, setIsComplete] = useState(false)
  const [title, setTitle] = useState<string | null>(null)
  const [autoScrollEnabled, setAutoScrollEnabled] = useState(true)
  const [showJumpToBottom, setShowJumpToBottom] = useState(false)
  const [storyDecisions, setStoryDecisions] = useState<StoryManagerDecisionResponse | null>(null)
  const [decisionLogs, setDecisionLogs] = useState<StoryManagerDecisionLogItem[]>([])
  const [decisionActionKey, setDecisionActionKey] = useState<string | null>(null)

  const novelId = parseInt(params.id)
  const chapterNumber = parseInt(params.number)
  const generationSessionKey = `chapter-gen:${novelId}:${chapterNumber}`
  const forceRegenerate = searchParams.get('force') === '1'
  const bottomRef = useRef<HTMLDivElement>(null)
  const hasInitializedRef = useRef(false)
  const cleanupRef = useRef<(() => void) | null>(null)
  const startInFlightRef = useRef(false)

  const isNearPageBottom = () => {
    if (typeof window === 'undefined') return true
    const threshold = 120
    const scrollBottom = window.scrollY + window.innerHeight
    const pageBottom = document.documentElement.scrollHeight
    return pageBottom - scrollBottom <= threshold
  }

  useEffect(() => {
    const init = async () => {
      if (!hasInitializedRef.current) {
        hasInitializedRef.current = true
        await checkExistingChapter()
      }
    }
    init()

    // Cleanup function
    return () => {
      if (cleanupRef.current) {
        cleanupRef.current()
      }
    }
    // checkExistingChapter is intentionally not added to avoid re-trigger loops.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  useEffect(() => {
    // Only auto-scroll while user stays near bottom.
    if (!autoScrollEnabled) {
      return
    }

    if (typeof window !== 'undefined') {
      window.requestAnimationFrame(() => {
        if (bottomRef.current) {
          bottomRef.current.scrollIntoView({ behavior: 'auto' })
        }
      })
    }
  }, [generatedContent, autoScrollEnabled])

  useEffect(() => {
    const onScroll = () => {
      const nearBottom = isNearPageBottom()

      if (nearBottom) {
        setAutoScrollEnabled(true)
        setShowJumpToBottom(false)
        return
      }

      if (isGenerating) {
        setAutoScrollEnabled(false)
        setShowJumpToBottom(true)
      }
    }

    if (typeof window !== 'undefined') {
      window.addEventListener('scroll', onScroll, { passive: true })
    }

    return () => {
      if (typeof window !== 'undefined') {
        window.removeEventListener('scroll', onScroll)
      }
    }
  }, [isGenerating])

  const findExistingChapter = async (): Promise<Chapter | null> => {
    const chapters = await api.listChapters(novelId)
    const chapter = chapters.find((item) => item.chapter_number === chapterNumber)
    return chapter || null
  }

  const checkExistingChapter = async () => {
    try {
      const chapter = await findExistingChapter()
      if (chapter && chapter.content && chapter.status === 'completed' && !forceRegenerate) {
        // Chapter already exists and is complete
        setExistingChapter(chapter)
        setCurrentChapter(chapter)
        setTitle(chapter.title)
        setIsComplete(true)
        setGenerating(false)
        await refreshDecisionViews()
        setLoading(false)
        if (typeof window !== 'undefined') {
          sessionStorage.removeItem(generationSessionKey)
        }
      } else if (chapter && chapter.content && chapter.status === 'completed' && forceRegenerate) {
        startGeneration()
      } else if (chapter && chapter.status === 'generating') {
        // Resume watch flow instead of starting a duplicate generation.
        setGenerating(true)
        setLoading(false)
        setError(null)
        await waitForGenerationToFinish()
      } else if (chapter && chapter.status === 'failed') {
        setGenerating(false)
        setLoading(false)
        setError(isZh ? '上次生成失败，请点击“重试”重新生成。' : 'Previous generation failed. Click Try Again to regenerate.')
      } else {
        const hadActiveSession = typeof window !== 'undefined' && !!sessionStorage.getItem(generationSessionKey)
        if (hadActiveSession) {
          setGenerating(true)
          setLoading(false)
          await waitForGenerationToFinish()
        } else {
          startGeneration()
        }
      }
    } catch (err: unknown) {
      // Chapter doesn't exist, start generation
      const statusCode = typeof err === 'object' && err !== null && 'statusCode' in err
        ? (err as { statusCode?: number }).statusCode
        : undefined
      if (statusCode === 404) {
        const hadActiveSession = typeof window !== 'undefined' && !!sessionStorage.getItem(generationSessionKey)
        if (hadActiveSession) {
          setLoading(false)
          setError(isZh ? '刷新后正在恢复生成状态，若长时间无响应请点击“重试”。' : 'Generation is recovering after refresh. If it does not resume soon, click Try Again.')
          setGenerating(false)
        } else {
          startGeneration()
        }
      } else {
        const message = err instanceof Error ? err.message : undefined
        setError(message || (isZh ? '检查章节状态失败' : 'Failed to check chapter status'))
        setGenerating(false)
        setLoading(false)
      }
    }
  }

  const waitForGenerationToFinish = async () => {
    let attempts = 0
    const maxAttempts = 30

    while (attempts < maxAttempts) {
      attempts += 1
      try {
        const chapter = await findExistingChapter()
        if (chapter?.status === 'completed' && chapter.content) {
          setExistingChapter(chapter)
          setCurrentChapter(chapter)
          setTitle(chapter.title)
          setIsComplete(true)
          setGenerating(false)
          setError(null)
          await refreshDecisionViews()
          if (typeof window !== 'undefined') {
            sessionStorage.removeItem(generationSessionKey)
          }
          return
        }

        if (chapter?.status === 'failed') {
          setGenerating(false)
          setError(isZh ? '服务端生成失败，请点击“重试”。' : 'Generation failed on the server. Click Try Again.')
          if (typeof window !== 'undefined') {
            sessionStorage.removeItem(generationSessionKey)
          }
          return
        }
      } catch {
        // Keep polling during transient failures.
      }

      await new Promise((resolve) => setTimeout(resolve, 2000))
    }

    setGenerating(false)
    setError(isZh ? '生成超时，请点击“重试”继续。' : 'Generation did not finish in time. Click Try Again to continue.')
  }

  const startGeneration = async () => {
    // Don't start if already complete or generating
    if (isComplete || useChapterStore.getState().isGenerating || startInFlightRef.current) {
      setLoading(false)
      return
    }

    startInFlightRef.current = true

    setGenerating(true)
    clearContent()
    setError(null)
    setIsComplete(false)
    setExistingChapter(null)
    setAutoScrollEnabled(true)
    setShowJumpToBottom(false)
    setLoading(false)

    if (typeof window !== 'undefined') {
      sessionStorage.setItem(generationSessionKey, Date.now().toString())
    }

    try {
      cleanupRef.current = await streamChapterGeneration(
        novelId,
        chapterNumber,
        (chunk) => {
          appendContent(chunk)
        },
        async () => {
          // On complete, confirm content is persisted before marking complete.
          await loadChapter(true)
          await refreshDecisionViews()
          setGenerating(false)
          if (typeof window !== 'undefined') {
            sessionStorage.removeItem(generationSessionKey)
          }
        },
        (errorMsg) => {
          // On error
          setError(errorMsg)
          setGenerating(false)
          setLoading(false)
          if (typeof window !== 'undefined') {
            sessionStorage.removeItem(generationSessionKey)
          }
        }
      )
    } catch (err) {
      setError(err instanceof Error ? err.message : (isZh ? '启动生成失败' : 'Failed to start generation'))
      setGenerating(false)
      setLoading(false)
      if (typeof window !== 'undefined') {
        sessionStorage.removeItem(generationSessionKey)
      }
    } finally {
      startInFlightRef.current = false
    }
  }

  const handleRetry = () => {
    setError(null)
    setIsComplete(false)
    setExistingChapter(null)
    startGeneration()
  }

  const loadChapter = async (requireCompleted = false) => {
    try {
      const chapter = await findExistingChapter()
      if (!chapter) {
        throw new Error(isZh ? '未找到章节' : 'Chapter not found')
      }
      if (requireCompleted && (!chapter?.content || chapter.status !== 'completed')) {
        throw new Error(isZh ? '章节已生成但尚未持久化。' : 'Chapter was generated but not persisted yet.')
      }
      setExistingChapter(chapter)
      setCurrentChapter(chapter)
      setTitle(chapter.title)
      setIsComplete(true)
      setError(null)
    } catch (error: unknown) {
      console.error('Failed to load chapter:', error)
      const errorMessage = typeof error === 'object' && error !== null && 'userMessage' in error
        ? ((error as { userMessage?: string }).userMessage || (error instanceof Error ? error.message : ''))
        : (error instanceof Error ? error.message : '')
      console.error('Error details:', errorMessage)
      setError(errorMessage || (isZh ? '加载章节失败' : 'Failed to load chapter'))
      setIsComplete(false)
    }
  }

  const handleSaveAndContinue = () => {
    router.push(`/novels/${novelId}`)
  }

  const handleEdit = () => {
    router.push(`/novels/${novelId}/chapters/${chapterNumber}/edit`)
  }

  const loadStoryDecisions = async () => {
    try {
      const data = await api.getStoryManagerDecisions(novelId, chapterNumber)
      setStoryDecisions(data)
    } catch {
      setStoryDecisions(null)
    }
  }

  const loadDecisionLogs = async () => {
    try {
      const data = await api.getStoryManagerDecisionLogs(novelId, chapterNumber)
      setDecisionLogs(data.items)
    } catch {
      setDecisionLogs([])
    }
  }

  const refreshDecisionViews = async () => {
    await Promise.all([loadStoryDecisions(), loadDecisionLogs()])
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
      await refreshDecisionViews()
    } finally {
      setDecisionActionKey(null)
    }
  }

  const handleJumpToBottom = () => {
    setAutoScrollEnabled(true)
    setShowJumpToBottom(false)
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }

  // Calculate word count (handles both Chinese and English)
  const calculateWordCount = (text: string): number => {
    const chineseChars = (text.match(/[\u4e00-\u9fff]/g) || []).length
    const englishWords = (text.match(/[a-zA-Z]+/g) || []).length
    return chineseChars + englishWords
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

  const decisionEntityTypeLabel = (entityType: StoryManagerDecisionLogItem['entity_type']) => {
    if (entityType === 'character') return isZh ? '角色' : 'Character'
    if (entityType === 'world_setting') return isZh ? '世界设定' : 'World Setting'
    if (entityType === 'foreshadowing') return isZh ? '伏笔' : 'Foreshadowing'
    return isZh ? '章节依赖' : 'Dependency'
  }

  const formatDecisionTime = (value?: string | null) => {
    if (!value) return '-'
    try {
      return new Date(value).toLocaleString()
    } catch {
      return value
    }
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
          disabled={isWorking}
          onClick={() => handleDecisionAction(entityType, entityId, 'accept')}
        >
          {isAccepting ? <Loader2 className="h-3 w-3 animate-spin mr-1" /> : <Check className="h-3 w-3 mr-1" />}
          {isZh ? '接受' : 'Accept'}
        </Button>
        <Button
          size="sm"
          variant="outline"
          disabled={isWorking}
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
          <p className="mt-4 text-muted-foreground">{isZh ? '加载章节中...' : 'Loading chapter...'}</p>
        </div>
      </div>
    )
  }

  const displayContent = existingChapter?.content || generatedContent
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b sticky top-0 bg-background z-10">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <Link
            href={`/novels/${novelId}`}
            className="flex items-center text-sm text-muted-foreground hover:text-foreground"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
              {isZh ? '返回小说' : 'Back to Novel'}
          </Link>
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted-foreground">
                {isZh ? `第 ${chapterNumber} 章` : `Chapter ${chapterNumber}`}
            </span>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Status card */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-primary" />
                {existingChapter ? (isZh ? '查看中' : 'Viewing') : (isZh ? '生成中' : 'Generating')} {isZh ? `第 ${chapterNumber} 章` : `Chapter ${chapterNumber}`}
                {title && `: ${title}`}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {error ? (
                <div className="text-destructive">
                  <p className="font-semibold">{isZh ? '生成失败' : 'Generation failed'}</p>
                  <p className="text-sm mt-1">{error}</p>
                  <Button onClick={handleRetry} className="mt-4">
                    <RefreshCw className="h-4 w-4 mr-2" />
                    {isZh ? '重试' : 'Try Again'}
                  </Button>
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  {isGenerating ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span className="text-sm">{isZh ? '正在生成内容...' : 'Generating content...'}</span>
                    </>
                  ) : isComplete || existingChapter ? (
                    <>
                      <span className="text-green-600">✓</span>
                      <span className="text-sm">{isZh ? '生成完成！' : 'Generation complete!'}</span>
                    </>
                  ) : (
                    <span className="text-sm">{isZh ? '开始生成...' : 'Starting generation...'}</span>
                  )}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Generated content */}
          <Card>
            <CardContent className="pt-6">
              <div className="prose prose-sm max-w-none">
                {displayContent ? (
                  <div className="whitespace-pre-wrap">{displayContent}</div>
                ) : (
                  <div className="flex items-center justify-center py-12 text-muted-foreground">
                    <div className="text-center">
                      <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
                      <p>{isZh ? '等待内容中...' : 'Waiting for content...'}</p>
                    </div>
                  </div>
                )}
              </div>
              <div ref={bottomRef} />
            </CardContent>
          </Card>

          {isGenerating && showJumpToBottom && (
            <div className="fixed bottom-6 right-6 z-50">
              <Button onClick={handleJumpToBottom} size="sm">
                {isZh ? '回到底部' : 'Jump to Bottom'}
              </Button>
            </div>
          )}

          {storyDecisions && (isComplete || existingChapter) && !error && (
            <Card className="mt-6">
              <CardHeader>
                <CardTitle>{isZh ? 'AI 故事管理器决策' : 'AI Story Manager Decisions'}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4 text-sm">
                <div>
                  <p className="font-semibold mb-1">{isZh ? '角色' : 'Characters'} ({storyDecisions.characters.length})</p>
                  {storyDecisions.characters.length > 0 ? (
                    <ul className="space-y-1 text-muted-foreground">
                      {storyDecisions.characters.map((item) => (
                        <li key={`char-${item.id}`}>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span>• {item.name} ({item.role})</span>
                            <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                              {decisionStatusLabel(item.decision_status)}
                            </span>
                          </div>
                          {renderDecisionActions('character', item.id, item.decision_status)}
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-muted-foreground">{isZh ? '无新增' : 'No new items'}</p>}
                </div>

                <div>
                  <p className="font-semibold mb-1">{isZh ? '世界观设定' : 'World Settings'} ({storyDecisions.world_settings.length})</p>
                  {storyDecisions.world_settings.length > 0 ? (
                    <ul className="space-y-1 text-muted-foreground">
                      {storyDecisions.world_settings.map((item) => (
                        <li key={`ws-${item.id}`}>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span>• {item.name} [{item.type}]</span>
                            <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                              {decisionStatusLabel(item.decision_status)}
                            </span>
                          </div>
                          {renderDecisionActions('world_setting', item.id, item.decision_status)}
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-muted-foreground">{isZh ? '无新增' : 'No new items'}</p>}
                </div>

                <div>
                  <p className="font-semibold mb-1">{isZh ? '伏笔' : 'Foreshadowings'} ({storyDecisions.foreshadowings.length})</p>
                  {storyDecisions.foreshadowings.length > 0 ? (
                    <ul className="space-y-1 text-muted-foreground">
                      {storyDecisions.foreshadowings.map((item) => (
                        <li key={`fs-${item.id}`}>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span>• {item.description}</span>
                            <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                              {decisionStatusLabel(item.decision_status)}
                            </span>
                          </div>
                          {renderDecisionActions('foreshadowing', item.id, item.decision_status)}
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-muted-foreground">{isZh ? '无新增' : 'No new items'}</p>}
                </div>

                <div>
                  <p className="font-semibold mb-1">{isZh ? '章节依赖' : 'Dependencies'} ({storyDecisions.dependencies.length})</p>
                  {storyDecisions.dependencies.length > 0 ? (
                    <ul className="space-y-1 text-muted-foreground">
                      {storyDecisions.dependencies.map((item) => (
                        <li key={`dep-${item.id}`}>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span>• {isZh ? `到第 ${item.to_chapter} 章` : `To chapter ${item.to_chapter}`}: {item.description}</span>
                            <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(item.decision_status)}`}>
                              {decisionStatusLabel(item.decision_status)}
                            </span>
                          </div>
                          {renderDecisionActions('dependency', item.id, item.decision_status)}
                        </li>
                      ))}
                    </ul>
                  ) : <p className="text-muted-foreground">{isZh ? '无新增' : 'No new items'}</p>}
                </div>
              </CardContent>
            </Card>
          )}

          {(isComplete || existingChapter) && !error && (
            <Card className="mt-6">
              <CardHeader>
                <CardTitle>{isZh ? '决策时间线' : 'Decision Timeline'}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2 text-sm">
                {decisionLogs.length > 0 ? (
                  <ul className="space-y-2">
                    {decisionLogs.map((log) => (
                      <li key={`${log.entity_type}-${log.entity_id}`} className="border rounded p-3">
                        <div className="flex items-center justify-between gap-2 flex-wrap">
                          <div className="font-medium">{log.title}</div>
                          <span className={`px-2 py-0.5 rounded text-xs ${decisionStatusClassName(log.decision_status)}`}>
                            {decisionStatusLabel(log.decision_status)}
                          </span>
                        </div>
                        <div className="text-muted-foreground mt-1">
                          {decisionEntityTypeLabel(log.entity_type)}
                          {log.chapter_number ? ` · ${isZh ? `第 ${log.chapter_number} 章` : `Chapter ${log.chapter_number}`}` : ''}
                          {` · ${log.source === 'ai' ? (isZh ? 'AI 生成' : 'AI generated') : (isZh ? '手动创建' : 'Manually created')}`}
                        </div>
                        <div className="text-muted-foreground mt-1">
                          {isZh ? '创建时间' : 'Created'}: {formatDecisionTime(log.decision_created_at)}
                          {` · ${isZh ? '更新时间' : 'Updated'}: ${formatDecisionTime(log.decision_updated_at)}`}
                        </div>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-muted-foreground">{isZh ? '暂无决策日志' : 'No decision logs yet'}</p>
                )}
              </CardContent>
            </Card>
          )}

          {/* Actions */}
          {(isComplete || existingChapter) && !error && (
            <>
              <div className="flex gap-4 mt-6">
                <Button onClick={handleSaveAndContinue}>
                  {isZh ? '保存并继续' : 'Save and Continue'}
                </Button>
                <Button variant="outline" onClick={handleEdit}>
                  {isZh ? '编辑章节' : 'Edit Chapter'}
                </Button>
              </div>

              {/* Word count */}
              <div className="mt-4 text-sm text-muted-foreground text-center">
                {(existingChapter?.word_count ?? calculateWordCount(displayContent || ''))} {isZh ? '字' : 'words'}
              </div>
            </>
          )}
        </div>
      </main>
    </div>
  )
}
