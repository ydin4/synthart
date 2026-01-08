// API request/response type definitions matching backend Pydantic models

/** Represents a dominant instrument detected in audio analysis */
export interface DominantInstrument {
  name: string
  score: number
}

/** 
 * Central data structure containing all musical features extracted from audio analysis.
 * This connects the analysis and generation phases of the processing pipeline.
 */
export interface CreativeIntent {
  id: string
  tempo_bpm: number
  key: string
  mode: string
  energy: number
  spectral_brightness: number
  dominant_instruments: DominantInstrument[]
  mood: string
  lyric_keywords: string[]
  color_theme: string
  palette: string[]
  abstraction: string
  prompt_seed: number
}

/** Metadata about an uploaded audio file */
export interface AudioFile {
  id: string
  filename: string
  format: 'mp3' | 'wav' | 'flac' | 'ogg' | 'aac'
  size_bytes: number
  duration_seconds?: number
  sample_rate?: number
  channels?: number
  fingerprint?: string
}

/** Result from a single stage of the audio processing pipeline */
export interface PipelineResult {
  stage: 'validation' | 'librosa' | 'essentia' | 'spleeter' | 'musicnn' | 'synthesis'
  success: boolean
  data: Record<string, any>
  error_message?: string
  processing_time_ms?: number
}

/** Optional parameters for customizing cover art generation */
export interface GenerateOptions {
  variations?: number
  abstraction_level?: 'literal' | 'stylized' | 'abstract'
  color_override?: string
}

/** A single generated cover art image with metadata */
export interface ImageResult {
  id: string
  base64: string
  prompt_summary: string
  theme_color_hex: string
}

/** 
 * Request payload for generating cover art.
 * Contains the audio file, optional lyrics, and generation options.
 */
export interface GenerateRequest {
  file: File
  lyrics?: string
  options?: GenerateOptions
}

/** Response from the generate endpoint containing all generated images */
export interface GenerateResponse {
  request_id: string
  status: 'complete'
  images: ImageResult[]
}

/** Status information for long-running processing requests */
export interface ProcessingStatus {
  request_id: string
  status: 'processing' | 'complete' | 'error'
  current_stage?: string
  progress?: number
  error_message?: string
}

/** Standardized error response structure */
  error: {
    code: string
    message: string
  }
}