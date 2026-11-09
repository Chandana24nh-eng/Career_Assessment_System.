import api from './api';

export const voiceAssessmentService = {
  /**
   * Analyze voice input for assessment
   * @param {Object} data - Voice assessment data
   * @param {string} data.audio_data - Base64 encoded audio data
   * @param {string} data.question_id - ID of the question
   * @param {string} data.session_id - Interview session ID
   */
  async analyzeVoice(data) {
    try {
      const response = await api.request('/voice/analyze', {
        method: 'POST',
        body: JSON.stringify(data)
      });
      return response;
    } catch (error) {
      console.error('Failed to analyze voice:', error);
      throw error;
    }
  },

  /**
   * Evaluate a voice answer combining voice analysis with content analysis
   * @param {Object} data - Voice evaluation data
   * @param {string} data.audio_data - Base64 encoded audio data
   * @param {string} data.text_transcript - Text transcript of the answer
   * @param {string} data.question_id - ID of the question
   * @param {string} data.ideal_answer - Expected answer for comparison
   */
  async evaluateVoiceAnswer(data) {
    try {
      const response = await api.request('/voice/evaluate-answer', {
        method: 'POST',
        body: JSON.stringify(data)
      });
      return response;
    } catch (error) {
      console.error('Failed to evaluate voice answer:', error);
      throw error;
    }
  },

  /**
   * Get voice assessment results for a specific session
   * @param {string} sessionId - Interview session ID
   */
  async getVoiceAssessmentResults(sessionId) {
    try {
      const response = await api.request(`/voice/results/${sessionId}`);
      return response;
    } catch (error) {
      console.error('Failed to get voice assessment results:', error);
      throw error;
    }
  }
};