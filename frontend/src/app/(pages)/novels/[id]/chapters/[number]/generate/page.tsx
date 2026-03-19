'use client'

import { useEffect, useState, useRef } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { streamChapterGeneration } from '@/lib/streaming'
import { useChapterStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, Sparkles, Loader2 } from 'lucide-react'

export default function GenerateChapterPage({
  params,
}: {
  params: { id: string; number: string }
}) {
  const router = useRouter()
  const { generatedContent, setGenerating, appendContent, clearContent, setCurrentChapter, updateChapter } =
    useChapterStore()

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [isComplete, setIsComplete] = useState(false)
  const [title, setTitle] = useState<string | null>(null)

  const novelId = parseInt(params.id)
  const chapterNumber = parseInt(params.number)
  const bottomRef = useRef<HTMLDivElement>(null)
  const hasStartedRef = useRef(false)

  useEffect(() => {
    if (!hasStartedRef.current) {
      hasStartedRef.current = true
      startGeneration()
    }
  }, [])

  useEffect(() => {
    // Auto-scroll to bottom when new content arrives
    if (bottomRef.current) {
      bottomRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [generatedContent])

  const startGeneration = async () => {
    setGenerating(true)
    clearContent()
    setError(null)
    setIsComplete(false)

    try {
      await streamChapterGeneration(
        novelId,
        chapterNumber,
        (chunk) => {
          appendContent(chunk)
        },
        () => {
          // On complete
          setIsComplete(true)
          setGenerating(false)
          loadChapter()
        },
        (errorMsg) => {
          // On error
          setError(errorMsg)
          setGenerating(false)
        }
      )
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start generation')
      setGenerating(false)
    }
  }

  const loadChapter = async () => {
    try {
      const chapter = await api.getChapter(novelId, chapterNumber)
      setCurrentChapter(chapter)
      setTitle(chapter.title)
    } catch (error) {
      console.error('Failed to load chapter:', error)
    }
  }

  const handleSaveAndContinue = () => {
    router.push(`/novels/${novelId}`)
  }

  const handleEdit = () => {
    router.push(`/novels/${novelId}/chapters/${chapterNumber}/edit`)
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
            Back to Novel
          </Link>
          <div className="flex items-center gap-4">
            <span className="text-sm text-muted-foreground">
              Chapter {chapterNumber}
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
                Generating Chapter {chapterNumber}
                {title && `: ${title}`}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {error ? (
                <div className="text-destructive">
                  <p className="font-semibold">Generation failed</p>
                  <p className="text-sm mt-1">{error}</p>
                  <Button onClick={startGeneration} className="mt-4">
                    Try Again
                  </Button>
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  {useChapterStore.getState().isGenerating ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span className="text-sm">Generating content...</span>
                    </>
                  ) : isComplete ? (
                    <>
                      <span className="text-green-600">✓</span>
                      <span className="text-sm">Generation complete!</span>
                    </>
                  ) : (
                    <span className="text-sm">Starting generation...</span>
                  )}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Generated content */}
          <Card>
            <CardContent className="pt-6">
              <div className="prose prose-sm max-w-none">
                {generatedContent ? (
                  <div className="whitespace-pre-wrap">{generatedContent}</div>
                ) : (
                  <div className="flex items-center justify-center py-12 text-muted-foreground">
                    <div className="text-center">
                      <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
                      <p>Waiting for content...</p>
                    </div>
                  </div>
                )}
              </div>
              <div ref={bottomRef} />
            </CardContent>
          </Card>

          {/* Actions */}
          {isComplete && (
            <div className="flex gap-4 mt-6">
              <Button onClick={handleSaveAndContinue}>
                Save and Continue
              </Button>
              <Button variant="outline" onClick={handleEdit}>
                Edit Chapter
              </Button>
            </div>
          )}

          {/* Word count */}
          {generatedContent && (
            <div className="mt-4 text-sm text-muted-foreground text-center">
              {generatedContent.split(/\s+/).filter(Boolean).length} words
            </div>
          )}
        </div>
      </main>
    </div>
  )
}
