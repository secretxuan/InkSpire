import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { AuthProvider } from '@/components/providers'
import { GlobalLanguageSwitcher } from '@/components/global-language-switcher'
import { GlobalUserGuideEntry } from '@/components/global-user-guide-entry'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'InkSpire - AI Novel Generation Platform',
  description: 'Create amazing novels with the power of AI',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <AuthProvider>
          <GlobalUserGuideEntry />
          <GlobalLanguageSwitcher />
          {children}
        </AuthProvider>
      </body>
    </html>
  )
}
