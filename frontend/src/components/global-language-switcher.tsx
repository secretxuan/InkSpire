'use client'

import { LanguageSwitcher } from '@/components/language-switcher'

export function GlobalLanguageSwitcher() {
  return (
    <div className="fixed bottom-4 right-4 z-50">
      <LanguageSwitcher />
    </div>
  )
}
