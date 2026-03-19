'use client'

import * as React from 'react'
import { ChevronDown } from 'lucide-react'

export interface SelectProps extends Omit<React.SelectHTMLAttributes<HTMLSelectElement>, 'onChange'> {
  label?: string
  options: { value: string; label: string }[]
  error?: string
  onChange?: (value: string) => void
}

const Select = React.forwardRef<HTMLSelectElement, SelectProps>(
  ({ className = '', label, options, error, onChange, value, ...props }, ref) => {
    const id = React.useId()

    const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
      if (onChange) {
        onChange(e.target.value)
      }
    }

    return (
      <div className="w-full">
        {label && (
          <label htmlFor={id} className="block text-sm font-medium mb-2 text-foreground">
            {label}
          </label>
        )}
        <div className="relative">
          <select
            id={id}
            ref={ref}
            value={value}
            onChange={handleChange}
            className={`
              w-full px-3 py-2 pr-10
              border border-input rounded-md
              bg-background text-foreground
              focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2
              appearance-none
              transition-colors
              disabled:opacity-50 disabled:cursor-not-allowed
              ${error ? 'border-destructive focus:ring-destructive' : ''}
              ${className}
            `}
            {...props}
          >
            {options.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 pointer-events-none text-muted-foreground" />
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
