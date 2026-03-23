'use client'

import * as React from 'react'
import { Check, ChevronDown } from 'lucide-react'

export interface SelectProps {
  label?: string
  options: { value: string; label: string }[]
  error?: string
  className?: string
  disabled?: boolean
  name?: string
  placeholder?: string
  onChange?: (value: string) => void
  value?: string
}

const Select = React.forwardRef<HTMLButtonElement, SelectProps>(
  ({ className = '', label, options, error, onChange, value, disabled, name, placeholder }, ref) => {
    const id = React.useId()
    const [open, setOpen] = React.useState(false)
    const containerRef = React.useRef<HTMLDivElement>(null)

    const selectedOption = React.useMemo(
      () => options.find((option) => option.value === value) || options[0],
      [options, value]
    )

    React.useEffect(() => {
      const onMouseDown = (event: MouseEvent) => {
        if (!containerRef.current) return
        if (!containerRef.current.contains(event.target as Node)) {
          setOpen(false)
        }
      }

      const onKeyDown = (event: KeyboardEvent) => {
        if (event.key === 'Escape') {
          setOpen(false)
        }
      }

      document.addEventListener('mousedown', onMouseDown)
      document.addEventListener('keydown', onKeyDown)
      return () => {
        document.removeEventListener('mousedown', onMouseDown)
        document.removeEventListener('keydown', onKeyDown)
      }
    }, [])

    const handleSelect = (nextValue: string) => {
      if (onChange) {
        onChange(nextValue)
      }
      setOpen(false)
    }

    return (
      <div className="w-full" ref={containerRef}>
        {label && (
          <label htmlFor={id} className="block text-sm font-medium mb-2 text-foreground">
            {label}
          </label>
        )}
        <div className="relative">
          {name && <input type="hidden" name={name} value={value || ''} />}
          <button
            id={id}
            ref={ref}
            type="button"
            disabled={disabled}
            onClick={() => setOpen((prev) => !prev)}
            aria-expanded={open}
            aria-haspopup="listbox"
            className={`
              w-full px-3 py-2.5 pr-10 text-left
              border rounded-lg
              bg-background text-foreground shadow-sm
              focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2
              transition-all duration-150
              hover:border-primary/40
              disabled:opacity-50 disabled:cursor-not-allowed
              ${open ? 'border-primary/70 ring-2 ring-ring/20' : 'border-input'}
              ${error ? 'border-destructive focus:ring-destructive ring-destructive/20' : ''}
              ${className}
            `}
          >
            <span className="block truncate">{selectedOption?.label || placeholder || ''}</span>
            <ChevronDown
              className={`absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 pointer-events-none text-muted-foreground transition-transform ${open ? 'rotate-180' : ''}`}
            />
          </button>

          {open && !disabled && (
            <div
              role="listbox"
              className="absolute z-50 mt-2 w-full rounded-xl border border-border bg-popover shadow-xl p-1 max-h-64 overflow-auto"
            >
              {options.map((option) => {
                const active = option.value === value
                return (
                  <button
                    key={option.value}
                    type="button"
                    role="option"
                    aria-selected={active}
                    onClick={() => handleSelect(option.value)}
                    className={`w-full px-3 py-2 text-left rounded-md text-sm transition-colors flex items-center justify-between ${
                      active ? 'bg-primary text-primary-foreground' : 'text-foreground hover:bg-accent'
                    }`}
                  >
                    <span className="truncate">{option.label}</span>
                    {active && <Check className="h-4 w-4 ml-2 shrink-0" />}
                  </button>
                )
              })}
            </div>
          )}
        </div>
        {error && (
          <p className="text-sm text-destructive mt-1">{error}</p>
        )}
      </div>
    )
  }
)

Select.displayName = 'Select'

export { Select }
