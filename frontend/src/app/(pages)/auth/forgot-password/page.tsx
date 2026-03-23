'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { ArrowLeft, Mail } from 'lucide-react'

export default function ForgotPasswordPage() {
  const router = useRouter()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      // Call the forgot password API
      await api.forgotPassword(email)
      setSuccess(true)
    } catch (err: any) {
      console.error('Password reset request failed:', err)
      setError(isZh ? '发送重置邮件失败，请重试。' : 'Failed to send password reset email. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader>
            <div className="mx-auto mb-4 h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center">
              <Mail className="h-6 w-6 text-primary" />
            </div>
            <CardTitle className="text-2xl text-center">Check Your Email</CardTitle>
            <CardDescription className="text-center">
              {isZh ? '如果该邮箱存在账号，我们已发送密码重置链接。' : "We've sent a password reset link to your email address if an account exists."}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <p className="text-sm text-muted-foreground text-center">
                {isZh ? '请检查邮箱并点击链接重置密码。' : 'Please check your email and click the link to reset your password.'}
              </p>
              <Button
                onClick={() => router.push('/auth/login')}
                className="w-full"
                variant="outline"
              >
                {isZh ? '返回登录' : 'Back to Login'}
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle className="text-2xl">{isZh ? '忘记密码？' : 'Forgot Password?'}</CardTitle>
          <CardDescription>
            {isZh ? '输入你的邮箱，我们会发送重置密码链接。' : "Enter your email address and we'll send you a link to reset your password."}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-md text-sm border border-destructive/20">
                <div className="flex items-center gap-2">
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                  </svg>
                  <span>{error}</span>
                </div>
              </div>
            )}

            <div>
              <label htmlFor="email" className="block text-sm font-medium mb-2">
                {isZh ? '邮箱地址' : 'Email Address'}
              </label>
              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-3 py-2 border border-input rounded-md focus:outline-none focus:ring-2 focus:ring-ring"
                placeholder={isZh ? 'your@email.com' : 'your@email.com'}
                required
              />
            </div>

            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? (isZh ? '发送中...' : 'Sending...') : (isZh ? '发送重置链接' : 'Send Reset Link')}
            </Button>

            <div className="text-center space-y-2">
              <Link
                href="/auth/login"
                className="text-sm text-muted-foreground hover:text-foreground inline-flex items-center gap-1"
              >
                <ArrowLeft className="h-3 w-3" />
                {isZh ? '返回登录' : 'Back to Login'}
              </Link>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
