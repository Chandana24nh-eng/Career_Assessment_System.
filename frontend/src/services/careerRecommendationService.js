import api from './api';

export const careerRecommendationService = {
  async getCareerRecommendations(assessmentId) {
    // Return early if no assessmentId
    if (!assessmentId) {
      console.warn('No assessmentId provided for career recommendations');
      return [];
    }

    try {
      const response = await api.getRecommendations(assessmentId);
      return response.recommendedRoles || [];
    } catch (error) {
      console.error('Failed to fetch career recommendations:', error);
      // Return empty array if API fails
      return [];
    }
  }
};