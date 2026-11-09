import api from './api';

export const recommendationService = {
  async getRecommendations(assessmentId) {
    try {
      const response = await api.request(`/recommendations/${assessmentId}`);
      return response;
    } catch (error) {
      throw new Error('Failed to fetch recommendations');
    }
  }
};