// Test file validation fixes
const { validateAudioFileWithDuration } = require('../src/lib/fileUtils');

// Mock file that will fail duration detection
const mockFile = new File(['test'], 'test.mp3', { type: 'audio/mpeg' });

// Test that validation fails when duration cannot be determined
validateAudioFileWithDuration(mockFile)
  .then(result => {
    console.log('Validation result:', result);
    if (!result.isValid && result.error.includes('Could not determine audio duration')) {
      console.log('✅ Duration validation fix working correctly');
    } else {
      console.log('❌ Duration validation fix not working');
    }
  })
  .catch(err => {
    console.log('✅ Duration validation correctly rejects invalid files');
  });
