// services/voiceRecording.js
class VoiceRecordingService {
  constructor() {
    this.recognition = null;
    this.isRecording = false;
    this.onResultCallback = null;
    this.onErrorCallback = null;
  }

  // Check if browser supports SpeechRecognition
  isSupported() {
    return 'SpeechRecognition' in window || 'webkitSpeechRecognition' in window;
  }

  // Initialize SpeechRecognition
  initRecognition() {
    if (!this.isSupported()) {
      throw new Error('SpeechRecognition not supported in this browser');
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    this.recognition = new SpeechRecognition();
    this.recognition.continuous = false;
    this.recognition.interimResults = false;
    this.recognition.lang = 'en-US';

    this.recognition.onresult = (event) => {
      if (event.results && event.results[0] && event.results[0][0]) {
        const transcript = event.results[0][0].transcript;
        console.log('Speech recognition result:', transcript);
        if (this.onResultCallback) {
          this.onResultCallback(transcript);
        }
      }
    };

    this.recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      if (this.onErrorCallback) {
        this.onErrorCallback('Speech recognition error: ' + event.error);
      }
    };

    this.recognition.onend = () => {
      console.log('Speech recognition ended');
      this.isRecording = false;
    };
  }

  // Start recording/transcription
  startRecording(onResultCallback, onErrorCallback) {
    if (!this.isSupported()) {
      const error = 'Voice input not supported, please type your answer.';
      if (onErrorCallback) {
        onErrorCallback(error);
      }
      return false;
    }

    if (this.isRecording) {
      console.warn('Already recording');
      return false;
    }

    if (!this.recognition) {
      this.initRecognition();
    }

    this.onResultCallback = onResultCallback;
    this.onErrorCallback = onErrorCallback;

    try {
      this.recognition.start();
      this.isRecording = true;
      console.log('Speech recognition started');
      return true;
    } catch (error) {
      console.error('Error starting speech recognition:', error);
      if (this.onErrorCallback) {
        this.onErrorCallback('Failed to start speech recognition: ' + error.message);
      }
      return false;
    }
  }

  // Stop recording/transcription
  stopRecording() {
    if (this.recognition && this.isRecording) {
      try {
        this.recognition.stop();
        this.isRecording = false;
        console.log('Speech recognition stopped');
      } catch (error) {
        console.error('Error stopping speech recognition:', error);
      }
    }
  }

  // Check if currently recording
  getIsRecording() {
    return this.isRecording;
  }
}

// Export a singleton instance
export const voiceRecordingService = new VoiceRecordingService();