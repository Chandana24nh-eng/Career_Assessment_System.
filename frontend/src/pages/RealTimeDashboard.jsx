import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import realtimeService from '../services/realtimeService';

const RealTimeDashboard = () => {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const assessmentId = localStorage.getItem('assessmentId');

  useEffect(() => {
    const user = localStorage.getItem('user');

    if (!user) {
      navigate('/login');
      return;
    }

    if (assessmentId) {
      realtimeService.setAssessmentId(assessmentId);
    }

    const handleRealtimeUpdate = (data) => {
      if (data) {
        setResults(data);
      }
      setLoading(false);
    };

    realtimeService.addListener(handleRealtimeUpdate);

    const fetchInitialData = async () => {
      try {
        if (assessmentId) {
          await realtimeService.fetchResults();
        } else {
          setLoading(false);
        }
      } catch (err) {
        console.error('Failed to load results:', err);
        setError('Failed to load results');
        setLoading(false);
      }
    };

    fetchInitialData();

    if (assessmentId) {
      realtimeService.startPolling(5000);
    }

    return () => {
      realtimeService.removeListener(handleRealtimeUpdate);
      realtimeService.stopPolling();
    };
  }, [assessmentId, navigate]);

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  /*
   * IMPORTANT:
   * Backend uses "difficulty", not "level".
   * Normalize "hard" to "advanced" for the dashboard.
   */
  const normalizeDifficulty = (question) => {
    const difficulty = (
      question?.difficulty ||
      question?.level ||
      'medium'
    ).toLowerCase();

    if (difficulty === 'hard') {
      return 'advanced';
    }

    if (['easy', 'medium', 'advanced'].includes(difficulty)) {
      return difficulty;
    }

    return 'medium';
  };

  const getLevelStats = (level) => {
    if (!results || !Array.isArray(results.questions)) {
      return {
        accuracy: 0,
        correct: 0,
        total: 0
      };
    }

    const levelQuestions = results.questions.filter(
      (question) => normalizeDifficulty(question) === level
    );

    const total = levelQuestions.length;

    const correct = levelQuestions.filter(
      (question) => question.isCorrect === true
    ).length;

    const accuracy =
      total > 0
        ? Math.round((correct / total) * 100)
        : 0;

    return {
      accuracy,
      correct,
      total
    };
  };

  const calculateOverallScore = () => {
    if (results && typeof results.overallScore === 'number') {
      return Math.round(results.overallScore);
    }
    if (!results || !Array.isArray(results.questions) || results.questions.length === 0) {
      return 0;
    }

    const correctAnswers = results.questions.filter(
      (question) => question.isCorrect === true
    ).length;

    return Math.round(
      (correctAnswers / results.questions.length) * 100
    );
  };

  const calculateAttemptedQuestions = () => {
    if (!results || !Array.isArray(results.questions)) {
      return 0;
    }

    return results.questions.filter((question) => {
      return (
        question.isAnswered === true ||
        (
          question.userAnswer !== undefined &&
          question.userAnswer !== null &&
          String(question.userAnswer).trim() !== ''
        )
      );
    }).length;
  };

  const calculateCorrectAnswers = () => {
    if (!results || !Array.isArray(results.questions)) {
      return 0;
    }

    return results.questions.filter(
      (question) => question.isCorrect === true
    ).length;
  };

  const calculateIncorrectAnswers = () => {
    if (!results || !Array.isArray(results.questions)) {
      return 0;
    }

    return results.questions.filter((question) => {
      const answered =
        question.isAnswered === true ||
        (
          question.userAnswer !== undefined &&
          question.userAnswer !== null &&
          String(question.userAnswer).trim() !== ''
        );

      return answered && question.isCorrect !== true;
    }).length;
  };

  const handleGetStarted = () => {
    navigate('/category');
  };

  if (loading) {
    return <Loader message="Loading real-time dashboard..." />;
  }

  if (error) {
    return (
      <div className="max-w-4xl mx-auto p-6">
        <div className="error text-red-500 p-4 bg-red-900/40 rounded-lg border border-red-700/50">
          {error}
        </div>

        <button
          onClick={handleGetStarted}
          className="mt-4 px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
        >
          Start New Assessment
        </button>
      </div>
    );
  }

  if (!assessmentId) {
    return (
      <div className="max-w-4xl mx-auto p-6">
        <div className="text-center py-12">
          <h1 className="text-4xl font-bold mb-4 text-[#1A1A1E]">
            Real-Time Assessment Dashboard
          </h1>

          <p className="text-xl text-[#5E5E61] mb-8">
            No active assessment found
          </p>

          <button
            onClick={handleGetStarted}
            className="px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
          >
            Start New Assessment
          </button>
        </div>
      </div>
    );
  }

  const overallScore = calculateOverallScore();
  const attemptedQuestions = calculateAttemptedQuestions();
  const correctAnswers = calculateCorrectAnswers();
  const incorrectAnswers = calculateIncorrectAnswers();

  const totalQuestions = results?.questions?.length || 0;

  /*
   * Group questions using the actual backend fields:
   * track
   * type
   * difficulty
   */

const groupQuestionsByTypeAndLevel = () => {
  const grouped = {
    technical: {
      easy: [],
      medium: [],
      advanced: []
    },
    nonTechnical: {
      easy: [],
      medium: [],
      advanced: []
    },
    coding: {
      easy: [],
      medium: [],
      advanced: []
    },
    hr: {
      easy: [],
      medium: [],
      advanced: []
    }
  };

  if (!results || !Array.isArray(results.questions)) {
    return grouped;
  }

  const assessmentType = (
    results.assessmentType || ''
  ).toLowerCase();

  results.questions.forEach((question) => {
    const level = normalizeDifficulty(question);

    const type = (
      question.type || ''
    ).toLowerCase();

    const track = (
      question.track || ''
    ).toLowerCase();

    const skill = (
      question.skill || ''
    ).toLowerCase();

    if (
      type === 'coding' ||
      skill === 'coding'
    ) {
      grouped.coding[level].push(question);
    } else if (
      type === 'hr' ||
      type === 'voice' ||
      type === 'text' ||
      type === 'situational' ||
      type === 'personality' ||
      skill === 'hr' ||
      skill === 'voice_hr'
    ) {
      grouped.hr[level].push(question);
    } else if (
      track === 'technical' ||
      skill === 'technical' ||
      assessmentType === 'technical'
    ) {
      grouped.technical[level].push(question);
    } else {
      grouped.nonTechnical[level].push(question);
    }
  });

  return grouped;
};




  const renderQuestion = (question, index) => {
    const userAnswer =
      question.userAnswer !== undefined &&
      question.userAnswer !== null
        ? String(question.userAnswer)
        : '';

    const hasAnswer =
      question.isAnswered === true ||
      userAnswer.trim() !== '';

    return (
      <div
        key={question.id || index}
        className={`border rounded-lg p-4 mb-4 ${
          !hasAnswer
            ? 'border-orange-300 bg-orange-50'
            : question.isCorrect
            ? 'border-green-200 bg-white'
            : 'border-red-200 bg-white'
        }`}
      >
        <div className="flex flex-wrap justify-between items-start gap-2 mb-3">
          <h4 className="font-semibold text-[#1A1A1E]">
            Question {index + 1}:{' '}
            {question.question ||
              question.question_text ||
              'Unknown Question'}
          </h4>

          <div className="flex flex-wrap gap-2">
            <span className="px-2 py-1 rounded text-xs font-medium bg-blue-100 text-blue-800 capitalize">
              {(question.codingSkill || question.skill || 'general').replace(/_/g, ' ')}
            </span>
            {!hasAnswer && (
              <span className="px-2 py-1 rounded text-xs font-semibold bg-orange-100 text-orange-800">
                Not Answered
              </span>
            )}

            {hasAnswer && (
              <span
                className={`px-2 py-1 rounded text-xs font-semibold ${
                  question.isCorrect
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}
              >
                {question.isCorrect ? 'Correct' : 'Incorrect'}
              </span>
            )}
          </div>
        </div>

        {Array.isArray(question.options) && question.options.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2 mb-3">
            {question.options.map((opt, oIdx) => {
              const isUserChoice = userAnswer === opt;
              const isRight = question.correct_answer === opt;
              return (
                <div
                  key={oIdx}
                  className={`px-3 py-2 rounded border text-sm ${
                    isRight
                      ? 'border-green-500 bg-green-50 text-green-900 font-medium'
                      : isUserChoice
                      ? 'border-red-400 bg-red-50 text-red-900'
                      : 'border-gray-200 bg-gray-50 text-gray-700'
                  }`}
                >
                  {opt}
                  {isRight && <span className="ml-2 text-xs font-bold">(Correct)</span>}
                  {isUserChoice && !isRight && <span className="ml-2 text-xs font-bold">(Your Choice)</span>}
                </div>
              );
            })}
          </div>
        )}

        {hasAnswer ? (
          <div className="mb-3">
            <p className="text-sm font-medium mb-1 text-[#5E5E61]">
              Your Answer:
            </p>
            <div className="p-3 rounded bg-gray-50 whitespace-pre-wrap font-mono text-sm">
              {userAnswer}
            </div>
          </div>
        ) : (
          <div className="mb-3">
            <p className="text-sm font-medium mb-1 text-[#5E5E61]">
              Status:
            </p>
            <div className="p-3 rounded bg-orange-100 text-orange-800 text-sm">
              Not answered yet
            </div>
          </div>
        )}

        {question.correct_answer && (
          <div className="mb-3">
            <p className="text-sm font-medium mb-1 text-green-700">
              Correct Answer:
            </p>
            <div className="p-2.5 rounded bg-green-50 text-green-900 text-sm font-medium">
              {question.correct_answer}
            </div>
          </div>
        )}

        {question.explanation && (
          <div className="mb-3">
            <p className="text-sm font-medium mb-1 text-blue-800">
              Explanation:
            </p>
            <div className="p-3 rounded bg-blue-50 text-sm text-[#1A1A1E]">
              {question.explanation}
            </div>
          </div>
        )}

        {question.analysis && (
          <div>
            <p className="text-sm font-medium mb-1 text-[#5E5E61]">
              Feedback{question.analysis.score !== undefined ? ` (Score: ${question.analysis.score}%)` : ''}:
            </p>

            <div className="p-3 rounded bg-gray-100 text-sm">
              {question.analysis.feedback ||
                'No feedback available'}
            </div>
          </div>
        )}
      </div>
    );
  };

  const groupedQuestions = groupQuestionsByTypeAndLevel();
  const trackType = (results?.track || results?.assessmentType || '').toLowerCase();
  const isTechTrack = trackType === 'technical' || trackType === 'both' || !trackType;
  const isNonTechTrack = trackType === 'nontechnical' || trackType === 'soft-skills' || trackType === 'both';

  return (
    <div className="max-w-6xl mx-auto p-6">

      {/* Header */}
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 text-[#1A1A1E]">
          Real-Time Assessment Dashboard
        </h1>

        <p className="text-xl text-[#5E5E61]">
          Track your progress as you complete the assessment
        </p>
      </div>

      {/* Overall Performance */}
      <div className="rounded-lg p-8 mb-8 text-center bg-white border border-[#E2E2E6] shadow-lg">
        <h2 className="text-2xl font-bold mb-4 text-[#1A1A1E]">
          📊 Overall Performance
        </h2>

        <div
          className={`text-6xl font-bold mb-2 ${getScoreColor(
            overallScore
          )}`}
        >
          {overallScore}%
        </div>

        <div className="text-lg text-[#5E5E61]">
          {attemptedQuestions === 0
            ? 'No questions attempted yet'
            : overallScore >= 80
            ? 'Excellent'
            : overallScore >= 60
            ? 'Good'
            : 'Needs Improvement'}
        </div>

        <div className="w-full bg-gray-200 rounded-full h-4 mt-6">
          <div
            className="h-4 rounded-full"
            style={{
              width: `${overallScore}%`,
              background:
                overallScore >= 80
                  ? '#10B981'
                  : overallScore >= 60
                  ? '#F59E0B'
                  : '#EF4444'
            }}
          />
        </div>

        <div className="mt-4 text-sm text-[#5E5E61]">
          Updated in real-time • Last updated:{' '}
          {new Date().toLocaleTimeString()}
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">

        <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
          <div className="text-3xl font-bold text-[#6C63FF]">
            {totalQuestions}
          </div>
          <div className="text-[#5E5E61]">
            Total Questions
          </div>
        </div>

        <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
          <div className="text-3xl font-bold text-[#3498DB]">
            {attemptedQuestions}
          </div>
          <div className="text-[#5E5E61]">
            Questions Attempted
          </div>
        </div>

        <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
          <div className="text-3xl font-bold text-[#2ECC71]">
            {correctAnswers}
          </div>
          <div className="text-[#5E5E61]">
            Correct Answers
          </div>
        </div>

        <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
          <div className="text-3xl font-bold text-[#E74C3C]">
            {incorrectAnswers}
          </div>
          <div className="text-[#5E5E61]">
            Incorrect Answers
          </div>
        </div>

      </div>

      {/* Difficulty Breakdown */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          📈 Difficulty-Level Breakdown
        </h2>

        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">

            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Level
                </th>

                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Accuracy
                </th>

                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Correct / Attempted
                </th>
              </tr>
            </thead>

            <tbody className="bg-white divide-y divide-gray-200">
              {['easy', 'medium', 'advanced'].map((level) => {
                const stats = getLevelStats(level);

                return (
                  <tr key={level}>

                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 capitalize">
                      {level}
                    </td>

                    <td
                      className={`px-6 py-4 whitespace-nowrap text-sm ${getScoreColor(
                        stats.accuracy
                      )}`}
                    >
                      {stats.accuracy}%
                    </td>

                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {stats.correct} / {stats.total} Correct
                    </td>

                  </tr>
                );
              })}
            </tbody>

          </table>
        </div>
      </div>

      {/* Technical Questions */}
      {isTechTrack && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">

        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          💻 Technical Assessment Questions & Answers
        </h2>

        {['easy', 'medium', 'advanced'].map((level) => {
          const questions = groupedQuestions.technical[level];

          if (!questions || questions.length === 0) {
            return null;
          }

          return (
            <div key={level} className="mb-6">

              <h3 className="text-xl font-semibold mb-4 capitalize text-[#6C63FF]">
                {level} Level
              </h3>

              {questions.map((question, index) =>
                renderQuestion(question, index)
              )}

            </div>
          );
        })}

        {groupedQuestions.technical.easy.length === 0 &&
          groupedQuestions.technical.medium.length === 0 &&
          groupedQuestions.technical.advanced.length === 0 && (
            <p className="text-[#5E5E61]">
              No technical questions available for this assessment.
            </p>
          )}

      </div>
      )}

      {/* Coding Questions */}
      {isTechTrack && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">

        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          ⌨️ Coding Assessment Questions & Answers
        </h2>

        {['easy', 'medium', 'advanced'].map((level) => {
          const questions = groupedQuestions.coding[level];

          if (!questions || questions.length === 0) {
            return null;
          }

          return (
            <div key={level} className="mb-6">

              <h3 className="text-xl font-semibold mb-4 capitalize text-[#6C63FF]">
                {level} Level
              </h3>

              {questions.map((question, index) =>
                renderQuestion(question, index)
              )}

            </div>
          );
        })}

        {groupedQuestions.coding.easy.length === 0 &&
          groupedQuestions.coding.medium.length === 0 &&
          groupedQuestions.coding.advanced.length === 0 && (
            <p className="text-[#5E5E61]">
              No coding questions available for this assessment.
            </p>
          )}

      </div>
      )}

      {/* HR Questions */}
      {isNonTechTrack && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">

        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          🎤 HR/Communication Assessment Questions
        </h2>

        {['easy', 'medium', 'advanced'].map((level) => {
          const questions = groupedQuestions.hr[level];

          if (!questions || questions.length === 0) {
            return null;
          }

          return (
            <div key={level} className="mb-6">

              <h3 className="text-xl font-semibold mb-4 capitalize text-[#6C63FF]">
                {level} Level
              </h3>

              {questions.map((question, index) =>
                renderQuestion(question, index)
              )}

            </div>
          );
        })}

        {groupedQuestions.hr.easy.length === 0 &&
          groupedQuestions.hr.medium.length === 0 &&
          groupedQuestions.hr.advanced.length === 0 && (
            <p className="text-[#5E5E61]">
              No HR/Communication questions available for this assessment.
            </p>
          )}

      </div>
      )}

      {/* Non-Technical Questions */}
      {isNonTechTrack && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">

        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          🧠 Non-Technical Assessment Questions & Answers
        </h2>

        {['easy', 'medium', 'advanced'].map((level) => {
          const questions =
            groupedQuestions.nonTechnical[level];

          if (!questions || questions.length === 0) {
            return null;
          }

          return (
            <div key={level} className="mb-6">

              <h3 className="text-xl font-semibold mb-4 capitalize text-[#2ECC71]">
                {level} Level
              </h3>

              {questions.map((question, index) =>
                renderQuestion(question, index)
              )}

            </div>
          );
        })}

        {groupedQuestions.nonTechnical.easy.length === 0 &&
          groupedQuestions.nonTechnical.medium.length === 0 &&
          groupedQuestions.nonTechnical.advanced.length === 0 && (
            <p className="text-[#5E5E61]">
              No non-technical questions available for this assessment.
            </p>
          )}

      </div>
      )}

      {/* Technical Upskilling Plan, Projects & Resources */}
      {isTechTrack && results?.analysis?.technical && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          🚀 Technical Upskilling Plan & Resources
        </h2>

        {Array.isArray(results.analysis.technical.roadmap) && results.analysis.technical.roadmap.length > 0 && (
          <div className="mb-6">
            <h3 className="text-xl font-semibold mb-3 text-[#6C63FF]">Technical Upskilling Plan</h3>
            <div className="space-y-2.5">
              {results.analysis.technical.roadmap.map((step, idx) => (
                <div key={idx} className="flex items-start">
                  <div className="flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center mr-3 bg-[#6C63FF] text-white text-sm font-bold">
                    {idx + 1}
                  </div>
                  <div className="p-3 rounded-lg bg-[#6c63ff]/10 flex-1 text-[#1A1A1E] text-sm">
                    {step}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {Array.isArray(results.analysis.technical.projects) && results.analysis.technical.projects.length > 0 && (
          <div className="mb-6">
            <h3 className="text-xl font-semibold mb-3 text-[#6C63FF]">Recommended Technical Projects</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {results.analysis.technical.projects.map((proj, idx) => (
                <div key={idx} className="p-3 rounded-lg border border-[#E2E2E6] bg-gray-50 text-sm font-medium text-[#1A1A1E]">
                  {proj}
                </div>
              ))}
            </div>
          </div>
        )}

        {Array.isArray(results.analysis.technical.resources) && results.analysis.technical.resources.length > 0 && (
          <div>
            <h3 className="text-xl font-semibold mb-3 text-[#6C63FF]">Technical Resources</h3>
            <div className="flex flex-wrap gap-2.5">
              {results.analysis.technical.resources.map((res, idx) => (
                <span key={idx} className="px-3 py-2 rounded-lg bg-[#6c63ff]/10 text-[#6C63FF] text-sm font-medium">
                  {res}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
      )}

      {/* Non-Technical Upskilling Plan & Resources */}
      {isNonTechTrack && results?.analysis?.nonTechnical && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">
          📚 Upskilling Plan & Resources
        </h2>
        {Array.isArray(results.analysis.nonTechnical.roadmap) && results.analysis.nonTechnical.roadmap.length > 0 && (
          <div className="mb-6">
            <h3 className="text-xl font-semibold mb-3 text-[#2ECC71]">Upskilling Plan</h3>
            <div className="space-y-2.5">
              {results.analysis.nonTechnical.roadmap.map((step, idx) => (
                <div key={idx} className="flex items-start">
                  <div className="flex-shrink-0 w-7 h-7 rounded-full flex items-center justify-center mr-3 bg-[#2ECC71] text-white text-sm font-bold">
                    {idx + 1}
                  </div>
                  <div className="p-3 rounded-lg bg-[#2ecc71]/10 flex-1 text-[#1A1A1E] text-sm">
                    {step}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
        {Array.isArray(results.analysis.nonTechnical.resources) && results.analysis.nonTechnical.resources.length > 0 && (
          <div>
            <h3 className="text-xl font-semibold mb-3 text-[#2ECC71]">Recommended Resources</h3>
            <div className="flex flex-wrap gap-2.5">
              {results.analysis.nonTechnical.resources.map((res, idx) => (
                <span key={idx} className="px-3 py-2 rounded-lg bg-[#2ecc71]/10 text-[#27ae60] text-sm font-medium">
                  {res}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
      )}

      {/* Action Buttons */}
      <div className="text-center">

        <button
          onClick={handleGetStarted}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white mr-4 mb-4"
        >
          Start New Assessment
        </button>

        <button
          onClick={() => navigate('/final-result')}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#2ECC71] to-[#27ae60] text-white mr-4 mb-4"
        >
          View Results Summary
        </button>

        <button
          onClick={() => navigate('/chatbot')}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#8E44AD] to-[#9B59B6] text-white mr-4 mb-4"
        >
          Career Guidance Chatbot
        </button>

      </div>

    </div>
  );
};

export default RealTimeDashboard;