import { useRef, useState } from 'react'
import { formatFileSize, formatDuration } from '../lib/fileUtils'

interface FileUploadProps {
  onFileSelect: (file: File) => void
  file: File | null
  duration?: number
  isValidating: boolean
  validationError: string | null
  onClear: () => void
}

export function FileUpload({
  onFileSelect,
  file,
  duration,
  isValidating,
  validationError,
  onClear,
}: FileUploadProps) {
  const [isDragOver, setIsDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
    
    const files = e.dataTransfer.files
    if (files.length > 0) {
      onFileSelect(files[0])
    }
  }

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      onFileSelect(files[0])
    }
  }

  const handleClick = () => {
    fileInputRef.current?.click()
  }

  if (file) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md border-2 border-green-200">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">Selected File</h3>
          <button
            onClick={onClear}
            className="text-red-600 hover:text-red-800 font-medium"
          >
            Remove
          </button>
        </div>
        
        <div className="space-y-2">
          <p className="font-medium text-gray-900">{file.name}</p>
          <div className="flex gap-4 text-sm text-gray-600">
            <span>Size: {formatFileSize(file.size)}</span>
            {duration && <span>Duration: {formatDuration(duration)}</span>}
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer ${
          isDragOver
            ? 'border-blue-400 bg-blue-50'
            : validationError
            ? 'border-red-300 bg-red-50'
            : 'border-gray-300 hover:border-gray-400'
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={handleClick}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept="audio/*"
          onChange={handleFileInputChange}
          className="hidden"
        />
        
        {isValidating ? (
          <div className="space-y-2">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
            <p className="text-gray-600">Validating file...</p>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="text-4xl text-gray-400">🎵</div>
            <div>
              <p className="text-lg font-medium text-gray-900 mb-2">
                Drop your audio file here
              </p>
              <p className="text-gray-600 mb-4">
                or click to browse files
              </p>
              <p className="text-sm text-gray-500">
                Supports MP3, WAV, FLAC, OGG, AAC • Max 20MB • Max 4 minutes
              </p>
            </div>
          </div>
        )}
      </div>
      
      {validationError && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <p className="text-red-700 text-sm">{validationError}</p>
        </div>
      )}
    </div>
  )
}