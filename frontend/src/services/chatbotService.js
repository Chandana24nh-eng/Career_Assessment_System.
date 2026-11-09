import api from './api';

export const chatbotService = {
  async sendMessage(message, context = {}) {
    try {
      const response = await api.request('/chatbot/interact', {
        method: 'POST',
        body: JSON.stringify({
          message,
          context: {
            jobRole: context.jobRole || localStorage.getItem('selectedJobRole') || '',
            category: context.category || localStorage.getItem('selectedCategory') || '',
            skills: context.skills || JSON.parse(localStorage.getItem('selectedSkills') || '[]'),
            assessmentId: context.assessmentId || localStorage.getItem('assessmentId') || '',
            resumeData: context.resumeData || JSON.parse(localStorage.getItem('resumeData') || 'null') || {}
          }
        })
      });
      return response;
    } catch (error) {
      // Return a friendly response instead of throwing an error
      return {
        response: "I'm here to help with your career guidance. You can ask about job matches, skill gaps, or how to apply your skills in real projects."
      };
    }
  }
};