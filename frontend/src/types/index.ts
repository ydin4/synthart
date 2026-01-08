// Re-export API types for convenience
export * from './api'

// Legacy types for backward compatibility
export interface HealthResponse {
  status: string
  service: string
}

export interface ApiError {
  error: {
    code: string
    message: string
  }
}