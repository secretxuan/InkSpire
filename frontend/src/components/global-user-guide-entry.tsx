'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { Compass } from 'lucide-react'
import { useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'

export function GlobalUserGuideEntry() {
  const pathname = usePathname()
  const { language } = useLanguageStore()
  const isZh = language === 'zh'

  if (pathname === '/guide') {
    return null
  }

  return (
    <div className="fixed top-4 right-4 z-50">
      <Link href="/guide">
        <Button variant="outline" size="sm" className="shadow-sm bg-background/95 backdrop-blur">
          <Compass className="h-4 w-4 mr-1" />
          {isZh ? '项目导航' : 'Project Guide'}
        </Button>
      </Link>
    </div>
  )
}
