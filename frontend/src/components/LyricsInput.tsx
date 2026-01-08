import { useState, useCallback } from 'react'

interface LyricsInputProps {
  value: string
  onChange: (value: string) => void
  disabled?: boolean
}

const MAX_CHARACTERS = 2000

export function LyricsInput({ value, onChange, disabled = false }: LyricsInputProps) {
  const [isFocused, setIsFocused] = useState(false)

  const handleChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newValue = e.target.value
    if (newValue.length <= MAX_CHARACTERS) {
      onChange(newValue)
    }
  }, [onChange])

  const characterCount = value.length
  const isNearLimit = characterCount > MAX_CHARACTERS * 0.8
  const isAtLimit = characterCount >= MAX_CHARACTERS

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">
          Lyrics (Optional)
        </h3>
        <span className={`text-sm ${
          isAtLimit ? 'text-red-600' : isNearLimit ? 'text-yellow-600' : 'text-gray-500'
        }`}>
          {characterCount}/{MAX_CHARACTERS}
        </span>
      </div>
      
      <div className="relative">
        <textarea
          value={value}
          onChange={handleChange}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          disabled={disabled}
          placeholder="Add song lyrics to enhance the visual generation with thematic elements and emotional context..."
          className={`w-full h-32 p-3 border rounded-md resize-none transition-colors ${
            disabled
              ? 'bg-gray-50 border-gray-200 text-gray-500 cursor-not-allowed'
              : isFocused
              ? 'border-blue-400 ring-1 ring-blue-400'
              : 'border-gray-300 hover:border-gray-400'
          }`}
        />
        
        {value && !disabled && (
          <button
            onClick={() => onChange('')}
            className="absolute top-2 right-2 text-gray-400 hover:text-gray-600 p-1"
            title="Clear lyrics"
          >
            ✕
          </button>
        )}
      </div>
      
      <p className="text-sm text-gray-500 mt-2">
        Adding lyrics helps generate more thematically relevant artwork by analyzing emotional content and imagery.
      </p>
    </div>
  )
}