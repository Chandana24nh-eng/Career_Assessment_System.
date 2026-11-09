import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import apiService from '../services/api';

const TestNonTechnicalFlow = () => {
  const [assessmentId, setAssessmentId] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const createTestAssessment = async () => {
    try {
      setLoading(true);
      setError(null);

      // Create a test non-technical assessment
      const assessmentData = {
        userId: 'test-user',
        jobRole: 'Project Manager',
        selectedSkills: ['Leadership', 'Communication'],
        assessmentType: 'soft-skills'
      };

      console.log('Creating test assessment with data:', assessmentData);

      const response = await apiService.generateQuestions(assessmentData);
      console.log('Assessment created:', response);

      setAssessmentId(response.assessmentId);
      localStorage.setItem('assessmentId', response.assessmentId);

      // Load questions
      await loadQuestions(response.assessmentId, 'easy');
    } catch (err) {
      console.error('Error creating test assessment:', err);
      setError('Failed to create test assessment: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadQuestions = async (id, level) => {
    try {
      setLoading(true);
      setError(null);

      console.log(`Loading ${level} questions for assessment:`, id);

      const response = await apiService.getQuestionsByLevel(id, level);
      console.log('Questions loaded:', response);

      // For soft-skills assessment, we want softSkills questions
      const softSkillsQuestions = response.questions.softSkills || [];

      setQuestions(softSkillsQuestions);
    } catch (err) {
      console.error('Error loading questions:', err);
      setError('Failed to load questions: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const navigateToSoftSkillsAssessment = () => {
    if (assessmentId) {
      navigate('/non-technical-assessment', { state: { assessmentId } });
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Test Non-Technical Assessment Flow</h1>

      <div className="rounded-lg p-6 mb-6" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-semibold mb-4">Test Controls</h2>

        <div className="mb-4">
          <button
            onClick={createTestAssessment}
            disabled={loading}
            className="px-6 py-3 rounded-lg font-semibold mr-4"
            style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
          >
            {loading ? 'Creating...' : 'Create Test Assessment'}
          </button>

          <button
            onClick={navigateToSoftSkillsAssessment}
            disabled={!assessmentId || loading}
            className="px-6 py-3 rounded-lg font-semibold"
            style={{ background: 'linear-gradient(90deg, #2ECC71, #27ae60)', color: '#FFFFFF' }}
          >
            Navigate to Soft Skills Assessment
          </button>
        </div>

        {assessmentId && (
          <div className="mt-4 p-4 rounded-lg" style={{ backgroundColor: '#f0f8ff', border: '1px solid #6C63FF' }}>
            <p className="font-semibold">Assessment ID: {assessmentId}</p>
          </div>
        )}

        {error && (
          <div className="mt-4 p-4 rounded-lg text-red-700 bg-red-100 border border-red-300">
            <p>Error: {error}</p>
          </div>
        )}
      </div>

      <div className="rounded-lg p-6" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-semibold mb-4">Loaded Questions</h2>

        {loading ? (
          <p>Loading questions...</p>
        ) : questions.length > 0 ? (
          <div>
            <p className="mb-4">Found {questions.length} questions:</p>
            <ul className="space-y-4">
              {questions.map((question, index) => (
                <li key={question.id} className="p-4 rounded-lg border border-gray-200">
                  <p className="font-semibold">Question {index + 1}: {question.question}</p>
                  <p className="text-sm text-gray-600 mt-2">ID: {question.id}</p>
                </li>
              ))}
            </ul>
          </div>
        ) : (
          <p>No questions loaded yet. Click "Create Test Assessment" to start.</p>
        )}
      </div>
    </div>
  );
};

export default TestNonTechnicalFlow;