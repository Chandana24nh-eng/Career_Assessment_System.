// services/tts.js
class TextToSpeechService {
  constructor() {
    this.isSpeaking = false;
    this.speechSynthesis = window.speechSynthesis;
  }

  // Check if browser supports speech synthesis
  isSupported() {
    return 'speechSynthesis' in window;
  }

  // Speak text
  speak(text, options = {}) {
    if (!this.isSupported()) {
      console.warn('Speech synthesis not supported in this browser');
      return false;
    }

    // Cancel any ongoing speech
    this.cancel();

    const utterance = new SpeechSynthesisUtterance(text);

    // Set options
    utterance.volume = options.volume || 1; // 0 to 1
    utterance.rate = options.rate || 1; // 0.1 to 10
    utterance.pitch = options.pitch || 1; // 0 to 2

    // Set voice if specified
    if (options.voice) {
      utterance.voice = options.voice;
    }

    // Event handlers
    utterance.onstart = () => {
      this.isSpeaking = true;
    };

    utterance.onend = () => {
      this.isSpeaking = false;
    };

    utterance.onerror = (event) => {
      console.error('Speech synthesis error:', event);
      this.isSpeaking = false;
    };

    // Speak the utterance
    this.speechSynthesis.speak(utterance);
    return true;
  }

  // Stop speaking
  cancel() {
    if (this.isSupported()) {
      this.speechSynthesis.cancel();
      this.isSpeaking = false;
    }
  }

  // Pause speaking
  pause() {
    if (this.isSupported() && this.isSpeaking) {
      this.speechSynthesis.pause();
    }
  }

  // Resume speaking
  resume() {
    if (this.isSupported()) {
      this.speechSynthesis.resume();
    }
  }

  // Get available voices
  getVoices() {
    if (!this.isSupported()) {
      return [];
    }

    return this.speechSynthesis.getVoices();
  }

  // Get voices for a specific language
  getVoicesForLanguage(language) {
    const voices = this.getVoices();
    return voices.filter(voice => voice.lang.startsWith(language));
  }
}

// Export a singleton instance
export const ttsService = new TextToSpeechService();