import api from './api';

export const categoryService = {
  async getCategories() {
    try {
      const response = await api.request('/categories');
      return response;
    } catch (error) {
      throw new Error('Failed to fetch categories');
    }
  }
};