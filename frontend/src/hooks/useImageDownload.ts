import { useCallback } from 'react'

export function useImageDownload() {
  const downloadImage = useCallback((base64Data: string, filename: string) => {
    try {
      // Convert base64 to blob
      const byteCharacters = atob(base64Data)
      const byteNumbers = new Array(byteCharacters.length)
      
      for (let i = 0; i < byteCharacters.length; i++) {
        byteNumbers[i] = byteCharacters.charCodeAt(i)
      }
      
      const byteArray = new Uint8Array(byteNumbers)
      const blob = new Blob([byteArray], { type: 'image/png' })
      
      // Create download link
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = filename
      
      // Trigger download
      document.body.appendChild(link)
      link.click()
      
      // Cleanup
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Failed to download image:', error)
      throw new Error('Failed to download image')
    }
  }, [])

  const generateFilename = useCallback((index: number, themeColor?: string) => {
    const timestamp = new Date().toISOString().slice(0, 19).replace(/[:.]/g, '-')
    const colorSuffix = themeColor ? `-${themeColor.replace('#', '')}` : ''
    return `synthart-cover-${timestamp}-${index + 1}${colorSuffix}.png`
  }, [])

  return {
    downloadImage,
    generateFilename,
  }
}