import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import Loader from '../components/Loader';
import apiService from '../services/api';

const SoftSkillsAssessmentPage = () => {
  const [currentLevel, setCurrentLevel] = useState('easy');
  const [currentPhase, setCurrentPhase] = useState('general'); // 'general', 'softSkills', 'hr', or 'voice_hr'
  const [generalQuestions, setGeneralQuestions] = useState([]);
  const [softSkillsQuestions, setSoftSkillsQuestions] = useState([]);
  const [hrQuestions, setHrQuestions] = useState([]);
  const [voiceHrQuestions, setVoiceHrQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [timeRemaining, setTimeRemaining] = useState(1800); // 30 minutes in seconds
  const navigate = useNavigate();
  const location = useLocation();

  const assessmentId = location.state?.assessmentId;

  useEffect(() => {
    // If we don't have an assessmentId from location state, try to get it from localStorage
    let currentAssessmentId = assessmentId;
    if (!currentAssessmentId) {
      currentAssessmentId = localStorage.getItem('assessmentId');
    }

    console.log('SoftSkillsAssessmentPage - assessmentId from state:', assessmentId);
    console.log('SoftSkillsAssessmentPage - assessmentId from localStorage:', currentAssessmentId);

    if (currentAssessmentId) {
      loadQuestions('easy');
    } else {
      setError('No assessment ID found. Please start the assessment from the beginning.');
      setLoading(false);
    }
  }, [assessmentId]);

  useEffect(() => {
    const timer = setInterval(() => {
      setTimeRemaining(prev => Math.max(0, prev - 1));
    }, 1000);

    return () => clearInterval(timer);
  }, []);

  const loadQuestions = async (level) => {
    try {
      setLoading(true);
      setError(null);
      // Use the assessmentId from location state or localStorage
      const currentAssessmentId = assessmentId || localStorage.getItem('assessmentId');
      console.log('Loading questions for assessment ID:', currentAssessmentId, 'level:', level);

      if (!currentAssessmentId) {
        throw new Error('No assessment ID available');
      }

      const response = await apiService.getQuestionsByLevel(currentAssessmentId, level);
      console.log('Questions loaded:', response);

      // For soft-skills assessment, we have general, soft skills, hr, and voice hr questions
      const general = response.questions.general || [];
      const softSkills = response.questions.softSkills || [];
      const hr = response.questions.hr || [];
      const voiceHr = response.questions.voice_hr || [];

      setGeneralQuestions(general);
      setSoftSkillsQuestions(softSkills);
      setHrQuestions(hr);
      setVoiceHrQuestions(voiceHr);
      setCurrentLevel(level);
      const initialPhase =
        general.length > 0 ? 'general' :
        softSkills.length > 0 ? 'softSkills' :
        hr.length > 0 ? 'hr' :
        voiceHr.length > 0 ? 'voice_hr' : 'general';
      setCurrentPhase(initialPhase);
      setCurrentQuestionIndex(0);
      setLoading(false);

      // If no questions were loaded, show an error
      if (general.length === 0 && softSkills.length === 0 && hr.length === 0 && voiceHr.length === 0) {
        setError('No questions available for this assessment. Please try starting over.');
      }
    } catch (error) {
      console.error('Failed to fetch questions:', error);
      setError('Failed to load questions: ' + error.message);
      setLoading(false);
    }
  };

  const getCurrentQuestions = () => {
    switch(currentPhase) {
      case 'general':
        return generalQuestions;
      case 'softSkills':
        return softSkillsQuestions;
      case 'hr':
        return hrQuestions;
      case 'voice_hr':
        return voiceHrQuestions;
      default:
        return generalQuestions;
    }
  };

  const handleNextQuestion = async () => {
    const currentQuestions = getCurrentQuestions();

    if (currentQuestionIndex < currentQuestions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1);
    } else {
      // Check if we need to switch phases
      if (currentPhase === 'general' && softSkillsQuestions.length > 0) {
        setCurrentPhase('softSkills');
        setCurrentQuestionIndex(0);
      } else if (currentPhase === 'softSkills' && hrQuestions.length > 0) {
        setCurrentPhase('hr');
        setCurrentQuestionIndex(0);
      } else if (currentPhase === 'hr' && voiceHrQuestions.length > 0) {
        setCurrentPhase('voice_hr');
        setCurrentQuestionIndex(0);
      } else {
        // Move to next level
        if (currentLevel === 'easy') {
          loadQuestions('medium');
        } else if (currentLevel === 'medium') {
          loadQuestions('advanced');
        } else {
          // Submit assessment
          try {
            const currentAssessmentId = assessmentId || localStorage.getItem('assessmentId');
            await apiService.submitAnswers(currentAssessmentId, { answers });

            // Navigate to final results page
            navigate('/final-result');
          } catch (error) {
            console.error('Failed to submit assessment:', error);
            setError('Failed to submit assessment: ' + error.message);
          }
        }
      }
    }
  };

  const handlePreviousQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(prev => prev - 1);
    } else if (currentPhase === 'softSkills' && generalQuestions.length > 0) {
      // Switch back to general questions if we're at the beginning of soft skills questions
      setCurrentPhase('general');
      setCurrentQuestionIndex(generalQuestions.length - 1);
    } else if (currentPhase === 'hr' && softSkillsQuestions.length > 0) {
      // Switch back to soft skills questions if we're at the beginning of HR questions
      setCurrentPhase('softSkills');
      setCurrentQuestionIndex(softSkillsQuestions.length - 1);
    } else if (currentPhase === 'voice_hr' && hrQuestions.length > 0) {
      // Switch back to HR questions if we're at the beginning of voice HR questions
      setCurrentPhase('hr');
      setCurrentQuestionIndex(hrQuestions.length - 1);
    }
  };

  const handleAnswer = (value) => {
    const currentQuestions = getCurrentQuestions();
    if (currentQuestions[currentQuestionIndex]) {
      setAnswers(prev => ({
        ...prev,
        [currentQuestions[currentQuestionIndex].id]: value
      }));
    }
  };


  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const currentQuestions = getCurrentQuestions();

  // Check if we have questions to display
  const hasQuestions = currentQuestions && currentQuestions.length > 0;
  const currentQuestion = hasQuestions ? currentQuestions[currentQuestionIndex] : null;

  console.log('Current questions:', currentQuestions);
  console.log('Current question index:', currentQuestionIndex);
  console.log('Current question:', currentQuestion);

  if (loading) return <Loader message="Loading non-technical assessment..." />;
  if (error) return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="error text-red-500 p-4 bg-red-900/40 rounded-lg border border-red-700/50">{error}</div>
      <button
        onClick={() => navigate('/category')}
        className="mt-4 px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105"
        style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
      >
        Start Over
      </button>
    </div>
  );

  // Always render the main content, but show appropriate messages
  const displayQuestion = currentQuestion && currentQuestion.question
    ? currentQuestion.question
    : (hasQuestions ? 'Loading question...' : 'No questions available');

  return (
    <div className="max-w-4xl mx-auto p-6" style={{ backgroundColor: '#F7F7FA', minHeight: '100vh' }}>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold" style={{ color: '#1A1A1E' }}>
          Non-Technical Assessment
        </h1>
        <div className="text-lg font-semibold rounded-lg" style={{ background: 'linear-gradient(90deg, #2ECC71, #27ae60)', color: '#FFFFFF', padding: '0.5rem 1rem' }}>
          {formatTime(timeRemaining)}
        </div>
      </div>

      {/* Progress Indicator */}
      <div className="rounded-lg p-4 mb-6" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <div className="flex justify-between items-center mb-3">
          <div style={{ color: '#5E5E61', fontSize: '0.875rem' }}>
            Level: <span className={`font-semibold capitalize`} style={{ color: currentLevel === 'easy' ? '#10B981' : currentLevel === 'medium' ? '#F59E0B' : '#EF4444' }}>{currentLevel}</span> |
            Phase: <span className="font-semibold capitalize" style={{ color: currentPhase === 'general' ? '#6C63FF' : currentPhase === 'softSkills' ? '#2ECC71' : currentPhase === 'hr' ? '#F39C12' : '#9B59B6' }}>
              {currentPhase === 'general' ? 'General Questions' :
               currentPhase === 'softSkills' ? 'Soft Skills Questions' :
               currentPhase === 'hr' ? 'HR Interview' : 'Voice HR Assessment'}
            </span>
          </div>
          <div style={{ color: '#5E5E61', fontSize: '0.875rem' }}>
            Question {currentQuestionIndex + 1} of {currentQuestions.length || 0}
          </div>
        </div>
        <div style={{ width: '100%', backgroundColor: '#F0F0F0', height: '0.75rem', borderRadius: '0.375rem' }}>
          <div
            style={{ backgroundColor: currentLevel === 'easy' ? '#10B981' : currentLevel === 'medium' ? '#F59E0B' : '#EF4444', height: '0.75rem', borderRadius: '0.375rem', width: `${currentQuestions.length ? ((currentQuestionIndex + 1) / currentQuestions.length) * 100 : 0}%` }}
          ></div>
        </div>
      </div>

      <div className="rounded-lg p-6 mb-6" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <div className="mb-6">
          <h2 className="text-2xl font-semibold mb-4" style={{ color: '#1A1A1E' }}>
            {displayQuestion}
          </h2>

          {currentQuestion && currentQuestion.options && currentPhase !== 'hr' && currentPhase !== 'voice_hr' ? (
            // MCQ Question
            <div className="space-y-3">
              {currentQuestion.options.map((option, index) => (
                <div
                  key={`softskills-option-${currentQuestion.id}-${index}`}
                  className="p-4 rounded-lg border-2 cursor-pointer transition-all duration-200"
                  style={{
                    borderColor: answers[currentQuestion.id] === option ? '#2ECC71' : '#E2E2E6',
                    backgroundColor: answers[currentQuestion.id] === option ? 'rgba(46, 204, 113, 0.1)' : '#FFFFFF'
                  }}
                  onClick={() => handleAnswer(option)}
                >
                  <div className="flex items-center">
                    <div className="w-6 h-6 rounded-full border-2 flex items-center justify-center mr-3" style={{ borderColor: answers[currentQuestion.id] === option ? '#2ECC71' : '#E2E2E6' }}>
                      {answers[currentQuestion.id] === option && (
                        <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#2ECC71' }}></div>
                      )}
                    </div>
                    <span style={{ color: '#1A1A1E' }}>{option}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            // HR/voice HR or Open-ended Question
            <div>
              <div className="flex justify-end mb-2">
                <button
                  className="px-3 py-1 rounded-lg text-sm font-semibold transform hover:scale-105 transition"
                  style={{
                    background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)',
                    color: '#FFFFFF'
                  }}
                  onClick={() => handleAnswer(answers[currentQuestion.id] || '')}
                >
                  Save Answer
                </button>
              </div>
              <textarea
                value={answers[currentQuestion.id] || ''}
                onChange={(e) => handleAnswer(e.target.value)}
                className="w-full rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', minHeight: '150px', padding: '1rem' }}
                placeholder={
                  currentPhase === 'hr' ? 'Type your HR response here...' :
                  currentPhase === 'voice_hr' ? 'Type your response for the voice assessment...' :
                  'Type your answer here or use voice input...'
                }
              />
            </div>
          )}
        </div>

        <div className="flex justify-between">
          <button
            onClick={handlePreviousQuestion}
            disabled={
              (currentPhase === 'general' && currentQuestionIndex === 0) ||
              (currentPhase === 'softSkills' && currentQuestionIndex === 0 && generalQuestions.length > 0) ||
              (currentPhase === 'hr' && currentQuestionIndex === 0 && softSkillsQuestions.length > 0) ||
              (currentPhase === 'voice_hr' && currentQuestionIndex === 0 && hrQuestions.length > 0)
            }
            className="px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105 disabled:opacity-50"
            style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
          >
            ← Previous
          </button>

          <div className="flex gap-3">
            <button
              onClick={handleNextQuestion}
              className="px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105"
              style={{ background: 'linear-gradient(90deg, #F39C12, #F1C40F)', color: '#FFFFFF' }}
            >
              Skip Question →
            </button>
            <button
              onClick={handleNextQuestion}
              className="px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105"
              style={{ background: 'linear-gradient(90deg, #2ECC71, #27ae60)', color: '#FFFFFF' }}
            >
              {(() => {
                const isLastQuestionInPhase = currentQuestionIndex === currentQuestions.length - 1;
                const hasMorePhasesInLevel =
                  (currentPhase === 'general' && (softSkillsQuestions.length > 0 || hrQuestions.length > 0 || voiceHrQuestions.length > 0)) ||
                  (currentPhase === 'softSkills' && (hrQuestions.length > 0 || voiceHrQuestions.length > 0)) ||
                  (currentPhase === 'hr' && voiceHrQuestions.length > 0);
                const isFinalQuestion = currentLevel === 'advanced' && isLastQuestionInPhase && !hasMorePhasesInLevel;
                return isFinalQuestion ? 'Submit Assessment →' : 'Next Question →';
              })()}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SoftSkillsAssessmentPage;