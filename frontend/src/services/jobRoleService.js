import api from './api';

export const jobRoleService = {
  async getJobRoles(category) {
    try {
      const response = await api.request(`/jobRoles?category=${encodeURIComponent(category)}`);
      return response;
    } catch (error) {
      throw new Error('Failed to fetch job roles');
    }
  }
};
