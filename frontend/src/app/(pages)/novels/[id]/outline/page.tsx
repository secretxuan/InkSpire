'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, FileText, Edit, Loader2, MessageSquare } from 'lucide-react'
import { Novel } from '@/types'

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
  const [outline, setOutline] = useState<OutlineData | null>(null)
  const [novel, setNovel] = useState<Novel | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [generating, setGenerating] = useState(false)

  const novelId = parseInt(params.id)

  useEffect(() => {
    loadData()
  }, [novelId])

  const loadData = async () => {
    try {
      const [novelData, outlineData] = await Promise.all([
        api.getNovel(novelId),
        fetchOutline(novelId),
      ])
      setNovel(novelData)
      setOutline(outlineData)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load outline')
    } finally {
      setLoading(false)
    }
  }

  const fetchOutline = async (id: number) => {
    try {
      const response = await fetch(`/api/v1/novels/${id}/outline`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
        },
      })
      if (response.ok) {
        return await response.json()
      }
      return null
    } catch {
      return null
    }
  }

  const handleRegenerate = async () => {
    if (!confirm('Are you sure you want to regenerate the outline? This will replace the current outline.')) {
      return
    }

    setGenerating(true)
    setError(null)

    try {
      await api.generateOutline(novelId)
      await loadData()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to regenerate outline')
    } finally {
      setGenerating(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
          <p className="text-muted-foreground">Loading outline...</p>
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
              Back to Novel
            </Link>
          </div>
        </header>
        <main className="container mx-auto px-4 py-8">
          <Card>
            <CardContent className="text-center py-12">
              <p className="text-destructive mb-4">{error}</p>
              <Button onClick={() => router.push(`/novels/${novelId}`)}>Back to Novel</Button>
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
              Back to Novel
            </Link>
          </div>
        </header>
        <main className="container mx-auto px-4 py-8">
          <div className="max-w-4xl mx-auto">
            <Card>
              <CardHeader>
                <CardTitle>No Outline Found</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground mb-6">
                  This novel doesn't have an outline yet. Let's clarify your story idea first through a dialogue.
                </p>
                <Link href={`/novels/${novelId}/dialogue`} className="block">
                  <Button className="w-full">
                    <MessageSquare className="mr-2 h-4 w-4" />
                    Start Dialogue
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
              {outline.total_chapters} chapters
            </span>
            <Button size="sm" variant="outline" onClick={handleRegenerate}>
              <Edit className="h-4 w-4 mr-2" />
              Regenerate
            </Button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          {/* Outline info */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-6 w-6" />
                Novel Outline
              </CardTitle>
              <div className="flex gap-4 text-sm text-muted-foreground">
                <span>{outline.total_chapters} chapters</span>
                <span>Updated {new Date(outline.updated_at).toLocaleDateString()}</span>
              </div>
            </CardHeader>
          </Card>

          {/* Outline content */}
          <Card>
            <CardContent className="pt-6">
              <div className="prose prose-sm max-w-none whitespace-pre-wrap">
                {outline.content}
              </div>
            </CardContent>
          </Card>

          {/* Info */}
          <Card className="mt-6 border-blue-200 bg-blue-50 dark:bg-blue-950">
            <CardContent className="pt-6">
              <h3 className="font-semibold mb-2">💡 Tips</h3>
              <ul className="text-sm space-y-1 text-muted-foreground">
                <li>• This outline serves as the blueprint for your novel</li>
                <li>• Each chapter will be generated following this structure</li>
                <li>• You can regenerate the outline if you want to change the direction</li>
                <li>• The outline helps maintain consistency throughout the story</li>
              </ul>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}
