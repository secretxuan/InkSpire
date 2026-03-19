'use client'

import { useLanguageStore } from '@/lib/store'
import { Button } from '@/components/ui/button'
import { Languages } from 'lucide-react'

export function LanguageSwitcher() {
  const { language, setLanguage } = useLanguageStore()

  return (
    <Button
      variant="outline"
      size="sm"
      onClick={() => setLanguage(language === 'zh' ? 'en' : 'zh')}
      className="gap-2"
    >
      <Languages className="h-4 w-4" />
      {language === 'zh' ? 'EN' : '中文'}
    </Button>
  )
}
