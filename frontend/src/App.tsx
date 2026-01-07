import { useQuery } from '@tanstack/react-query'
import { healthCheck } from './lib/api'

function App() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['health'],
    queryFn: healthCheck,
  })

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="max-w-md mx-auto text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-8">
          SynthArt
        </h1>
        <p className="text-lg text-gray-600 mb-8">
          AI-powered album cover art generator
        </p>
        
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h2 className="text-xl font-semibold mb-4">System Status</h2>
          {isLoading && (
            <p className="text-blue-600">Checking backend connection...</p>
          )}
          {error && (
            <p className="text-red-600">Backend connection failed</p>
          )}
          {data && (
            <div className="text-green-600">
              <p>✅ Backend connected</p>
              <p className="text-sm text-gray-500 mt-2">
                Service: {data.service}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
