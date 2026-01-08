import { useImageDownload } from '../hooks/useImageDownload'
import type { ImageResult } from '../types/api'

interface ImageGalleryProps {
  images: ImageResult[]
  isLoading?: boolean
}

export function ImageGallery({ images, isLoading = false }: ImageGalleryProps) {
  const { downloadImage, generateFilename } = useImageDownload()

  const handleDownload = (image: ImageResult, index: number) => {
    try {
      const filename = generateFilename(index, image.theme_color_hex)
      downloadImage(image.base64, filename)
    } catch (error) {
      console.error('Download failed:', error)
    }
  }

  if (isLoading) {
    return (
      <div className="bg-white p-6 rounded-lg shadow-md">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Generating Cover Art
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="aspect-square bg-gray-200 rounded-lg animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  if (!images || images.length === 0) {
    return null
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow-md">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">
          Generated Cover Art
        </h3>
        <span className="text-sm text-gray-500">
          {images.length} variation{images.length !== 1 ? 's' : ''}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {images.map((image, index) => (
          <div key={image.id} className="group relative">
            <div className="aspect-square rounded-lg overflow-hidden bg-gray-100 shadow-md">
              <img
                src={`data:image/png;base64,${image.base64}`}
                alt={`Generated cover art variation ${index + 1}`}
                className="w-full h-full object-cover transition-transform group-hover:scale-105"
              />
              
              <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-30 transition-all duration-200 flex items-center justify-center">
                <button
                  onClick={() => handleDownload(image, index)}
                  className="opacity-0 group-hover:opacity-100 bg-white text-gray-900 px-4 py-2 rounded-md font-medium shadow-lg transition-all duration-200 hover:bg-gray-50"
                >
                  Download
                </button>
              </div>
            </div>

            <div className="mt-3 space-y-2">
              <div className="flex items-center space-x-2">
                <div 
                  className="w-4 h-4 rounded-full border border-gray-300"
                  style={{ backgroundColor: image.theme_color_hex }}
                  title={`Theme color: ${image.theme_color_hex}`}
                />
                <span className="text-sm font-medium text-gray-900">
                  Variation {index + 1}
                </span>
              </div>
              
              <p className="text-sm text-gray-600 line-clamp-2">
                {image.prompt_summary}
              </p>
            </div>
          </div>
        ))}
      </div>

      {images.length > 1 && (
        <div className="mt-6 pt-4 border-t border-gray-200">
          <button
            onClick={() => {
              images.forEach((image, index) => {
                setTimeout(() => handleDownload(image, index), index * 100)
              })
            }}
            className="w-full bg-blue-600 text-white py-2 px-4 rounded-md font-medium hover:bg-blue-700 transition-colors"
          >
            Download All ({images.length} images)
          </button>
        </div>
      )}
    </div>
  )
}