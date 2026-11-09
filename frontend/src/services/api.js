// services/api.js
const API_BASE_URL = 'http://localhost:5000/api';

class ApiService {
  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;

    const config = {
      headers: {
        'Content-Type': 'application/json',
      },
      ...options,
    };

    try {
      console.log(`Making API request to: ${url}`, config);
      const response = await fetch(url, config);
      console.log(`API response status: ${response.status}`);

      if (!response.ok) {
        const errorText = await response.text();
        console.error(`API request failed with status ${response.status}: ${errorText}`);
        throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
      }

      // Handle empty responses
      const text = await response.text();
      if (!text) {
        return {};
      }

      const jsonData = JSON.parse(text);
      console.log(`API response data:`, jsonData);
      return jsonData;
    } catch (error) {
      console.error('API request failed:', error);
      // Return a default empty object instead of throwing
      return {};
    }
  }

  async upload(endpoint, formData) {
    const url = `${API_BASE_URL}${endpoint}`;

    const config = {
      method: 'POST',
      body: formData,
    };

    try {
      console.log(`Making upload request to: ${url}`);
      const response = await fetch(url, config);
      console.log(`Upload response status: ${response.status}`);

      if (!response.ok) {
        const errorText = await response.text();
        console.error(`Upload request failed with status ${response.status}: ${errorText}`);
        throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
      }

      // Handle empty responses
      const text = await response.text();
      if (!text) {
        return {};
      }

      const jsonData = JSON.parse(text);
      console.log(`Upload response data:`, jsonData);
      return jsonData;
    } catch (error) {
      console.error('Upload request failed:', error);
      // Return a default empty object instead of throwing
      return {};
    }
  }

  async generateQuestions(assessmentData) {
    try {
      console.log('Generating questions with data:', assessmentData);
      const response = await this.request('/questions', {
        method: 'POST',
        body: JSON.stringify(assessmentData)
      });
      console.log('Questions generated:', response);
      return response;
    } catch (error) {
      console.error('Failed to generate questions:', error);
      return {};
    }
  }

  async getQuestionsByLevel(assessmentId, level) {
    try {
      console.log(`Fetching questions for assessment ${assessmentId}, level ${level}`);
      const response = await this.request(`/questions/${assessmentId}/${level}`);
      console.log('Questions fetched:', response);
      return response;
    } catch (error) {
      console.error('Failed to fetch questions by level:', error);
      return {};
    }
  }

  async submitAnswers(assessmentId, answers) {
    try {
      const response = await this.request(`/questions/${assessmentId}/submit`, {
        method: 'POST',
        body: JSON.stringify(answers)
      });
      return response;
    } catch (error) {
      console.error('Failed to submit answers:', error);
      return {};
    }
  }

  async getResults(assessmentId) {
    try {
      // Add a small delay for better visual feedback
      await new Promise(resolve => setTimeout(resolve, 300));
      const response = await this.request(`/questions/${assessmentId}/results`);
      return response;
    } catch (error) {
      console.error('Failed to fetch results:', error);
      return {};
    }
  }

  // Added method to get analysis results
  async getAnalysisResults(assessmentId) {
    try {
      const response = await this.request(`/analyzeResults/${assessmentId}`);
      return response;
    } catch (error) {
      console.error('Failed to fetch analysis results:', error);
      return {};
    }
  }

  // Added method to get recommendations
  async getRecommendations(assessmentId) {
    try {
      const response = await this.request(`/recommendations/${assessmentId}`);
      return response;
    } catch (error) {
      console.error('Failed to fetch recommendations:', error);
      return {};
    }
  }

  // Added methods for code execution
  async runCode(code, language = 'python', input = null) {
    try {
      const response = await this.request('/code/run', {
        method: 'POST',
        body: JSON.stringify({ code, language, input })
      });
      return response;
    } catch (error) {
      console.error('Failed to run code:', error);
      return { success: false, error: error.message };
    }
  }

  async runTestCases(code, language = 'python', testCases = []) {
    try {
      const response = await this.request('/code/run', {
        method: 'POST',
        body: JSON.stringify({ code, language, testCases: testCases })
      });
      return response;
    } catch (error) {
      console.error('Failed to run test cases:', error);
      return { success: false, error: error.message };
    }
  }

  async runCodeWithCustomInput(code, language = 'python', customInput = '') {
    try {
      const response = await this.request('/code/run-with-input', {
        method: 'POST',
        body: JSON.stringify({ code, language, input: customInput })
      });
      return response;
    } catch (error) {
      console.error('Failed to run code with custom input:', error);
      return { success: false, error: error.message };
    }
  }

  async submitCodeForEvaluation(code, language = 'python', testCases = []) {
    try {
      const response = await this.request('/code/submit', {
        method: 'POST',
        body: JSON.stringify({ code, language, testCases: testCases })
      });
      return response;
    } catch (error) {
      console.error('Failed to submit code for evaluation:', error);
      return { success: false, error: error.message };
    }
  }

  // Career Coach API methods
  async analyzeJobRole(jobRole) {
    try {
      const response = await this.request('/career-coach/analyze-job-role', {
        method: 'POST',
        body: JSON.stringify({ job_role: jobRole })
      });
      return response;
    } catch (error) {
      console.error('Failed to analyze job role:', error);
      return {};
    }
  }

  async analyzeSkills(skills) {
    try {
      const response = await this.request('/career-coach/analyze-skills', {
        method: 'POST',
        body: JSON.stringify({ skills: skills })
      });
      return response;
    } catch (error) {
      console.error('Failed to analyze skills:', error);
      return {};
    }
  }

  async analyzeResume(resumeText) {
    try {
      const response = await this.request('/career-coach/analyze-resume', {
        method: 'POST',
        body: JSON.stringify({ resume_text: resumeText })
      });
      return response;
    } catch (error) {
      console.error('Failed to analyze resume:', error);
      return {};
    }
  }

  async chatWithCareerCoach(message, sessionId = null, context = {}) {
    try {
      const response = await this.request('/career-coach/chat', {
        method: 'POST',
        body: JSON.stringify({ message, session_id: sessionId, context: context })
      });
      return response;
    } catch (error) {
      console.error('Failed to chat with career coach:', error);
      return {};
    }
  }
}

export default new ApiService();