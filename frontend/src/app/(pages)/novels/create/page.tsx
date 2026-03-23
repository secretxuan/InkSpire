'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore, useLanguageStore } from '@/lib/store'
import { api } from '@/lib/api'
import { t, getGenreLabel, Language } from '@/lib/i18n'
import { Genre } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Select } from '@/components/ui/select'
import { ArrowLeft } from 'lucide-react'
import Link from 'next/link'

const GENRES: Genre[] = [
  // 当前后端支持的类型
  'fantasy',
  'sci_fi',
  'mystery',
  'romance',
  'thriller',
  'horror',
  'historical_fiction',
  'literary_fiction',
  'young_adult',
  'adventure',
  'general_fiction',
]

function getErrorMessage(err: unknown, language: Language): string {
  if (err && typeof err === 'object') {
    const maybeError = err as { userMessage?: unknown; message?: unknown }
    if (typeof maybeError.userMessage === 'string' && maybeError.userMessage.trim()) {
      return maybeError.userMessage
    }
    if (typeof maybeError.message === 'string' && maybeError.message.trim()) {
      return maybeError.message
    }
  }

  return language === 'zh' ? '创建小说失败，请重试' : 'Failed to create novel. Please try again.'
}

export default function CreateNovelPage() {
  const router = useRouter()
  const { user } = useAuthStore()
  const { language } = useLanguageStore()
  const [title, setTitle] = useState('')
  const [genre, setGenre] = useState<Genre>('general_fiction')
  const [idea, setIdea] = useState('')
  const [loading, setLoading] = useState(false)
  const [mounted, setMounted] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setMounted(true)
  }, [])

  useEffect(() => {
    if (mounted && !user) {
      router.push('/auth/login')
    }
  }, [mounted, user, router])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    if (!idea.trim()) {
      setError(language === 'zh' ? '请输入小说创意' : 'Please enter your story idea')
      return
    }

    if (idea.length < 10) {
      setError(language === 'zh' ? '小说创意至少需要10个字符' : 'Story idea must be at least 10 characters')
      return
    }

    setLoading(true)

    try {
      const novel = await api.createNovel({
        title: title || undefined,
        genre,
        original_idea: idea,
      })

      // Update the novel store
      const { addNovel } = await import('@/lib/store').then(m => m.useNovelStore.getState())
      addNovel(novel)

      router.push(`/novels/${novel.id}`)
    } catch (err: unknown) {
      console.error('Failed to create novel:', err)
      setError(getErrorMessage(err, language))
    } finally {
      setLoading(false)
    }
  }

  if (!mounted || !user) {
    return null
  }

  const genreOptions = GENRES.map((g) => ({
    value: g,
    label: getGenreLabel(g, language),
  }))

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <Link href="/dashboard" className="flex items-center text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="mr-2 h-4 w-4" />
            {t('common.back', language)}
          </Link>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-2xl mx-auto">
          <Card>
            <CardHeader>
              <CardTitle>{t('novel.create.title', language)}</CardTitle>
              <CardDescription>{t('novel.create.description', language)}</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-6">
                {error && (
                  <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-md text-sm">
                    {error}
                  </div>
                )}

                {/* Title */}
                <div>
                  <input
                    id="title"
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-ring bg-background"
                    placeholder={t('novel.create.titlePlaceholder', language)}
                  />
                </div>

                {/* Genre */}
                <Select
                  label={t('novel.create.genre', language)}
                  options={genreOptions}
                  value={genre}
                  onChange={(value) => setGenre(value as Genre)}
                />

                {/* Story Idea */}
                <div>
                  <label htmlFor="idea" className="block text-sm font-medium mb-2">
                    {t('novel.create.idea', language)}
                  </label>
                  <textarea
                    id="idea"
                    value={idea}
                    onChange={(e) => setIdea(e.target.value)}
                    rows={8}
                    className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-ring resize-none bg-background"
                    placeholder={t('novel.create.ideaPlaceholder', language)}
                    required
                  />
                  <p className="text-xs text-muted-foreground mt-1">
                    {idea.length} {t('novel.create.characters', language)} ({t('novel.create.minimum', language)})
                  </p>
                </div>

                {/* Actions */}
                <div className="flex gap-4">
                  <Button type="submit" disabled={loading || idea.length < 10}>
                    {loading ? t('novel.create.creating', language) : t('novel.create.createNovel', language)}
                  </Button>
                  <Link href="/dashboard">
                    <Button type="button" variant="outline">
                      {t('common.cancel', language)}
                    </Button>
                  </Link>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  )
}
