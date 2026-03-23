'use client'

import * as React from 'react'
import { Button } from '@/components/ui/button'

interface DialogProps {
  open: boolean
  title: string
  description?: string
  confirmText?: string
  cancelText?: string
  hideCancel?: boolean
  onConfirm: () => void
  onCancel: () => void
  loading?: boolean
  destructive?: boolean
}

export function Dialog({
  open,
  title,
  description,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  hideCancel = false,
  onConfirm,
  onCancel,
  loading = false,
  destructive = false,
}: DialogProps) {
  React.useEffect(() => {
    if (!open) return

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape' && !loading) {
        onCancel()
      }
    }

    const originalOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    document.addEventListener('keydown', onKeyDown)

    return () => {
      document.body.style.overflow = originalOverflow
      document.removeEventListener('keydown', onKeyDown)
    }
  }, [open, loading, onCancel])

  if (!open) {
    return null
  }

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
      <button
        type="button"
        className="absolute inset-0 bg-black/45 backdrop-blur-[1px]"
        onClick={() => {
          if (!loading) onCancel()
        }}
        aria-label="Close dialog overlay"
      />
      <div className="relative w-full max-w-lg rounded-2xl border border-border bg-background p-6 shadow-2xl">
        <h2 className="text-2xl font-semibold text-foreground mb-3">{title}</h2>
        {description && <p className="text-muted-foreground mb-6 leading-7">{description}</p>}

        <div className="flex justify-end gap-3">
          {!hideCancel && (
            <Button type="button" variant="outline" onClick={onCancel} disabled={loading}>
              {cancelText}
            </Button>
          )}
          <Button
            type="button"
            variant={destructive ? 'destructive' : 'default'}
            onClick={onConfirm}
            disabled={loading}
          >
            {confirmText}
          </Button>
        </div>
      </div>
    </div>
  )
}
