'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useAuthStore, useNovelStore } from '@/lib/store'
import { Novel, Chapter } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, BookOpen, FileText, MessageSquare, Sparkles } from 'lucide-react'

export default function NovelDetailPage({ params }: { params: { id: string } }) {
  const router = useRouter()
  const { user } = useAuthStore()
  const { currentNovel, setCurrentNovel } = useNovelStore()
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState('')

  const novelId = parseInt(params.id)

  useEffect(() => {
    const checkAuth = async () => {
      if (!user) {
        router.push('/auth/login')
        return
      }
      await Promise.all([loadNovel(), loadChapters()])
    }
    checkAuth()
  }, [user, novelId])

  const loadNovel = async () => {
    try {
      const novel = await api.getNovel(novelId)
      setCurrentNovel(novel)
    } catch (error) {
      console.error('Failed to load novel:', error)
      router.push('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  const loadChapters = async () => {
    try {
      const data = await api.listChapters(novelId)
      setChapters(data)
    } catch (error) {
      console.error('Failed to load chapters:', error)
    }
  }

  const handleGenerateOutline = async () => {
    if (!currentNovel) return

    setError('')
    setGenerating(true)
    try {
      await api.generateOutline(novelId)
      await loadNovel()
    } catch (error) {
      console.error('Failed to generate outline:', error)
      setError('Failed to generate outline. Please try again.')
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
            Back to Dashboard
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
          <h1 className="text-3xl font-bold mb-2">{currentNovel.title || 'Untitled Novel'}</h1>
          <p className="text-muted-foreground mb-4">
            <span className="capitalize">{currentNovel.genre || 'General Fiction'}</span>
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
                    Clarify Idea
                  </CardTitle>
                  <CardDescription>Answer questions to refine your story concept</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button onClick={handleStartDialogue} className="w-full">
                    Start Dialogue
                  </Button>
                </CardContent>
              </Card>

              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <FileText className="h-5 w-5" />
                    Generate Outline
                  </CardTitle>
                  <CardDescription>Create a detailed chapter-by-chapter outline</CardDescription>
                </CardHeader>
                <CardContent>
                  <Button onClick={handleGenerateOutline} disabled={generating} className="w-full">
                    {generating ? 'Generating...' : 'Generate Now'}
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
                    View Outline
                  </CardTitle>
                  <CardDescription>
                    Review and manage your novel's chapter outline
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Link href={`/novels/${novelId}/outline`} className="block">
                    <Button className="w-full">
                      View Outline
                    </Button>
                  </Link>
                </CardContent>
              </Card>

              <Card className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <Sparkles className="h-5 w-5" />
                    Generate Next Chapter
                  </CardTitle>
                  <CardDescription>
                    Continue writing your novel with AI assistance
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Button
                    onClick={() => handleGenerateChapter(chapters.length + 1)}
                    className="w-full"
                  >
                    Generate Chapter {chapters.length + 1}
                  </Button>
                </CardContent>
              </Card>
            </>
          )}
        </div>

        {/* Chapters */}
        <div className="mb-4">
          <h2 className="text-2xl font-bold mb-4">Chapters</h2>
        </div>

        {chapters.length === 0 ? (
          <Card>
            <CardContent className="text-center py-12">
              <BookOpen className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <h3 className="text-lg font-semibold mb-2">No chapters yet</h3>
              <p className="text-muted-foreground mb-4">
                {!hasOutline ? 'Generate an outline first' : 'Start generating your first chapter'}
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
                          Chapter {chapter.chapter_number}: {chapter.title || 'Untitled'}
                        </CardTitle>
                        <CardDescription className="mt-1">
                          {chapter.word_count} words • <span className="capitalize">{chapter.status}</span>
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
