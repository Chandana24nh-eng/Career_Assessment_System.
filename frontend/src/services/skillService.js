import api from './api';

export const skillService = {
  async getSkills(jobRole, category = '') {
    try {
      const params = new URLSearchParams({ jobRole: jobRole || '' });
      if (category) {
        params.append('category', category);
      }
      const response = await api.request(`/skills?${params.toString()}`);
      return response;
    } catch (error) {
      throw new Error('Failed to fetch skills');
    }
  }
};
