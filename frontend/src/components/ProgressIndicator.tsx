interface ProgressIndicatorProps {
  currentStage?: string
  progress?: number
  isProcessing: boolean
  error?: string
}

const PIPELINE_STAGES = [
  { id: 'validation', name: 'Validation', description: 'Checking file format and size' },
  { id: 'librosa', name: 'Audio Analysis', description: 'Extracting musical features' },
  { id: 'essentia', name: 'Music Analysis', description: 'Analyzing mood and characteristics' },
  { id: 'spleeter', name: 'Source Separation', description: 'Separating instruments' },
  { id: 'musicnn', name: 'Instrument Detection', description: 'Identifying instruments' },
  { id: 'synthesis', name: 'Creative Synthesis', description: 'Generating visual concepts' },
]

export function ProgressIndicator({ 
  currentStage, 
  progress = 0, 
  isProcessing, 
  error 
}: ProgressIndicatorProps) {
  if (!isProcessing && !error) {
    return null
  }

  const currentStageIndex = currentStage 
    ? PIPELINE_STAGES.findIndex(stage => stage.id === currentStage)
    : -1

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">
          {error ? 'Processing Failed' : 'Processing Audio'}
        </h3>
        {!error && (
          <span className="text-sm text-gray-500">
            {Math.round(progress)}% complete
          </span>
        )}
      </div>

      {error ? (
        <div className="p-4 bg-red-50 border border-red-200 rounded-md">
          <p className="text-red-700">{error}</p>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>

          <div className="space-y-3">
            {PIPELINE_STAGES.map((stage, index) => {
              const isCompleted = index < currentStageIndex
              const isCurrent = index === currentStageIndex

              return (
                <div key={stage.id} className="flex items-center space-x-3">
                  <div className={`flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center text-sm font-medium ${
                    isCompleted 
                      ? 'bg-green-100 text-green-800' 
                      : isCurrent 
                      ? 'bg-blue-100 text-blue-800' 
                      : 'bg-gray-100 text-gray-500'
                  }`}>
                    {isCompleted ? '✓' : index + 1}
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <p className={`text-sm font-medium ${
                      isCurrent ? 'text-blue-900' : isCompleted ? 'text-green-900' : 'text-gray-500'
                    }`}>
                      {stage.name}
                    </p>
                    <p className={`text-xs ${
                      isCurrent ? 'text-blue-600' : isCompleted ? 'text-green-600' : 'text-gray-400'
                    }`}>
                      {stage.description}
                    </p>
                  </div>
                  
                  {isCurrent && (
                    <div className="flex-shrink-0">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}