'use client'

import { useEffect, useState, useRef } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { api } from '@/lib/api'
import { useAuthStore, useLanguageStore } from '@/lib/store'
import { t } from '@/lib/i18n'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog } from '@/components/ui/dialog'
import { ArrowLeft, MessageSquare, Send, Loader2, CheckCircle, RotateCcw } from 'lucide-react'
import { Textarea } from '@/components/ui/textarea'
import { Input } from '@/components/ui/input'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

export default function DialoguePage({ params }: { params: { id: string } }) {
  const router = useRouter()
  const { user, isInitialized } = useAuthStore()
  const { language } = useLanguageStore()
  const [messages, setMessages] = useState<Message[]>([])
  const [currentQuestion, setCurrentQuestion] = useState<string>('')
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sending, setSending] = useState(false)
  const [completing, setCompleting] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [briefOutline, setBriefOutline] = useState<string | null>(null)
  const [targetChapters, setTargetChapters] = useState(20)
  const [infoDialogOpen, setInfoDialogOpen] = useState(false)
  const [infoDialogTitle, setInfoDialogTitle] = useState('')
  const [infoDialogMessage, setInfoDialogMessage] = useState('')

  // Use ref to track initialization (synchronous update, prevents React 18 Strict Mode double-calls)
  const hasInitializedRef = useRef(false)

  const novelId = parseInt(params.id)

  const showInfoDialog = (title: string, message: string) => {
    setInfoDialogTitle(title)
    setInfoDialogMessage(message)
    setInfoDialogOpen(true)
  }

  useEffect(() => {
    // Wait for auth state to be initialized
    if (!isInitialized) {
      return
    }

    // Only redirect to login if initialized and no user
    if (!user) {
      router.push('/auth/login')
      return
    }

    // Prevent multiple initializations (React 18 Strict Mode double-render)
    // Using ref because it updates synchronously
    if (hasInitializedRef.current) {
      return
    }

    loadNovel()
    hasInitializedRef.current = true

    // Cleanup function to reset ref when component unmounts
    return () => {
      hasInitializedRef.current = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user, isInitialized, novelId])

  const getErrorMessage = (error: unknown) => {
    if (error && typeof error === 'object') {
      const err = error as { userMessage?: string; response?: { data?: { detail?: string } } }
      return err.userMessage || err.response?.data?.detail || '未知错误'
    }
    return '未知错误'
  }

  const loadNovel = async () => {
    setLoading(true)
    try {
      const data = await api.getNovel(novelId)

      // Only start new dialogue if there are no user responses yet
      // This prevents restarting dialogue when page reloads or re-renders
      const hasUserResponses = data.user_responses && data.user_responses !== '{}'

      if (!hasUserResponses && messages.length === 0 && !currentQuestion) {
        const response = await api.startDialogue(novelId)
        if (response.questions && response.questions.length > 0) {
          // Add first question as assistant message
          const firstQuestion = response.questions[0]
          setCurrentQuestion(firstQuestion)
          setMessages([{ role: 'assistant', content: firstQuestion }])
        }
      }
    } catch (error) {
      console.error('Failed to load novel:', error)
      router.push('/dashboard')
    } finally {
      setLoading(false)
    }
  }

  const handleSendMessage = async () => {
    if (!input.trim() || !currentQuestion) return

    const userMessage = input.trim()
    setInput('')

    // 添加用户消息
    setMessages(prev => [...prev, { role: 'user', content: userMessage }])
    setSending(true)

    try {
      // 调用后端对话API
      const response = await api.sendDialogueMessage(novelId, {
        question: currentQuestion,
        answer: userMessage
      })

      if (response.dialogue_complete) {
        // 对话完成
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: language === 'zh' ? '太好了！我已经收集到足够的信息，现在可以生成大纲了。点击"完成对话并生成大纲"按钮继续。' : 'Excellent! I have gathered enough information. Click "Complete & Generate Outline" to continue.'
        }])
        setCurrentQuestion('')
      } else if (response.follow_up_question) {
        // 显示下一个问题
        setCurrentQuestion(response.follow_up_question)
        setMessages(prev => [...prev, { role: 'assistant', content: response.follow_up_question! }])
      }
    } catch (error: unknown) {
      console.error('Failed to send message:', error)
      const errorMessage = getErrorMessage(error)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: language === 'zh' ? '抱歉，出现了错误：' + errorMessage : 'Sorry, an error occurred: ' + errorMessage
      }])
    } finally {
      setSending(false)
    }
  }

  const handleComplete = async () => {
    if (messages.length === 0) {
      showInfoDialog(
        language === 'zh' ? '提示' : 'Notice',
        language === 'zh' ? '请先进行一些对话' : 'Please have some dialogue first'
      )
      return
    }

    setCompleting(true)
    try {
      // 结束对话并获取简要大纲
      const response = await api.endDialogue(novelId)
      setBriefOutline(response.brief_outline)
    } catch (error: unknown) {
      console.error('Failed to complete dialogue:', error)
      const errorMessage = getErrorMessage(error)
      showInfoDialog(
        language === 'zh' ? '操作失败' : 'Operation Failed',
        language === 'zh' ? '完成对话失败：' + errorMessage : 'Failed to complete dialogue: ' + errorMessage
      )
    } finally {
      setCompleting(false)
    }
  }

  const handleConfirmOutline = async () => {
    setConfirming(true)
    try {
      // 确认简要大纲并生成详细大纲
      await api.confirmOutline(novelId, { target_chapters: targetChapters })
      router.push(`/novels/${novelId}/outline`)
    } catch (error: unknown) {
      console.error('Failed to confirm outline:', error)
      const errorMessage = getErrorMessage(error)
      showInfoDialog(
        language === 'zh' ? '生成失败' : 'Generation Failed',
        language === 'zh' ? '生成大纲失败：' + errorMessage : 'Failed to generate outline: ' + errorMessage
      )
      setConfirming(false)
    }
  }

  const handleRestart = () => {
    // 重置状态
    setMessages([])
    setCurrentQuestion('')
    setInput('')
    setBriefOutline(null)
    loadNovel()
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

  // Show brief outline confirmation
  if (briefOutline) {
    return (
      <div className="min-h-screen bg-background">
        {/* Header */}
        <header className="border-b">
          <div className="container mx-auto px-4 py-4">
            <Link href={`/novels/${novelId}`} className="flex items-center text-sm text-muted-foreground hover:text-foreground">
              <ArrowLeft className="mr-2 h-4 w-4" />
              {t('common.back', language)}
            </Link>
          </div>
        </header>

        {/* Main content */}
        <main className="container mx-auto px-4 py-8 max-w-4xl">
          {/* Header */}
          <div className="mb-8">
            <div className="flex items-center gap-3 mb-4">
              <CheckCircle className="h-8 w-8 text-green-500" />
              <h1 className="text-3xl font-bold">
                {language === 'zh' ? '简要大纲确认' : 'Brief Outline Confirmation'}
              </h1>
            </div>
            <p className="text-muted-foreground">
              {language === 'zh'
                ? '基于我们的对话，这是为您生成的小小说简要大纲。请确认后生成详细大纲。'
                : 'Based on our dialogue, here is a brief outline for your novel. Please confirm before generating the detailed outline.'}
            </p>
          </div>

          {/* Brief outline */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>
                {language === 'zh' ? '简要大纲' : 'Brief Outline'}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="prose prose-sm max-w-none whitespace-pre-wrap">
                {briefOutline}
              </div>
            </CardContent>
          </Card>

          {/* Actions */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle>{language === 'zh' ? '确认篇幅' : 'Confirm Length'}</CardTitle>
              <CardDescription>
                {language === 'zh'
                  ? '设置目标章节数，后续详细大纲将按该规模生成。'
                  : 'Set the target number of chapters for detailed outline generation.'}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="max-w-xs">
                <Input
                  type="number"
                  min={5}
                  max={200}
                  step={1}
                  value={targetChapters}
                  onChange={(e) => {
                    const v = parseInt(e.target.value, 10)
                    if (!Number.isNaN(v)) {
                      setTargetChapters(Math.min(200, Math.max(5, v)))
                    }
                  }}
                />
                <p className="text-xs text-muted-foreground mt-2">
                  {language === 'zh' ? '建议范围：5-200 章' : 'Recommended range: 5-200 chapters'}
                </p>
              </div>
            </CardContent>
          </Card>

          <div className="flex gap-4">
            <Button
              onClick={handleConfirmOutline}
              disabled={confirming}
              className="flex-1"
            >
              {confirming ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  {language === 'zh' ? '生成详细大纲中...' : 'Generating detailed outline...'}
                </>
              ) : (
                <>
                  <CheckCircle className="mr-2 h-4 w-4" />
                  {language === 'zh' ? '确认并生成详细大纲' : 'Confirm & Generate Detailed Outline'}
                </>
              )}
            </Button>
            <Button
              onClick={handleRestart}
              variant="outline"
              disabled={confirming}
            >
              <RotateCcw className="mr-2 h-4 w-4" />
              {language === 'zh' ? '重新开始对话' : 'Restart Dialogue'}
            </Button>
          </div>
        </main>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <Link href={`/novels/${novelId}`} className="flex items-center text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="mr-2 h-4 w-4" />
            {t('common.back', language)}
          </Link>
        </div>
      </header>

      {/* Main content */}
      <main className="container mx-auto px-4 py-8 max-w-3xl">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-3 mb-4">
            <MessageSquare className="h-8 w-8 text-primary" />
            <h1 className="text-3xl font-bold">
              {language === 'zh' ? '故事对话' : 'Story Dialogue'}
            </h1>
          </div>
          <p className="text-muted-foreground">
            {language === 'zh'
              ? '通过多轮对话，帮助AI更好地理解您的故事创意'
              : 'Help the AI better understand your story idea through multi-turn dialogue'}
          </p>
        </div>

        {/* Chat area */}
        <Card className="mb-4">
          <CardHeader>
            <CardTitle>
              {language === 'zh' ? '对话历史' : 'Conversation History'}
            </CardTitle>
            <CardDescription>
              {language === 'zh' ? 'AI会问您一些问题来完善故事设定' : 'The AI will ask questions to refine your story'}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {messages.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground">
                <p>
                  {language === 'zh'
                    ? '对话尚未开始。发送第一条消息开始对话...'
                    : 'Dialogue has not started yet. Send a message to begin...'}
                </p>
              </div>
            ) : (
              messages.map((message, index) => (
                <div
                  key={index}
                  className={`flex ${
                    message.role === 'user' ? 'justify-end' : 'justify-start'
                  }`}
                >
                  <div
                    className={`max-w-[80%] rounded-lg px-4 py-2 ${
                      message.role === 'user'
                        ? 'bg-primary text-primary-foreground'
                        : 'bg-muted'
                    }`}
                  >
                    {message.content}
                  </div>
                </div>
              ))
            )}

            {sending && (
              <div className="flex justify-start">
                <div className="bg-muted rounded-lg px-4 py-2">
                  <Loader2 className="h-4 w-4 animate-spin inline mr-2" />
                  {language === 'zh' ? '思考中...' : 'Thinking...'}
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Input area */}
        <Card className="mb-4">
          <CardContent className="pt-6">
            <div className="flex gap-2">
              <Textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={
                  language === 'zh'
                    ? '输入您的回复...'
                    : 'Type your response...'
                }
                className="flex-1 min-h-[100px]"
                disabled={sending}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey && !sending) {
                    e.preventDefault()
                    handleSendMessage()
                  }
                }}
              />
              <Button
                onClick={handleSendMessage}
                disabled={sending || !input.trim()}
                size="sm"
                className="self-end"
              >
                <Send className="h-4 w-4" />
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Actions */}
        <div className="grid grid-cols-3 gap-4">
          <Button
            onClick={handleComplete}
            disabled={messages.length === 0 || sending || completing}
            variant="outline"
          >
            {completing ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                {language === 'zh' ? '生成中...' : 'Generating...'}
              </>
            ) : (
              <>
                <CheckCircle className="mr-2 h-4 w-4" />
                {language === 'zh' ? '我满意了' : "I'm satisfied"}
              </>
            )}
          </Button>
          <Button
            onClick={handleComplete}
            disabled={messages.length === 0 || sending || completing}
            variant="default"
            className="font-semibold"
          >
            {completing ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                {language === 'zh' ? '生成中...' : 'Generating...'}
              </>
            ) : (
              <>
                <CheckCircle className="mr-2 h-4 w-4" />
                {language === 'zh' ? '停止提问，直接生成' : 'Stop & Generate'}
              </>
            )}
          </Button>
          <Link href={`/novels/${novelId}`}>
            <Button variant="outline" className="w-full">
              {language === 'zh' ? '稍后再说' : 'Later'}
            </Button>
          </Link>
        </div>
      </main>

      <Dialog
        open={infoDialogOpen}
        title={infoDialogTitle}
        description={infoDialogMessage}
        hideCancel
        confirmText={language === 'zh' ? '知道了' : 'OK'}
        onCancel={() => setInfoDialogOpen(false)}
        onConfirm={() => setInfoDialogOpen(false)}
      />
    </div>
  )
}
