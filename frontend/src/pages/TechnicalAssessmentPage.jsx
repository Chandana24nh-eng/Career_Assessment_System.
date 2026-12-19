import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import Loader from '../components/Loader';
import apiService from '../services/api';

const TechnicalAssessmentPage = () => {
  const [assessmentId, setAssessmentId] = useState(null);
  const [currentLevel, setCurrentLevel] = useState('easy');
  const [currentPhase, setCurrentPhase] = useState('general'); // 'general', 'coding', 'hr', or 'voice_hr'
  const [generalQuestions, setGeneralQuestions] = useState([]);
  const [codingQuestions, setCodingQuestions] = useState([]);
  const [hrQuestions, setHrQuestions] = useState([]);
  const [voiceHrQuestions, setVoiceHrQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [timeRemaining, setTimeRemaining] = useState(1800); // 30 minutes in seconds
  const [runResult, setRunResult] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [selectedLanguage, setSelectedLanguage] = useState('python'); // Default language for coding questions

  // Update language when current question changes
  useEffect(() => {
    setRunResult(null);
    const currentQuestions = getCurrentQuestions();
    const currentQuestion = currentQuestions[currentQuestionIndex];

    if (currentQuestion && (currentPhase === 'coding' || currentQuestion.type === 'coding')) {
      const rawLang = (currentQuestion.language || currentQuestion.codingSkill || currentQuestion.skill || 'python').toLowerCase();
      const skillToLanguage = {
        'python': 'python',
        'java': 'java',
        'c': 'c',
        'cpp': 'cpp',
        'c++': 'cpp',
        'javascript': 'javascript',
        'js': 'javascript',
        'nodejs': 'javascript',
        'react': 'javascript',
        'typescript': 'javascript',
        'html': 'javascript',
        'css': 'javascript',
        'sql': 'sql',
      };
      setSelectedLanguage(skillToLanguage[rawLang] || 'python');
    }
  }, [currentQuestionIndex, currentPhase, codingQuestions]);
  const navigate = useNavigate();
  const location = useLocation();

  const assessmentIdFromState = location.state?.assessmentId;

  useEffect(() => {
    // Check if we have an assessment ID from location state or localStorage
    const currentAssessmentId = assessmentIdFromState || localStorage.getItem('assessmentId');
    console.log('TechnicalAssessmentPage - assessmentId from state:', assessmentIdFromState);
    console.log('TechnicalAssessmentPage - assessmentId from localStorage:', currentAssessmentId);

    if (currentAssessmentId) {
      setAssessmentId(currentAssessmentId);
      loadQuestions('easy', currentAssessmentId);
    } else {
      startAssessment();
    }

    // Timer
    const timer = setInterval(() => {
      setTimeRemaining(prev => {
        if (prev <= 1) {
          clearInterval(timer);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [assessmentIdFromState]);

  const startAssessment = async () => {
    try {
      console.log('Starting technical assessment...');
      // Check if we already have an assessment ID from localStorage
      const existingAssessmentId = localStorage.getItem('assessmentId');
      console.log('Existing assessment ID from localStorage:', existingAssessmentId);
      if (existingAssessmentId) {
        console.log('Using existing assessment ID:', existingAssessmentId);
        setAssessmentId(existingAssessmentId);
        await loadQuestions('easy', existingAssessmentId);
        return;
      }

      // Get required data from localStorage
      const jobRole = localStorage.getItem('selectedJobRole');
      const selectedSkills = JSON.parse(localStorage.getItem('selectedSkills') || '[]');
      const assessmentData = JSON.parse(localStorage.getItem('assessmentData') || '{}');

      console.log('Job role:', jobRole);
      console.log('Selected skills:', selectedSkills);
      console.log('Assessment data:', assessmentData);

      // If we don't have the required data, redirect to the beginning
      if (!jobRole || !selectedSkills.length) {
        setError('No assessment data found. Please go back and select job role and skills again.');
        // Redirect to the beginning after a delay
        setTimeout(() => {
          navigate('/category');
        }, 3000);
        return;
      }

      console.log('Creating new assessment with:', {
        userId: assessmentData.userId || localStorage.getItem('userId') || 'anonymous',
        jobRole: jobRole,
        selectedSkills: selectedSkills,
        assessmentType: 'technical'
      });

      // Create a new assessment
      const response = await apiService.generateQuestions({
        userId: assessmentData.userId || localStorage.getItem('userId') || 'anonymous',
        jobRole: jobRole,
        selectedSkills: selectedSkills,
        assessmentType: 'technical'
      });

      console.log('Assessment created:', response);
      setAssessmentId(response.assessmentId);
      localStorage.setItem('assessmentId', response.assessmentId);
      console.log('Stored assessment ID in localStorage:', response.assessmentId);
      await loadQuestions('easy', response.assessmentId);
    } catch (err) {
      setError('Failed to start assessment: ' + err.message);
      console.error('Error starting assessment:', err);
    }
  };

  const loadQuestions = async (level, id) => {
    try {
      setLoading(true);
      setError(null);
      // Make sure we have a valid assessmentId
      const currentAssessmentId = id || assessmentId || localStorage.getItem('assessmentId');
      console.log('Loading questions for assessment ID:', currentAssessmentId, 'level:', level);

      if (!currentAssessmentId) {
        throw new Error('No assessment ID available');
      }

      const response = await apiService.getQuestionsByLevel(currentAssessmentId, level);
      console.log('Questions loaded:', response);

      // For technical assessment, we have general, coding, hr, and voice_hr questions
      const general = response.questions.general || [];
      const coding = response.questions.coding || [];
      const hr = response.questions.hr || [];
      const voiceHr = response.questions.voice_hr || [];

      setGeneralQuestions(general);
      setCodingQuestions(coding);
      setHrQuestions(hr);
      setVoiceHrQuestions(voiceHr);
      setCurrentLevel(level);

      const initialPhase =
      general.length > 0 ? 'general' :
      coding.length > 0 ? 'coding' :
      hr.length > 0 ? 'hr' :
      voiceHr.length > 0 ? 'voice_hr':
      'general';

      setCurrentPhase(initialPhase);
      setCurrentQuestionIndex(0);
      setLoading(false);

      // If no questions were loaded, show an error
      if (general.length === 0 && coding.length === 0 && hr.length === 0 && voiceHr.length === 0) {
        setError('No questions available for this assessment. Please try starting over.');
      }
    } catch (err) {
      setError('Failed to load questions: ' + err.message);
      console.error('Error loading questions:', err);
      setLoading(false);
    }
  };

  const getCurrentQuestions = () => {
    switch(currentPhase) {
      case 'general':
        return generalQuestions;
      case 'coding':
        return codingQuestions;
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
      if (currentPhase === 'general' && codingQuestions.length > 0) {
        setCurrentPhase('coding');
        setCurrentQuestionIndex(0);
      } else if (currentPhase === 'coding' && hrQuestions.length > 0) {
        setCurrentPhase('hr');
        setCurrentQuestionIndex(0);
      } else if (currentPhase === 'hr' && voiceHrQuestions.length > 0) {
        setCurrentPhase('voice_hr');
        setCurrentQuestionIndex(0);
      } else {
        // Move to next level
        if (currentLevel === 'easy') {
          loadQuestions('medium', assessmentId);
        } else if (currentLevel === 'medium') {
          loadQuestions('advanced', assessmentId);
        } else {
          // Assessment completed - navigate to final results page
          submitAssessment();
        }
      }
    }
  };

  const handlePreviousQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(prev => prev - 1);
    } else if (currentPhase === 'coding' && generalQuestions.length > 0) {
      // Switch back to general questions if we're at the beginning of coding questions
      setCurrentPhase('general');
      setCurrentQuestionIndex(generalQuestions.length - 1);
    } else if (currentPhase === 'hr' && codingQuestions.length > 0) {
      // Switch back to coding questions if we're at the beginning of HR questions
      setCurrentPhase('coding');
      setCurrentQuestionIndex(codingQuestions.length - 1);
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

  const handleRunCode = async () => {
    setIsRunning(true);
    setRunResult(null);

    try {
      // Get current question
      const currentQuestions = getCurrentQuestions();
      const currentQuestion = currentQuestions[currentQuestionIndex];

      // Get current answer
      const currentAnswer = answers[currentQuestion.id] || (currentQuestion.template || '');

      // Use the selected language
      const language = selectedLanguage;

      const result = await apiService.runCode(currentAnswer, language);

      setIsRunning(false);
      setRunResult({
        success: !result.error && result.status !== 'compilation_error' && result.status !== 'runtime_error',
        output: result.output || result.error || 'No output',
        time: result.execution_time ? `${result.execution_time}s` : "0.05s",
        memory: result.memory ? `${result.memory}MB` : "12.5MB",
        status: result.status || 'passed'
      });
    } catch (error) {
      setIsRunning(false);
      setRunResult({
        success: false,
        output: `Error running code: ${error.message}`,
        time: null,
        memory: null,
        status: 'error'
      });
    }
  };

  const handleRunTestCases = async () => {
    setIsRunning(true);
    setRunResult(null);

    try {
      // Get current question
      const currentQuestions = getCurrentQuestions();
      const currentQuestion = currentQuestions[currentQuestionIndex];

      // Get current answer
      const currentAnswer = answers[currentQuestion.id] || (currentQuestion.template || '');

      // Use the selected language
      const language = selectedLanguage;

      // Get test cases from the question
      const testCases = currentQuestion.testCases || [];

      const result = await apiService.runTestCases(currentAnswer, language, testCases);

      setIsRunning(false);

      if (result.error) {
        setRunResult({
          success: false,
          output: result.error,
          time: null,
          memory: null
        });
        return;
      }

      // Format the test results
      let output = `Test Results:\n\n`;
      if (result.test_results && result.test_results.results) {
        result.test_results.results.forEach(test => {
          output += `${test.passed ? '✓' : '✗'} Test Case ${test.test_case}: ${test.passed ? 'PASSED' : 'FAILED'}\n`;
          if (!test.passed) {
            output += `  Input: ${test.input}\n`;
            output += `  Expected: ${test.expected}\n`;
            output += `  Actual: ${test.actual}\n`;
            if (test.status) {
              output += `  Status: ${test.status}\n`;
            }
            if (test.error) {
              output += `  Error: ${test.error}\n`;
            }
            output += `\n`;
          }
        });

        output += `\n${result.test_results.passed_tests}/${result.test_results.total_tests} test cases passed`;
      } else {
        output = result.output || 'No test results available';
      }

      setRunResult({
        success: result.test_results ? result.test_results.passed_tests === result.test_results.total_tests : false,
        output: output,
        time: result.execution_time ? `${result.execution_time}s` : "0.12s",
        memory: result.memory ? `${result.memory}MB` : "15.2MB"
      });
    } catch (error) {
      setIsRunning(false);
      setRunResult({
        success: false,
        output: `Error running test cases: ${error.message}`,
        time: null,
        memory: null
      });
    }
  };

  const submitAssessment = async () => {
    try {
      const currentAssessmentId = assessmentId || localStorage.getItem('assessmentId');

      // Prepare answers with additional metadata for coding questions
      const answersWithMetadata = { ...answers };

      // For coding questions, we might want to include language information
      // This is handled by the backend based on the question structure
      await apiService.submitAnswers(currentAssessmentId, { answers: answersWithMetadata });
      localStorage.setItem('assessmentId', currentAssessmentId);
      // Navigate to final results page
      navigate('/final-result');
    } catch (err) {
      setError('Failed to submit assessment');
      console.error(err);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs < 10 ? '0' : ''}${secs}`;
  };

  const currentQuestions = getCurrentQuestions();

  // Check if we have questions to display
  const hasQuestions = currentQuestions && currentQuestions.length > 0;
  const currentQuestion = hasQuestions ? currentQuestions[currentQuestionIndex] : null;

  console.log('Current questions:', currentQuestions);
  console.log('Current question index:', currentQuestionIndex);
  console.log('Current question:', currentQuestion);

  if (loading) return <Loader message="Loading technical assessment..." />;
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
          Technical Assessment
        </h1>
        <div className="text-lg font-semibold rounded-lg" style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF', padding: '0.5rem 1rem' }}>
          {formatTime(timeRemaining)}
        </div>
      </div>

      {/* Progress Indicator */}
      <div className="rounded-lg p-4 mb-6" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <div className="flex justify-between items-center mb-3">
          <div style={{ color: '#5E5E61', fontSize: '0.875rem' }}>
            Level: <span className={`font-semibold capitalize`} style={{ color: currentLevel === 'easy' ? '#10B981' : currentLevel === 'medium' ? '#F59E0B' : '#EF4444' }}>{currentLevel}</span> |
            Phase: <span className="font-semibold capitalize" style={{ color: currentPhase === 'general' ? '#6C63FF' : currentPhase === 'coding' ? '#10B981' : currentPhase === 'hr' ? '#F39C12' : '#9B59B6' }}>
              {currentPhase === 'general' ? 'General Questions' :
               currentPhase === 'coding' ? 'Coding Challenges' :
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

          {/* Render coding question UI if it's a coding question */}
          {currentQuestion && currentQuestion.skill === 'coding' ? (
            <div className="space-y-6">
              {/* Problem Description */}
              {currentQuestion.description && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Problem Description</h3>
                  <p style={{ color: '#1A1A1E' }}>{currentQuestion.description}</p>
                </div>
              )}

              {/* Input Format */}
              {currentQuestion.inputFormat && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Input Format</h3>
                  <div className="p-4 rounded-lg bg-gray-50 border border-gray-200">
                    <p style={{ color: '#1A1A1E' }}>{currentQuestion.inputFormat}</p>
                  </div>
                </div>
              )}

              {/* Output Format */}
              {currentQuestion.outputFormat && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Output Format</h3>
                  <div className="p-4 rounded-lg bg-gray-50 border border-gray-200">
                    <p style={{ color: '#1A1A1E' }}>{currentQuestion.outputFormat}</p>
                  </div>
                </div>
              )}

              {/* Constraints */}
              {currentQuestion.constraints && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Constraints</h3>
                  <div className="p-4 rounded-lg bg-gray-50 border border-gray-200">
                    <p style={{ color: '#1A1A1E' }}>{currentQuestion.constraints}</p>
                  </div>
                </div>
              )}

              {/* Sample Input */}
              {currentQuestion.sampleInput && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Sample Input</h3>
                  <div className="p-4 rounded-lg bg-gray-800 text-white font-mono text-sm overflow-x-auto">
                    {currentQuestion.sampleInput}
                  </div>
                </div>
              )}

              {/* Sample Output */}
              {currentQuestion.sampleOutput && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Sample Output</h3>
                  <div className="p-4 rounded-lg bg-gray-800 text-white font-mono text-sm overflow-x-auto">
                    {currentQuestion.sampleOutput}
                  </div>
                </div>
              )}

              {/* Expected Input/Output Explanation */}
              {currentQuestion.expectedInputOutput && (
                <div className="mb-4">
                  <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Expected Input/Output</h3>
                  <div className="p-4 rounded-lg bg-blue-50 border border-blue-200">
                    <p style={{ color: '#1A1A1E' }}>{currentQuestion.expectedInputOutput}</p>
                  </div>
                </div>
              )}

              {/* Language Selection */}
              <div className="mb-4">
                <label className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Language:</label>
                <select
                  value={selectedLanguage}
                  onChange={(e) => setSelectedLanguage(e.target.value)}
                  className="ml-3 px-3 py-2 rounded-lg border border-gray-300"
                  style={{ backgroundColor: '#FFFFFF', color: '#1A1A1E' }}
                >
                  <option value="python">Python</option>
                  <option value="javascript">JavaScript</option>
                  <option value="java">Java</option>
                  <option value="c">C</option>
                  <option value="cpp">C++</option>
                  <option value="sql">SQL</option>
                </select>
              </div>

              {/* Code Editor */}
              <div className="mb-4">
                <h3 className="text-lg font-semibold mb-2" style={{ color: '#6C63FF' }}>Your Solution</h3>
                <textarea
                  value={answers[currentQuestion.id] || (currentQuestion.template || '')}
                  onChange={(e) => handleAnswer(e.target.value)}
                  className="w-full rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-mono"
                  style={{ border: '1px solid #E2E2E6', backgroundColor: '#1E1E1E', color: '#D4D4D4', minHeight: '250px', padding: '1rem', fontFamily: 'monospace' }}
                  placeholder="Write your code here..."
                />
              </div>

              {/* Run Result Display */}
              {runResult && (
                <div className={`p-4 rounded-lg mb-4 ${
                  runResult.status === 'compilation_error' ? 'bg-red-100 border border-red-300' :
                  runResult.status === 'runtime_error' ? 'bg-yellow-100 border border-yellow-300' :
                  runResult.status === 'time_limit_exceeded' ? 'bg-orange-100 border border-orange-300' :
                  runResult.success ? 'bg-green-100 border border-green-300' : 'bg-red-100 border border-red-300'}`}>
                  <h3 className="text-lg font-semibold mb-2" style={{
                    color: runResult.status === 'compilation_error' ? '#991b1b' :
                           runResult.status === 'runtime_error' ? '#92400e' :
                           runResult.status === 'time_limit_exceeded' ? '#c2410c' :
                           runResult.success ? '#065f46' : '#991b1b' }}>
                    {runResult.status === 'compilation_error' ? 'Compilation Error' :
                     runResult.status === 'runtime_error' ? 'Runtime Error' :
                     runResult.status === 'time_limit_exceeded' ? 'Time Limit Exceeded' :
                     runResult.success ? 'Success' : 'Error'}
                  </h3>
                  <pre className="whitespace-pre-wrap" style={{ color: '#1A1A1E' }}>{runResult.output}</pre>
                  {runResult.time && runResult.memory && (
                    <div className="mt-2 text-sm" style={{ color: '#5E5E61' }}>
                      Time: {runResult.time} | Memory: {runResult.memory}
                    </div>
                  )}
                </div>
              )}

              {/* Run Button for Testing (if backend supports it) */}
              <div className="flex gap-3 mb-4">
                <button
                  className="px-4 py-2 rounded-lg font-semibold transition transform hover:scale-105 disabled:opacity-50"
                  style={{ background: 'linear-gradient(90deg, #F39C12, #F1C40F)', color: '#FFFFFF' }}
                  onClick={handleRunCode}
                  disabled={isRunning}
                >
                  {isRunning ? 'Running...' : 'Run Code'}
                </button>
                <button
                  className="px-4 py-2 rounded-lg font-semibold transition transform hover:scale-105 disabled:opacity-50"
                  style={{ background: 'linear-gradient(90deg, #2ECC71, #27ae60)', color: '#FFFFFF' }}
                  onClick={handleRunTestCases}
                  disabled={isRunning}
                >
                  {isRunning ? 'Testing...' : 'Test Cases'}
                </button>
                <button
                  className="px-4 py-2 rounded-lg font-semibold transition transform hover:scale-105"
                  style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
                  onClick={() => handleAnswer(answers[currentQuestion.id] || (currentQuestion.template || ''))}
                >
                  Save Answer
                </button>
              </div>
            </div>
          ) : currentQuestion && currentQuestion.options && currentPhase !== 'hr' && currentPhase !== 'voice_hr' ? (
            // MCQ Question
            <div className="space-y-3">
              {currentQuestion.options.map((option, index) => (
                <div
                  key={`tech-option-${currentQuestion.id}-${index}`}
                  className="p-4 rounded-lg border-2 cursor-pointer transition-all duration-200"
                  style={{
                    borderColor: answers[currentQuestion.id] === option ? '#6C63FF' : '#E2E2E6',
                    backgroundColor: answers[currentQuestion.id] === option ? 'rgba(108, 99, 255, 0.1)' : '#FFFFFF'
                  }}
                  onClick={() => handleAnswer(option)}
                >
                  <div className="flex items-center">
                    <div className="w-6 h-6 rounded-full border-2 flex items-center justify-center mr-3" style={{ borderColor: answers[currentQuestion.id] === option ? '#6C63FF' : '#E2E2E6' }}>
                      {answers[currentQuestion.id] === option && (
                        <div className="w-3 h-3 rounded-full" style={{ backgroundColor: '#6C63FF' }}></div>
                      )}
                    </div>
                    <span style={{ color: '#1A1A1E' }}>{option}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : currentQuestion ? (
            // HR/voice HR or open-ended Question
            <div>
              <div className="flex justify-between mb-2">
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
                  'Type your answer here...'
                }
              />
              </div>
          ) : (
            <p className="text-red-600">
              No question is available in this phase. Please try loading the assessment again.
            </p>
          )}
                  </div>
        <div className="flex justify-between">
          <button
            onClick={handlePreviousQuestion}
            disabled={
              (currentPhase === 'general' && currentQuestionIndex === 0) ||
              (currentPhase === 'coding' && currentQuestionIndex === 0 && generalQuestions.length > 0) ||
              (currentPhase === 'hr' && currentQuestionIndex === 0 && codingQuestions.length > 0) ||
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
              style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
            >
              {(() => {
                const isLastQuestionInPhase = currentQuestionIndex === currentQuestions.length - 1;
                const hasMorePhasesInLevel =
                  (currentPhase === 'general' && (codingQuestions.length > 0 || hrQuestions.length > 0 || voiceHrQuestions.length > 0)) ||
                  (currentPhase === 'coding' && (hrQuestions.length > 0 || voiceHrQuestions.length > 0)) ||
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

export default TechnicalAssessmentPage;