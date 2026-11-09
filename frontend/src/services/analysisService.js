import api from './api';

export const analysisService = {
  async getAnalysisResults(assessmentId) {
    try {
      const response = await api.request(`/analyzeResults/${assessmentId}`);
      return response;
    } catch (error) {
      throw new Error('Failed to fetch analysis results');
    }
  }
};