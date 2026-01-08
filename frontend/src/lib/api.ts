import { GenerateRequest, GenerateResponse, ProcessingStatus, ApiError } from '../types/api'

const API_BASE_URL = 'http://localhost:8000/api'

export interface HealthResponse {
  status: string
  service: string
}

export async function healthCheck(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE_URL}/health`)
  
  if (!response.ok) {
    throw new Error(`Health check failed: ${response.status}`)
  }
  
  return response.json()
}

export async function generateCoverArt(request: GenerateRequest): Promise<GenerateResponse> {
  const formData = new FormData()
  formData.append('file', request.file)
  
  if (request.lyrics) {
    formData.append('lyrics', request.lyrics)
  }
  
  if (request.options) {
    formData.append('options', JSON.stringify(request.options))
  }
  
  const response = await fetch(`${API_BASE_URL}/generate`, {
    method: 'POST',
    body: formData,
  })
  
  if (!response.ok) {
    const errorData: ApiError = await response.json()
    throw new Error(errorData.error.message || `Generation failed: ${response.status}`)
  }
  
  return response.json()
}

export async function getProcessingStatus(requestId: string): Promise<ProcessingStatus> {
  const response = await fetch(`${API_BASE_URL}/status/${requestId}`)
  
  if (!response.ok) {
    throw new Error(`Status check failed: ${response.status}`)
  }
  
  return response.json()
}