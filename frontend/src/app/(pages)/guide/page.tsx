'use client'

import Link from 'next/link'
import { ArrowLeft, Compass } from 'lucide-react'
import { useLanguageStore } from '@/lib/store'
import { USER_GUIDE_LAST_UPDATED, USER_GUIDE_SECTIONS } from '../../../lib/user-guide'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Button } from '@/components/ui/button'

export default function UserGuidePage() {
  const { language } = useLanguageStore()
  const isZh = language === 'zh'

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b sticky top-0 bg-background z-10">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link href="/dashboard" className="flex items-center text-sm text-muted-foreground hover:text-foreground">
            <ArrowLeft className="mr-2 h-4 w-4" />
            {isZh ? '返回仪表盘' : 'Back to Dashboard'}
          </Link>
          <div className="text-sm text-muted-foreground">
            {isZh ? '导航更新日期' : 'Guide Updated'}: {USER_GUIDE_LAST_UPDATED}
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8 max-w-5xl">
        <div className="mb-8">
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Compass className="h-7 w-7" />
            {isZh ? '项目导航' : 'Project Navigation'}
          </h1>
          <p className="text-muted-foreground mt-2">
            {isZh
              ? '先看全项目入口与流程，再看细节功能说明和状态含义。'
              : 'Start with project-wide entries and workflow, then drill into feature details and statuses.'}
          </p>
        </div>

        <div className="space-y-6">
          {USER_GUIDE_SECTIONS.map((section) => (
            <Card key={section.id}>
              <CardHeader>
                <CardTitle>{isZh ? section.titleZh : section.titleEn}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {section.items.map((item, index) => (
                  <div key={`${section.id}-${index}`} className="border rounded-lg p-4">
                    <CardDescription className="text-base font-semibold text-foreground mb-1">
                      {isZh ? item.titleZh : item.titleEn}
                    </CardDescription>
                    <p className="text-sm text-muted-foreground mb-3">
                      {isZh ? item.descZh : item.descEn}
                    </p>
                    {item.path && (
                      <div className="mb-3">
                        <Link href={item.path}>
                          <Button size="sm" variant="outline">
                            {isZh ? '进入此功能' : 'Open This Feature'}
                          </Button>
                        </Link>
                      </div>
                    )}
                    <ol className="list-decimal list-inside text-sm space-y-1">
                      {(isZh ? item.stepsZh : item.stepsEn).map((step, stepIndex) => (
                        <li key={`${section.id}-${index}-step-${stepIndex}`}>{step}</li>
                      ))}
                    </ol>
                  </div>
                ))}
              </CardContent>
            </Card>
          ))}
        </div>
      </main>
    </div>
  )
}
