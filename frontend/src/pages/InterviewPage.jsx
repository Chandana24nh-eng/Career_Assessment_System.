import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Timer from '../components/Timer';
import ProgressBar from '../components/ProgressBar';
import MCQInterviewScreen from '../components/MCQInterviewScreen';
import CodingInterviewScreen from '../components/CodingInterviewScreen';
import ScenarioHRInterviewScreen from '../components/ScenarioHRInterviewScreen';
import MicRecorder from '../components/MicRecorder';
import VoiceAssessment from '../components/VoiceAssessment';
import apiService from '../services/api';

const InterviewPage = () => {
  const { round } = useParams();
  const navigate = useNavigate();
  const [questions, setQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [interviewData, setInterviewData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchQuestions = async () => {
      try {
        setLoading(true);
        setError(null);

        // Get user selections from localStorage
        const trackType = localStorage.getItem('trackType') || 'technical';
        const jobRoleId = localStorage.getItem('selectedJobRole') || 'JR001';

        // Generate assessment if not already done
        let assessmentId = localStorage.getItem('assessmentId');
        if (!assessmentId) {
          // Generate new assessment
          const generateData = {
            userId: 'current_user', // In a real app, get from context
            trackType: trackType,
            jobRoleId: jobRoleId
          };

          const response = await apiService.request('/assessment/generate-assessment', {
            method: 'POST',
            body: JSON.stringify(generateData)
          });

          // Store assessment ID
          assessmentId = response.assessment_id;
          localStorage.setItem('assessmentId', assessmentId);
          localStorage.setItem('currentInterviewId', assessmentId);
        }

        // Get the questions for the current level (easy, medium, advanced)
        // Convert round number to level name (1->easy, 2->medium, 3->advanced)
        let level;
        switch(parseInt(round)) {
          case 1:
          case 4: // HR round 1
          case 7: // Voice HR round 1
            level = 'easy';
            break;
          case 2:
          case 5: // HR round 2
          case 8: // Voice HR round 2
            level = 'medium';
            break;
          case 3:
          case 6: // HR round 3
          case 9: // Voice HR round 3
            level = 'advanced';
            break;
          default:
            level = 'easy';
        }

        const currentAssessmentId = assessmentId;

        // Fetch questions from backend API
        const response = await apiService.request(`/questions/${currentAssessmentId}/${level}`);
        const questionData = response.questions;

        // Determine which questions to use based on round
        let roundQuestions = [];
        switch(parseInt(round)) {
          case 1: // Technical MCQ
          case 2: // Technical Medium
          case 3: // Technical Advanced
            roundQuestions = questionData.general || [];
            break;
          case 4: // Coding round
            roundQuestions = questionData.coding || [];
            break;
          case 5: // HR round
            roundQuestions = questionData.hr || [];
            break;
          case 6: // Voice HR round
            roundQuestions = questionData.voice_hr || [];
            break;
          case 7: // Non-technical MCQ
          case 8: // Non-technical Medium
          case 9: // Non-technical Advanced
            roundQuestions = questionData.general || [];
            break;
          default:
            roundQuestions = questionData.general || [];
        }

        // Update interview data
        setInterviewData({
          interviewId: currentAssessmentId,
          track: trackType,
          currentRound: parseInt(round),
          totalRounds: 9 // Updated to accommodate all rounds
        });

        setQuestions(roundQuestions);
      } catch (error) {
        console.error('Error fetching questions:', error);
        setError('Failed to load questions. Please try again.');
      } finally {
        setLoading(false);
      }
    };

    fetchQuestions();
  }, [round]);

  const handleAnswerChange = (questionId, answer) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  };

  const handleNextQuestion = async () => {
    // Submit current answers before moving to next question
    await submitCurrentAnswers();

    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      // Move to next round or submission page
      const nextRound = parseInt(round) + 1;
      if (nextRound <= 9) { // Updated max rounds to 9
        navigate(`/interview/${nextRound}`);
      } else {
        navigate('/interview/submission');
      }
    }
  };

  const handlePreviousQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    }
  };

  const handleSkipQuestion = async () => {
    // Submit current answers (even if empty) before skipping
    await submitCurrentAnswers();

    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      // Move to next round or submission page
      const nextRound = parseInt(round) + 1;
      if (nextRound <= 9) { // Updated max rounds to 9
        navigate(`/interview/${nextRound}`);
      } else {
        navigate('/interview/submission');
      }
    }
  };

  const submitCurrentAnswers = async () => {
    if (!interviewData || Object.keys(answers).length === 0) return;

    try {
      const submissionData = {
        interviewId: interviewData.interviewId,
        roundNumber: parseInt(round),
        answers: answers,
        timeTracking: {
          round: parseInt(round),
          question: currentQuestionIndex + 1,
          timeSpent: 0 // In a real app, you'd track actual time spent
        }
      };

      // Submit to backend
      await apiService.request('/interview/submit', {
        method: 'POST',
        body: JSON.stringify(submissionData)
      });
    } catch (error) {
      console.error('Error submitting answers:', error);
      // Still proceed to next question even if submission fails
    }
  };

  const handleCodeChange = (code) => {
    const currentQuestion = questions[currentQuestionIndex];
    handleAnswerChange(currentQuestion.id, code);
  };

  const handleRunTestCases = async (code, questionId) => {
    // In a real implementation, this would call the backend API
    console.log("Running test cases for:", questionId);
    // Simulate API call
    return await new Promise(resolve => setTimeout(() => resolve({ success: true }), 1000));
  };

  const handleSubmitCode = async (code, language) => {
    const currentQuestion = questions[currentQuestionIndex];
    handleAnswerChange(currentQuestion.id, { code, language });
    await handleNextQuestion();
  };

  const handleSubmitText = async (text) => {
    const currentQuestion = questions[currentQuestionIndex];
    handleAnswerChange(currentQuestion.id, text);
    await handleNextQuestion();
  };

  const handleSubmitVoice = async (voiceData) => {
    const currentQuestion = questions[currentQuestionIndex];
    handleAnswerChange(currentQuestion.id, voiceData);
    await handleNextQuestion();
  };

  const handleTimeout = async () => {
    // Submit current answers before timeout
    await submitCurrentAnswers();
    // Auto-submit when time runs out
    handleNextQuestion();
  };

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center">Loading interview questions...</div>;
  }

  if (error) {
    return <div className="min-h-screen flex items-center justify-center text-red-500">{error}</div>;
  }

  if (!interviewData) {
    return <div>Loading...</div>;
  }

  const currentQuestion = questions[currentQuestionIndex];

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        {/* Progress Bar */}
        <ProgressBar currentRound={interviewData.currentRound} totalRounds={interviewData.totalRounds} />

        {/* Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-800">Interview Round {interviewData.currentRound}</h1>
              <p className="text-gray-600">
                {interviewData.currentRound === 1 && "Technical MCQ Questions (Easy Level)"}
                {interviewData.currentRound === 2 && "Technical MCQ Questions (Medium Level)"}
                {interviewData.currentRound === 3 && "Technical MCQ Questions (Advanced Level)"}
                {interviewData.currentRound === 4 && "Coding Challenges"}
                {interviewData.currentRound === 5 && "HR Interview Questions"}
                {interviewData.currentRound === 6 && "Voice HR Assessment"}
                {interviewData.currentRound === 7 && "Non-Technical MCQ Questions (Easy Level)"}
                {interviewData.currentRound === 8 && "Non-Technical MCQ Questions (Medium Level)"}
                {interviewData.currentRound === 9 && "Non-Technical MCQ Questions (Advanced Level)"}
              </p>
            </div>
          </div>
        </div>

        {/* Question Area */}
        <div className="mb-6">
          {currentQuestion ? (
            <div>
              <div className="mb-4">
                <span className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
                  Question {currentQuestionIndex + 1} of {questions.length} | Difficulty: {currentQuestion.difficulty || 'medium'}
                </span>
              </div>

              {currentQuestion.type === 'coding' ? (
                <CodingInterviewScreen
                  question={currentQuestion}
                  onCodeChange={handleCodeChange}
                  onRunTestCases={(code) => handleRunTestCases(code, currentQuestion.id)}
                  onSubmit={handleSubmitCode}
                  difficulty={currentQuestion.difficulty}
                  onTimeout={handleTimeout}
                  totalQuestions={questions.length}
                  questionIndex={currentQuestionIndex}
                />
              ) : currentQuestion.type === 'text' || currentQuestion.skill === 'hr' || currentQuestion.skill === 'soft-skills' ? (
                <ScenarioHRInterviewScreen
                  question={currentQuestion}
                  onAnswerChange={handleAnswerChange}
                  onSubmit={handleSubmitText}
                  onTimeout={handleTimeout}
                />
              ) : currentQuestion.type === 'mcq' ? (
                <MCQInterviewScreen
                  question={currentQuestion}
                  onAnswerChange={(answer) => handleAnswerChange(currentQuestion.id, answer)}
                  onNext={handleNextQuestion}
                  onSkip={handleSkipQuestion}
                  difficulty={currentQuestion.difficulty}
                  onTimeout={handleTimeout}
                />
              ) : currentQuestion.type === 'voice' || currentQuestion.skill === 'voice_hr' ? (
                <VoiceAssessment
                  question={currentQuestion}
                  questionIndex={currentQuestionIndex}
                  totalQuestions={questions.length}
                  onAnswerSubmit={handleSubmitVoice}
                  onNext={handleNextQuestion}
                  onBack={handlePreviousQuestion}
                />
              ) : (
                <div className="bg-white rounded-lg shadow-md p-6">
                  <h3 className="text-xl font-bold mb-4">{currentQuestion.question}</h3>
                  <textarea
                    value={answers[currentQuestion.id] || ''}
                    onChange={(e) => handleAnswerChange(currentQuestion.id, e.target.value)}
                    className="w-full h-40 p-3 border border-gray-300 rounded-lg"
                    placeholder="Type your answer here..."
                  />
                  <div className="mt-4 flex justify-end">
                    <button
                      onClick={handleNextQuestion}
                      className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
                    >
                      Submit Answer
                    </button>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="text-center py-12">
              <h2 className="text-xl font-semibold text-gray-800 mb-4">No questions available for this round</h2>
              <button
                onClick={() => navigate('/interview/submission')}
                className="bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-lg"
              >
                Continue to Results
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default InterviewPage;