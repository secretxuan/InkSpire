'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, Save, Loader2 } from 'lucide-react'
import { Chapter } from '@/types'

export default function EditChapterPage({
  params,
}: {
  params: { id: string; number: string }
}) {
  const router = useRouter()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'
  const [chapter, setChapter] = useState<Chapter | null>(null)
  const [title, setTitle] = useState('')
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [successMessage, setSuccessMessage] = useState<string | null>(null)

  const novelId = parseInt(params.id)
  const chapterNumber = parseInt(params.number)

  useEffect(() => {
    loadChapter()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [novelId, chapterNumber])

  const loadChapter = async () => {
    try {
      const data = await api.getChapter(novelId, chapterNumber)
      setChapter(data)
      setTitle(data.title || '')
      setContent(data.content || '')
    } catch (err) {
      setError(err instanceof Error ? err.message : (isZh ? '加载章节失败' : 'Failed to load chapter'))
    } finally {
      setLoading(false)
    }
  }

  const handleSave = async () => {
    if (!chapter) return

    setSaving(true)
    setError(null)
    setSuccessMessage(null)

    try {
      await api.updateChapter(novelId, chapterNumber, title, content)
      setSuccessMessage(isZh ? '章节保存成功！' : 'Chapter saved successfully!')
      setTimeout(() => setSuccessMessage(null), 3000)
    } catch (err) {
      setError(err instanceof Error ? err.message : (isZh ? '保存章节失败' : 'Failed to save chapter'))
    } finally {
      setSaving(false)
    }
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

  if (error && !chapter) {
    return (
      <div className="min-h-screen bg-background">
        <header className="border-b">
          <div className="container mx-auto px-4 py-4">
            <Link
              href={`/novels/${novelId}`}
              className="flex items-center text-sm text-muted-foreground hover:text-foreground"
            >
              <ArrowLeft className="mr-2 h-4 w-4" />
              {isZh ? '返回小说' : 'Back to Novel'}
            </Link>
          </div>
        </header>
        <main className="container mx-auto px-4 py-8">
          <Card>
            <CardContent className="text-center py-12">
              <p className="text-destructive mb-4">{error}</p>
              <Link href={`/novels/${novelId}`}>
                <Button>{isZh ? '返回小说' : 'Back to Novel'}</Button>
              </Link>
            </CardContent>
          </Card>
        </main>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b sticky top-0 bg-background z-10">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <Link
            href={`/novels/${novelId}/chapters/${chapterNumber}`}
            className="flex items-center text-sm text-muted-foreground hover:text-foreground"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
              {isZh ? '返回章节' : 'Back to Chapter'}
          </Link>
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted-foreground">
                {isZh ? `编辑第 ${chapterNumber} 章` : `Editing Chapter ${chapterNumber}`}
            </span>
            <Button
              size="sm"
              onClick={handleSave}
              disabled={saving}
            >
              {saving ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  {isZh ? '保存中...' : 'Saving...'}
                </>
              ) : (
                <>
                  <Save className="h-4 w-4 mr-2" />
                  {isZh ? '保存' : 'Save'}
                </>
              )}
            </Button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Success/error messages */}
          {successMessage && (
            <div className="mb-4 bg-green-50 text-green-800 px-4 py-3 rounded-md border border-green-200">
              {successMessage}
            </div>
          )}
          {error && chapter && (
            <div className="mb-4 bg-destructive/10 text-destructive px-4 py-3 rounded-md border border-destructive/20">
              {error}
            </div>
          )}

          {/* Edit form */}
          <Card>
            <CardHeader>
              <CardTitle>{isZh ? '编辑章节' : 'Edit Chapter'}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Title */}
              <div>
                <label htmlFor="title" className="block text-sm font-medium mb-2">
                  {isZh ? '章节标题' : 'Chapter Title'}
                </label>
                <input
                  id="title"
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-primary"
                  placeholder={isZh ? '章节标题' : 'Chapter title'}
                />
              </div>

              {/* Content */}
              <div>
                <label htmlFor="content" className="block text-sm font-medium mb-2">
                  {isZh ? '章节内容' : 'Chapter Content'}
                </label>
                <textarea
                  id="content"
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  rows={20}
                  className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-primary font-mono text-sm"
                  placeholder={isZh ? '在这里撰写章节内容...' : 'Write your chapter content here...'}
                />
                <div className="mt-2 text-sm text-muted-foreground">
                  {content.split(/\s+/).filter(Boolean).length} {isZh ? '字' : 'words'}
                </div>
              </div>

              {/* Chapter info */}
              {chapter && (
                <div className="text-sm text-muted-foreground border-t pt-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <span className="font-medium">{isZh ? '状态：' : 'Status:'}</span>{' '}
                      <span className="capitalize">{chapter.status}</span>
                    </div>
                    <div>
                      <span className="font-medium">{isZh ? '版本：' : 'Version:'}</span> {chapter.version}
                    </div>
                    <div>
                      <span className="font-medium">{isZh ? '创建于：' : 'Created:'}</span>{' '}
                      {new Date(chapter.created_at).toLocaleDateString()}
                    </div>
                    <div>
                      <span className="font-medium">{isZh ? '更新于：' : 'Updated:'}</span>{' '}
                      {new Date(chapter.updated_at).toLocaleDateString()}
                    </div>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Actions */}
          <div className="flex gap-4 mt-6">
            <Button onClick={handleSave} disabled={saving}>
              {saving ? (isZh ? '保存中...' : 'Saving...') : (isZh ? '保存修改' : 'Save Changes')}
            </Button>
            <Button
              variant="outline"
              onClick={() => router.push(`/novels/${novelId}/chapters/${chapterNumber}`)}
            >
              {isZh ? '取消' : 'Cancel'}
            </Button>
          </div>
        </div>
      </main>
    </div>
  )
}
