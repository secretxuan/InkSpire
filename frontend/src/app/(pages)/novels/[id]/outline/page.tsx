'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { streamOutlineGeneration } from '@/lib/streaming'
import { useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog } from '@/components/ui/dialog'
import { Textarea } from '@/components/ui/textarea'
import { ArrowLeft, Edit, FileText, Loader2, MessageSquare } from 'lucide-react'

interface OutlineData {
  id: number
  novel_id: number
  content: string
  total_chapters: number
  created_at: string
  updated_at: string
}

export default function OutlinePage({
  params,
}: {
  params: { id: string }
}) {
  const router = useRouter()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'

  const [outline, setOutline] = useState<OutlineData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [generating, setGenerating] = useState(false)
  const [saving, setSaving] = useState(false)
  const [isEditing, setIsEditing] = useState(false)
  const [draftContent, setDraftContent] = useState('')
  const [regenerateDialogOpen, setRegenerateDialogOpen] = useState(false)
  const hasInitializedRef = useRef(false)
  const streamCleanupRef = useRef<(() => void) | null>(null)
  const streamedContentRef = useRef('')

  const novelId = parseInt(params.id)

  const fetchOutline = async (id: number) => {
    try {
      return await api.getOutline(id)
    } catch (err: unknown) {
      if (typeof err === 'object' && err !== null && 'response' in err) {
        const response = (err as { response?: { status?: number } }).response
        if (response?.status === 404) {
          return null
        }
      }
      throw err
    }
  }

  const loadData = useCallback(async () => {
    setLoading(true)
    try {
      const outlineData = await fetchOutline(novelId)
      setOutline(outlineData)
      setDraftContent(outlineData?.content || '')
      setError(null)
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : (isZh ? '加载大纲失败' : 'Failed to load outline')
      setError(message)
    } finally {
      setLoading(false)
    }
  }, [novelId, isZh])

  useEffect(() => {
    if (hasInitializedRef.current) {
      return
    }
    hasInitializedRef.current = true
    loadData()

    return () => {
      if (streamCleanupRef.current) {
        streamCleanupRef.current()
      }
    }
  }, [loadData])

  const extractErrorMessage = (err: unknown): string => {
    if (typeof err === 'object' && err !== null) {
      const maybeErr = err as {
        userMessage?: string
        message?: string
        response?: { data?: { detail?: unknown }; status?: number }
      }
      const detail = maybeErr.response?.data?.detail
      if (typeof maybeErr.userMessage === 'string') return maybeErr.userMessage
      if (typeof detail === 'string') return detail
      if (typeof maybeErr.message === 'string') return maybeErr.message
    }
    return isZh ? '操作失败' : 'Operation failed'
  }

  const handleRegenerate = async () => {
    setGenerating(true)
    setError(null)
    setRegenerateDialogOpen(false)

    try {
      const novelData = await api.getNovel(novelId)
      const userResponses = novelData.user_responses ? JSON.parse(novelData.user_responses) : undefined

      streamedContentRef.current = ''
      setOutline((prev) => {
        if (!prev) return prev
        return {
          ...prev,
          content: '',
          updated_at: new Date().toISOString(),
        }
      })

      streamCleanupRef.current = await streamOutlineGeneration(
        novelId,
        (chunk) => {
          streamedContentRef.current += chunk
          setOutline((prev) => {
            if (!prev) {
              return {
                id: 0,
                novel_id: novelId,
                content: streamedContentRef.current,
                total_chapters: 20,
                created_at: new Date().toISOString(),
                updated_at: new Date().toISOString(),
              }
            }

            return {
              ...prev,
              content: streamedContentRef.current,
              updated_at: new Date().toISOString(),
            }
          })
        },
        async () => {
          await loadData()
          setGenerating(false)
        },
        (errMsg) => {
          setError(errMsg)
          setGenerating(false)
        },
        userResponses,
        undefined,
        true
      )
    } catch (err: unknown) {
      let errorMessage = extractErrorMessage(err)
      if (typeof err === 'object' && err !== null && 'response' in err) {
        const response = (err as { response?: { status?: number; data?: { detail?: unknown } } }).response
        if (response?.status === 400 && response?.data?.detail === 'Outline already exists for this novel') {
          errorMessage = isZh ? '大纲已存在，请刷新页面查看。' : 'Outline already exists. Please refresh the page to view it.'
        }
      }
      setError(errorMessage)
    } finally {
      setGenerating(false)
    }
  }

  const handleStartEdit = () => {
    if (!outline) return
    setDraftContent(outline.content)
    setIsEditing(true)
  }

  const handleCancelEdit = () => {
    setDraftContent(outline?.content || '')
    setIsEditing(false)
  }

  const handleSaveEdit = async () => {
    if (!outline || !draftContent.trim()) return

    setSaving(true)
    setError(null)
    try {
      const updated = await api.updateOutline(novelId, {
        content: draftContent.trim(),
      })
      setOutline(updated)
      setDraftContent(updated.content)
      setIsEditing(false)
    } catch (err: unknown) {
      setError(extractErrorMessage(err))
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
          <p className="text-muted-foreground">{isZh ? '加载大纲中...' : 'Loading outline...'}</p>
        </div>
      </div>
    )
  }

  if (error && !outline) {
    return (
      <div className="min-h-screen bg-background">
        <header className="border-b">
          <div className="container mx-auto px-4 py-4">
            <Link href={`/novels/${novelId}`} className="flex items-center text-sm text-muted-foreground hover:text-foreground">
              <ArrowLeft className="mr-2 h-4 w-4" />
              {isZh ? '返回小说' : 'Back to Novel'}
            </Link>
          </div>
        </header>
        <main className="container mx-auto px-4 py-8">
          <Card>
            <CardContent className="text-center py-12">
              <p className="text-destructive mb-4">{error}</p>
              <Button onClick={() => router.push(`/novels/${novelId}`)}>{isZh ? '返回小说' : 'Back to Novel'}</Button>
            </CardContent>
          </Card>
        </main>
      </div>
    )
  }

  if (!outline) {
    return (
      <div className="min-h-screen bg-background">
        <header className="border-b">
          <div className="container mx-auto px-4 py-4">
            <Link href={`/novels/${novelId}`} className="flex items-center text-sm text-muted-foreground hover:text-foreground">
              <ArrowLeft className="mr-2 h-4 w-4" />
              {isZh ? '返回小说' : 'Back to Novel'}
            </Link>
          </div>
        </header>
        <main className="container mx-auto px-4 py-8">
          <div className="max-w-4xl mx-auto">
            <Card>
              <CardHeader>
                <CardTitle>{isZh ? '未找到大纲' : 'No Outline Found'}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground mb-6">
                  {isZh ? '这本小说还没有大纲，先通过对话完善故事设定吧。' : "This novel doesn't have an outline yet. Let's clarify your story idea first through a dialogue."}
                </p>
                <Link href={`/novels/${novelId}/dialogue`} className="block">
                  <Button className="w-full">
                    <MessageSquare className="mr-2 h-4 w-4" />
                    {isZh ? '开始对话' : 'Start Dialogue'}
                  </Button>
                </Link>
              </CardContent>
            </Card>
          </div>
        </main>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b sticky top-0 bg-background z-10">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <Link href={`/novels/${novelId}`} className="flex items-center text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="mr-2 h-4 w-4" />
            {isZh ? '返回小说' : 'Back to Novel'}
          </Link>
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted-foreground">{outline.total_chapters} {isZh ? '章' : 'chapters'}</span>
            <Button size="sm" variant="outline" onClick={() => setRegenerateDialogOpen(true)} disabled={generating}>
              <Edit className="h-4 w-4 mr-2" />
              {generating ? (isZh ? '生成中...' : 'Generating...') : (isZh ? '重新生成' : 'Regenerate')}
            </Button>
            {isEditing ? (
              <>
                <Button size="sm" variant="outline" onClick={handleCancelEdit} disabled={saving || generating}>
                  {isZh ? '取消编辑' : 'Cancel Edit'}
                </Button>
                <Button size="sm" onClick={handleSaveEdit} disabled={saving || generating || !draftContent.trim()}>
                  {saving ? (isZh ? '保存中...' : 'Saving...') : (isZh ? '保存大纲' : 'Save Outline')}
                </Button>
              </>
            ) : (
              <Button size="sm" variant="ghost" onClick={handleStartEdit} disabled={generating}>
                {isZh ? '编辑大纲' : 'Edit Outline'}
              </Button>
            )}
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-6 w-6" />
                {isZh ? '小说大纲' : 'Novel Outline'}
              </CardTitle>
              <div className="flex gap-4 text-sm text-muted-foreground">
                <span>{outline.total_chapters} {isZh ? '章' : 'chapters'}</span>
                <span>{isZh ? '更新于' : 'Updated'} {new Date(outline.updated_at).toLocaleDateString()}</span>
              </div>
            </CardHeader>
          </Card>

          <Card>
            <CardContent className="pt-6">
              {isEditing ? (
                <Textarea
                  value={draftContent}
                  onChange={(e) => setDraftContent(e.target.value)}
                  className="min-h-[420px] font-mono"
                  disabled={saving || generating}
                />
              ) : (
                <div className="prose prose-sm max-w-none whitespace-pre-wrap">{outline.content}</div>
              )}
            </CardContent>
          </Card>

          <Card className="mt-6 border-blue-200 bg-blue-50 dark:bg-blue-950">
            <CardContent className="pt-6">
              <h3 className="font-semibold mb-2">💡 {isZh ? '提示' : 'Tips'}</h3>
              <ul className="text-sm space-y-1 text-muted-foreground">
                <li>• {isZh ? '该大纲是整本小说的蓝图' : 'This outline serves as the blueprint for your novel'}</li>
                <li>• {isZh ? '每一章会按这个结构生成' : 'Each chapter will be generated following this structure'}</li>
                <li>• {isZh ? '如果要调整方向，可以重新生成大纲' : 'You can regenerate the outline if you want to change the direction'}</li>
                <li>• {isZh ? '大纲有助于保持故事一致性' : 'The outline helps maintain consistency throughout the story'}</li>
              </ul>
            </CardContent>
          </Card>

          <Dialog
            open={regenerateDialogOpen}
            title={isZh ? '重新生成大纲' : 'Regenerate Outline'}
            description={isZh ? '确定重新生成大纲吗？这会覆盖当前大纲。' : 'Are you sure you want to regenerate the outline? This will replace the current outline.'}
            cancelText={isZh ? '取消' : 'Cancel'}
            confirmText={isZh ? '确认重生成' : 'Regenerate'}
            loading={generating}
            onCancel={() => setRegenerateDialogOpen(false)}
            onConfirm={handleRegenerate}
          />
        </div>
      </main>
    </div>
  )
}
