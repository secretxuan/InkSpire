'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore, useLanguageStore } from '@/lib/store'

export default function Home() {
  const router = useRouter()
  const { user, isInitialized } = useAuthStore()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'

  useEffect(() => {
    if (!isInitialized) {
      return
    }
    if (user) {
      router.replace('/dashboard')
    }
  }, [isInitialized, user, router])

  if (!isInitialized) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center p-24">
        <div className="text-center">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary mx-auto"></div>
          <p className="mt-4 text-muted-foreground">{isZh ? '正在检查登录状态...' : 'Checking sign-in status...'}</p>
        </div>
      </main>
    )
  }

  if (user) {
    return null
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <div className="z-10 max-w-5xl w-full items-center justify-center font-mono text-sm">
        <h1 className="text-4xl font-bold text-center mb-4">
          {isZh ? '欢迎来到 InkSpire' : 'Welcome to InkSpire'}
        </h1>
        <p className="text-center text-muted-foreground mb-8">
          {isZh ? 'AI 驱动的小说生成平台' : 'AI-Powered Novel Generation Platform'}
        </p>
        <div className="flex gap-4 justify-center">
          <a
            href="/auth/login"
            className="px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90"
          >
            {isZh ? '登录' : 'Login'}
          </a>
          <a
            href="/auth/register"
            className="px-4 py-2 border border-input rounded-md hover:bg-accent"
          >
            {isZh ? '注册' : 'Register'}
          </a>
        </div>
      </div>
    </main>
  )
}
