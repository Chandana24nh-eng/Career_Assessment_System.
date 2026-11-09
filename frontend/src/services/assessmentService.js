import api from './api';

export const assessmentService = {
  async generateQuestions(userId, jobRole, selectedSkills, includeSoftSkills = false) {
    try {
      // Get assessment type and track from localStorage
      const assessmentType = localStorage.getItem('assessmentType') || 'combined';
      const track = localStorage.getItem('track') || 'both';

      const response = await api.request('/questions', {
        method: 'POST',
        body: JSON.stringify({
          userId,
          jobRole,
          selectedSkills,
          includeSoftSkills,
          assessmentType,
          track
        })
      });
      return response;
    } catch (error) {
      console.error('Error generating questions:', error);
      throw new Error('Failed to generate questions: ' + error.message);
    }
  },

  async getQuestionsByLevel(assessmentId, level) {
    try {
      const response = await api.request(`/questions/${assessmentId}/${level}`);
      return response;
    } catch (error) {
      console.error('Error fetching questions:', error);
      throw new Error('Failed to fetch questions: ' + error.message);
    }
  },

  async submitAnswers(assessmentId, answers) {
    try {
      const response = await api.request(`/questions/${assessmentId}/submit`, {
        method: 'POST',
        body: JSON.stringify({ answers })
      });
      return response;
    } catch (error) {
      console.error('Error submitting answers:', error);
      throw new Error('Failed to submit answers: ' + error.message);
    }
  },

  async getResults(assessmentId) {
    try {
      const response = await api.request(`/questions/${assessmentId}/results`);
      return response;
    } catch (error) {
      console.error('Error fetching results:', error);
      throw new Error('Failed to fetch results: ' + error.message);
    }
  }
};