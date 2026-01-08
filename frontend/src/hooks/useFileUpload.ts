import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { generateCoverArt } from '../lib/api'
import { validateAudioFileWithDuration } from '../lib/fileUtils'
import type { GenerateRequest, GenerateOptions } from '../types/api'

interface FileUploadState {
  file: File | null
  isValidating: boolean
  validationError: string | null
  duration?: number
}

export function useFileUpload() {
  const [uploadState, setUploadState] = useState<FileUploadState>({
    file: null,
    isValidating: false,
    validationError: null,
  })

  const generateMutation = useMutation({
    mutationFn: (request: GenerateRequest) => generateCoverArt(request),
    // Keep file state after generation for easy regeneration
  })

  const validateAndSetFile = async (file: File) => {
    setUploadState({
      file: null,
      isValidating: true,
      validationError: null,
    })

    try {
      const validation = await validateAudioFileWithDuration(file)
      
      if (validation.isValid) {
        setUploadState({
          file: validation.file!,
          isValidating: false,
          validationError: null,
          duration: validation.duration,
        })
      } else {
        setUploadState({
          file: null,
          isValidating: false,
          validationError: validation.error!,
        })
      }
    } catch (error) {
      setUploadState({
        file: null,
        isValidating: false,
        validationError: 'Failed to validate file. Please try again.',
      })
    }
  }

  const generateCoverArtWithFile = (lyrics?: string, options?: GenerateOptions) => {
    if (!uploadState.file) {
      throw new Error('No file selected')
    }

    const request: GenerateRequest = {
      file: uploadState.file,
      lyrics,
      options,
    }

    return generateMutation.mutate(request)
  }

  const clearFile = () => {
    setUploadState({
      file: null,
      isValidating: false,
      validationError: null,
    })
  }

  return {
    // File state
    file: uploadState.file,
    duration: uploadState.duration,
    isValidating: uploadState.isValidating,
    validationError: uploadState.validationError,
    
    // Generation state
    isGenerating: generateMutation.isPending,
    generationError: generateMutation.error?.message,
    generationData: generateMutation.data,
    
    // Actions
    validateAndSetFile,
    generateCoverArtWithFile,
    clearFile,
    resetGeneration: generateMutation.reset,
  }
}