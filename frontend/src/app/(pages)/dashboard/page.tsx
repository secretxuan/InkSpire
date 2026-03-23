'use client'

import { useCallback, useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useAuthStore, useNovelStore, useLanguageStore } from '@/lib/store'
import { t, getGenreLabel } from '@/lib/i18n'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Plus, BookOpen, Clock } from 'lucide-react'
import { Settings } from 'lucide-react'

export default function DashboardPage() {
  const router = useRouter()
  const { user, logout, isInitialized } = useAuthStore()
  const { novels, setNovels } = useNovelStore()
  const { language } = useLanguageStore()
  const [loading, setLoading] = useState(true)

  const getErrorMessage = (err: unknown): string => {
    if (err && typeof err === 'object') {
      const obj = err as { userMessage?: string; message?: string }
      return obj.userMessage || obj.message || 'Failed to load novels'
    }
    return 'Failed to load novels'
  }

  const loadNovels = useCallback(async () => {
    try {
      const data = await api.listNovels()
      setNovels(data)
    } catch (error: unknown) {
      console.error('Failed to load novels:', error)
      const errorMessage = getErrorMessage(error)
      console.error('Error details:', errorMessage)
    } finally {
      setLoading(false)
    }
  }, [setNovels])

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

      await loadNovels()
    }
    checkAuth()
  }, [isInitialized, user, router, loadNovels])

  const handleCreateNovel = async () => {
    router.push('/novels/create')
  }

  const handleLogout = () => {
    logout()
    api.clearToken()
    router.push('/auth/login')
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-muted-foreground">{t('common.loading', language)}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold">InkSpire</h1>
          <div className="flex items-center gap-4">
            <Link
              href="/settings/llm"
              className="text-sm text-muted-foreground hover:text-foreground flex items-center gap-1"
            >
              <Settings className="h-4 w-4" />
              <span className="hidden sm:inline">LLM Settings</span>
            </Link>
            <span className="text-sm text-muted-foreground">{user?.username}</span>
            <Button variant="outline" size="sm" onClick={handleLogout}>
              {t('nav.logout', language)}
            </Button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-3xl font-bold">{t('dashboard.title', language)}</h2>
            <p className="text-muted-foreground mt-1">{t('dashboard.subtitle', language)}</p>
          </div>
          <Button onClick={handleCreateNovel}>
            <Plus className="mr-2 h-4 w-4" />
            {t('dashboard.newNovel', language)}
          </Button>
        </div>

        {novels.length === 0 ? (
          <Card className="text-center py-12">
            <CardContent>
              <BookOpen className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
              <h3 className="text-lg font-semibold mb-2">{t('dashboard.noNovels', language)}</h3>
              <p className="text-muted-foreground mb-4">{t('dashboard.noNovelsDescription', language)}</p>
              <Button onClick={handleCreateNovel}>
                <Plus className="mr-2 h-4 w-4" />
                {t('dashboard.createNovel', language)}
              </Button>
            </CardContent>
          </Card>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {novels.map((novel) => (
              <Link key={novel.id} href={`/novels/${novel.id}`}>
                <Card className="hover:shadow-lg transition-shadow cursor-pointer h-full">
                  <CardHeader>
                    <CardTitle className="line-clamp-1">{novel.title || (language === 'zh' ? '无标题' : 'Untitled')}</CardTitle>
                    <CardDescription className="flex items-center gap-2">
                      <span className="capitalize">{getGenreLabel(novel.genre || 'general_fiction', language)}</span>
                      <span>•</span>
                      <span className="capitalize">{novel.status}</span>
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground line-clamp-3 mb-4">
                      {novel.original_idea}
                    </p>
                    <div className="flex items-center text-xs text-muted-foreground">
                      <Clock className="mr-1 h-3 w-3" />
                      {new Date(novel.created_at).toLocaleDateString()}
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}
