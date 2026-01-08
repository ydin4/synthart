import { useState } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { FileUpload } from './components/FileUpload'
import { LyricsInput } from './components/LyricsInput'
import { ProgressIndicator } from './components/ProgressIndicator'
import { ImageGallery } from './components/ImageGallery'
import { useFileUpload } from './hooks/useFileUpload'

const queryClient = new QueryClient()

function AppContent() {
  const [lyrics, setLyrics] = useState('')
  const {
    file,
    duration,
    isValidating,
    validationError,
    isGenerating,
    generationError,
    generationData,
    validateAndSetFile,
    generateCoverArtWithFile,
    clearFile,
    resetGeneration,
  } = useFileUpload()

  const handleGenerate = () => {
    if (file) {
      generateCoverArtWithFile(lyrics || undefined)
    }
  }

  const handleStartOver = () => {
    clearFile()
    setLyrics('')
    resetGeneration()
  }

  const showResults = generationData && generationData.images.length > 0

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto py-8 px-4">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            SynthArt
          </h1>
          <p className="text-lg text-gray-600">
            AI-powered album cover art generator
          </p>
        </div>

        <div className="space-y-6">
          {!showResults ? (
            <>
              <FileUpload
                onFileSelect={validateAndSetFile}
                file={file}
                duration={duration}
                isValidating={isValidating}
                validationError={validationError}
                onClear={clearFile}
              />

              {file && !isValidating && !validationError && (
                <LyricsInput
                  value={lyrics}
                  onChange={setLyrics}
                  disabled={isGenerating}
                />
              )}

              {file && !isValidating && !validationError && (
                <div className="bg-white p-6 rounded-lg shadow-md">
                  <button
                    onClick={handleGenerate}
                    disabled={isGenerating}
                    className="w-full bg-blue-600 text-white py-3 px-6 rounded-md font-medium hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
                  >
                    {isGenerating ? 'Generating Cover Art...' : 'Generate Cover Art'}
                  </button>
                </div>
              )}

              <ProgressIndicator
                isProcessing={isGenerating}
                error={generationError}
                currentStage="validation"
                progress={isGenerating ? 50 : 0}
              />
            </>
          ) : (
            <>
              <ImageGallery
                images={generationData.images}
                isLoading={false}
              />

              <div className="bg-white p-6 rounded-lg shadow-md">
                <button
                  onClick={handleStartOver}
                  className="w-full bg-gray-600 text-white py-3 px-6 rounded-md font-medium hover:bg-gray-700 transition-colors"
                >
                  Generate Another Cover
                </button>
              </div>
            </>
          )}

          {generationError && (
            <div className="bg-white p-6 rounded-lg shadow-md">
              <div className="p-4 bg-red-50 border border-red-200 rounded-md mb-4">
                <p className="text-red-700">{generationError}</p>
              </div>
              <button
                onClick={handleStartOver}
                className="w-full bg-gray-600 text-white py-2 px-4 rounded-md font-medium hover:bg-gray-700 transition-colors"
              >
                Start Over
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
    </QueryClientProvider>
  )
}

export default App