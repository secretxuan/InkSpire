'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useAuthStore, useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'

export default function LoginPage() {
  const router = useRouter()
  const { setAuth } = useAuthStore()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const response = await api.login(username, password)
      api.setToken(response.access_token)

      // Get user info
      const user = await api.getCurrentUser()
      setAuth(user, response.access_token)

      router.push('/dashboard')
    } catch (err: any) {
      console.error('Login error:', err)
      const errorMessage = err.userMessage ||
                          err.response?.data?.detail ||
                          err.response?.data?.error ||
                          err.message ||
              (isZh ? '登录失败，请检查账号密码后重试。' : 'Login failed. Please check your credentials and try again.')
      setError(typeof errorMessage === 'string' ? errorMessage : JSON.stringify(errorMessage))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle className="text-2xl">{isZh ? '欢迎来到 InkSpire' : 'Welcome to InkSpire'}</CardTitle>
          <CardDescription>{isZh ? '登录你的账号以继续' : 'Sign in to your account to continue'}</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-md text-sm border border-destructive/20 animate-shake">
                <div className="flex items-center gap-2">
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                  </svg>
                  <span>{error}</span>
                </div>
              </div>
            )}

            <div>
              <label htmlFor="username" className="block text-sm font-medium mb-2">
                {isZh ? '用户名' : 'Username'}
              </label>
              <input
                id="username"
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-ring"
                required
              />
            </div>

            <div>
              <label htmlFor="password" className="block text-sm font-medium mb-2">
                {isZh ? '密码' : 'Password'}
              </label>
              <input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-ring"
                required
              />
              <div className="mt-2 text-right">
                <Link href="/auth/forgot-password" className="text-sm text-primary hover:underline">
                  {isZh ? '忘记密码？' : 'Forgot password?'}
                </Link>
              </div>
            </div>

            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? (isZh ? '登录中...' : 'Signing in...') : (isZh ? '登录' : 'Sign In')}
            </Button>

            <p className="text-center text-sm text-muted-foreground">
              {isZh ? '还没有账号？' : "Don't have an account?"}{' '}
              <Link href="/auth/register" className="text-primary hover:underline">
                {isZh ? '注册' : 'Register'}
              </Link>
            </p>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
