import api from './api';

export const skillService = {
  async getSkills(jobRole) {
    try {
      const response = await api.request(`/skills?jobRole=${jobRole}`);
      return response;
    } catch (error) {
      throw new Error('Failed to fetch skills');
    }
  }
};