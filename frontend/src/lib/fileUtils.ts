// File validation and processing utilities

const SUPPORTED_AUDIO_TYPES = [
  'audio/mpeg',     // MP3
  'audio/wav',      // WAV
  'audio/x-wav',    // WAV (alternative)
  'audio/flac',     // FLAC
  'audio/ogg',      // OGG
  'audio/aac',      // AAC
  'audio/mp4',      // AAC (alternative)
]

const MAX_FILE_SIZE = 20 * 1024 * 1024 // 20MB
const MAX_DURATION = 240 // 4 minutes in seconds

export interface FileValidationResult {
  isValid: boolean
  error?: string
  file?: File
  duration?: number
}

export function validateAudioFile(file: File): FileValidationResult {
  // Check file type
  if (!SUPPORTED_AUDIO_TYPES.includes(file.type)) {
    return {
      isValid: false,
      error: `Unsupported file type: ${file.type}. Please use MP3, WAV, FLAC, OGG, or AAC files.`
    }
  }

  // Check file size
  if (file.size > MAX_FILE_SIZE) {
    const sizeMB = Math.round(file.size / (1024 * 1024))
    return {
      isValid: false,
      error: `File too large: ${sizeMB}MB. Maximum size is 20MB.`
    }
  }

  return {
    isValid: true,
    file
  }
}

export function getAudioDuration(file: File): Promise<number> {
  return new Promise((resolve, reject) => {
    const audio = new Audio()
    const url = URL.createObjectURL(file)
    
    audio.addEventListener('loadedmetadata', () => {
      URL.revokeObjectURL(url)
      resolve(audio.duration)
    })
    
    audio.addEventListener('error', () => {
      URL.revokeObjectURL(url)
      reject(new Error('Could not load audio file'))
    })
    
    audio.src = url
  })
}

export async function validateAudioFileWithDuration(file: File): Promise<FileValidationResult> {
  const basicValidation = validateAudioFile(file)
  if (!basicValidation.isValid) {
    return basicValidation
  }

  try {
    const duration = await getAudioDuration(file)
    
    if (duration > MAX_DURATION) {
      const minutes = Math.floor(duration / 60)
      const seconds = Math.floor(duration % 60)
      return {
        isValid: false,
        error: `Audio too long: ${minutes}:${seconds.toString().padStart(2, '0')}. Maximum duration is 4:00.`
      }
    }

    return {
      isValid: true,
      file,
      duration
    }
  } catch (error) {
    // If duration detection fails, reject the file for safety
    return {
      isValid: false,
      error: 'Could not determine audio duration. Please ensure the file is a valid audio format.'
    }
  }
}

export function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 Bytes'
  
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

export function formatDuration(seconds: number): string {
  const minutes = Math.floor(seconds / 60)
  const remainingSeconds = Math.floor(seconds % 60)
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`
}