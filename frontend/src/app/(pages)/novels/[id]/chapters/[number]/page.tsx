'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, Edit, Sparkles } from 'lucide-react'
import { Chapter } from '@/types'

export default function ChapterPage({
  params,
}: {
  params: { id: string; number: string }
}) {
  const router = useRouter()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'
  const [chapter, setChapter] = useState<Chapter | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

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
    } catch (err) {
      setError(err instanceof Error ? err.message : (isZh ? '加载章节失败' : 'Failed to load chapter'))
    } finally {
      setLoading(false)
    }
  }

  const handleRegenerate = () => {
    router.push(`/novels/${novelId}/chapters/${chapterNumber}/generate?force=1`)
  }

  // Calculate word count (handles both Chinese and English)
  const calculateWordCount = (text: string): number => {
    const chineseChars = (text.match(/[\u4e00-\u9fff]/g) || []).length
    const englishWords = (text.match(/[a-zA-Z]+/g) || []).length
    return chineseChars + englishWords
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

  if (error || !chapter) {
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
              <p className="text-destructive mb-4">{error || (isZh ? '未找到章节' : 'Chapter not found')}</p>
              <Link href={`/novels/${novelId}/chapters/${chapterNumber}/generate`}>
                <Button>{isZh ? '生成章节' : 'Generate Chapter'}</Button>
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
            <Link href={`/novels/${novelId}/chapters/${chapterNumber}/edit`}>
              <Button size="sm" variant="outline">
                <Edit className="h-4 w-4 mr-2" />
                {isZh ? '编辑' : 'Edit'}
              </Button>
            </Link>
            <Button
              size="sm"
              variant="outline"
              onClick={handleRegenerate}
            >
              <Sparkles className="h-4 w-4 mr-2" />
              {isZh ? '重新生成' : 'Regenerate'}
            </Button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Chapter info */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>
                {isZh ? `第 ${chapter.chapter_number} 章：` : `Chapter ${chapter.chapter_number}: `}{chapter.title || (isZh ? '未命名' : 'Untitled')}
              </CardTitle>
              <div className="flex gap-4 text-sm text-muted-foreground">
                <span>{calculateWordCount(chapter.content || '')} {isZh ? '字' : 'words'}</span>
                <span className="capitalize">{chapter.status}</span>
                {chapter.updated_at && (
                  <span>
                    {isZh ? '更新于' : 'Updated'} {new Date(chapter.updated_at).toLocaleDateString()}
                  </span>
                )}
              </div>
            </CardHeader>
          </Card>

          {/* Chapter content */}
          <Card>
            <CardContent className="pt-6">
              {chapter.content ? (
                <div className="prose prose-sm max-w-none">
                  <div className="whitespace-pre-wrap">{chapter.content}</div>
                </div>
              ) : (
                <div className="text-center py-12 text-muted-foreground">
                  <p>{isZh ? '暂无内容' : 'No content available'}</p>
                  <Button
                    onClick={handleRegenerate}
                    className="mt-4"
                  >
                    {isZh ? '生成内容' : 'Generate Content'}
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Summary if available */}
          {chapter.summary && (
            <Card className="mt-6">
              <CardHeader>
                <CardTitle className="text-lg">{isZh ? '章节摘要' : 'Chapter Summary'}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">{chapter.summary}</p>
              </CardContent>
            </Card>
          )}
        </div>
      </main>
    </div>
  )
}
