'use client'

import { useEffect } from 'react'
import { useAuthStore } from '@/lib/store'

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const { setAuth, setInitialized } = useAuthStore()

  useEffect(() => {
    // Restore auth state from localStorage on client side only
    const token = localStorage.getItem('access_token')
    const userStr = localStorage.getItem('user')

    if (token && userStr) {
      try {
        const user = JSON.parse(userStr)
        setAuth(user, token)
      } catch (e) {
        console.error('Failed to restore auth state:', e)
        localStorage.removeItem('access_token')
        localStorage.removeItem('user')
      }
    }

    // Mark as initialized
    setInitialized()
  }, [setAuth, setInitialized])

  return <>{children}</>
}
