
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import realtimeService from '../services/realtimeService';
import DashboardChart from '../components/DashboardChart';
import CareerCoachDashboardChatbot from '../components/CareerCoachDashboardChatbot';

const RealTimeDashboard = () => {
  const navigate = useNavigate();
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [updateTrigger, setUpdateTrigger] = useState(0);
  const [activeTab, setActiveTab] = useState('home');
  const [recommendations, setRecommendations] = useState([]);

  // Calculate overall score
  const overallScore = results?.score || 0;

  // CSS styles for animations
  const styles = `
    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse-once {
      0% { opacity: 1; }
      50% { opacity: 0.5; }
      100% { opacity: 1; }
    }
    .animate-fadeIn {
      animation: fadeIn 0.5s ease-out;
    }
    .animate-pulse-once {
      animation: pulse-once 0.5s ease-in-out;
    }
  `;

  // Get score color based on value
  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  // Get level statistics
  const getLevelStats = (level) => {
    if (!results?.questions) return { accuracy: 0, correct: 0, total: 0 };

    const levelQuestions = results.questions.filter(q => q?.level === level);
    const correct = levelQuestions.filter(q => q?.isCorrect).length;
    const total = levelQuestions.length;
    const accuracy = total > 0 ? Math.round((correct / total) * 100) : 0;

    return { accuracy, correct, total };
  };

  // Handle get started button
  const handleGetStarted = () => {
    navigate('/category');
  };

  // Handle refresh
  const handleRefresh = () => {
    setUpdateTrigger(prev => prev + 1);
    fetchResults();
  };

  // Fetch results from service
  const fetchResults = async () => {
    try {
      setLoading(true);
      const data = await realtimeService.getCurrentResults();
      setResults(data);

      // Generate recommendations based on results
      if (data) {
        generateRecommendations(data);
      }
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error('Error fetching results:', err);
    } finally {
      setLoading(false);
    }
  };

  // Generate recommendations based on results
  const generateRecommendations = (data) => {
    const recs = [];

    if (data.score >= 80) {
      recs.push({
        role: 'Senior Developer',
        description: 'Strong technical skills with leadership potential',
        skills: ['Technical Leadership', 'System Design', 'Mentoring'],
        growthPotential: 90
      });
    }

    if (data.score >= 70) {
      recs.push({
        role: 'Full Stack Developer',
        description: 'Versatile developer with both frontend and backend skills',
        skills: ['React', 'Node.js', 'Database Design'],
        growthPotential: 85
      });
    }

    recs.push({
      role: 'Software Engineer',
      description: 'Solid foundation in software development principles',
      skills: ['Problem Solving', 'Algorithms', 'Software Design'],
      growthPotential: 75
    });

    setRecommendations(recs);
  };

  // Set up real-time updates
  useEffect(() => {
    fetchResults();

    // Set up polling for real-time updates
    const interval = setInterval(() => {
      fetchResults();
    }, 10000); // Update every 10 seconds

    return () => clearInterval(interval);
  }, []);

  // Home tab content
  const renderHome = () => (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 text-[#1A1A1E]">Real-Time Assessment Dashboard</h1>
        <p className="text-xl text-[#5E5E61]">
          Track your progress as you complete the assessment
        </p>
      </div>

      {/* Real-Time Performance Section */}
      <div className="rounded-lg p-8 mb-8 text-center bg-white border border-[#E2E2E6] shadow-lg">
        <h2 className="text-2xl font-bold mb-4 text-[#1A1A1E]">📊 Overall Performance</h2>
        <div className={`text-6xl font-bold mb-2 ${getScoreColor(overallScore)}`}>
          {overallScore}%
        </div>
        <div className="text-lg text-[#5E5E61]">
          {overallScore >= 80 ? 'Excellent' :
           overallScore >= 60 ? 'Good' : 'Needs Improvement'}
        </div>
        <div className="w-full bg-gray-200 rounded-full h-4 mt-6">
          <div
            className="h-4 rounded-full"
            style={{
              width: `${overallScore}%`,
              background: overallScore >= 80 ? '#10B981' :
                          overallScore >= 60 ? '#F59E0B' : '#EF4444'
            }}
          ></div>
        </div>
        <div className="mt-4 text-sm text-[#5E5E61]">
          Updated in real-time • Last updated: {new Date().toLocaleTimeString()}
        </div>
      </div>

      {/* Difficulty-Level Breakdown */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">📈 Difficulty-Level Breakdown</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Level</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Accuracy</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Correct / Attempted</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {['easy', 'medium', 'advanced'].map(level => {
                const stats = getLevelStats(level);
                return (
                  <tr key={level}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 capitalize">{level}</td>
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${getScoreColor(stats.accuracy)}`}>{stats.accuracy}%</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{stats.correct} / {stats.total} Correct</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Progress Summary */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">✅ Progress Summary</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
            <div className="text-3xl font-bold text-[#6C63FF]">
              {results?.questions?.length || 0}
            </div>
            <div className="text-[#5E5E61]">Total Questions</div>
          </div>
          <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
            <div className="text-3xl font-bold text-[#2ECC71]">
              {results?.questions?.filter(q => q?.isCorrect).length || 0}
            </div>
            <div className="text-[#5E5E61]">Correct Answers</div>
          </div>
          <div className="p-6 rounded-lg border bg-white border-[#E2E2E6] text-center">
            <div className="text-3xl font-bold text-[#F39C12]">
              {results?.questions?.filter(q => q?.userAnswer).length || 0}
            </div>
            <div className="text-[#5E5E61]">Questions Attempted</div>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="text-center">
        <button
          onClick={handleGetStarted}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white mr-4 mb-4"
        >
          Start New Assessment
        </button>
        <button
          onClick={() => navigate('/assessment-results')}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#2ECC71] to-[#27ae60] text-white mr-4 mb-4"
        >
          View Detailed Results
        </button>
      </div>
    </div>
  );

  // Results tab content
  const renderResults = () => {
    if (loading && !results) return <Loader message="Loading dashboard..." />;
    if (error) return <div className="error text-red-500 p-4">{error}</div>;
    if (!results) return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold mb-4 text-[#1A1A1E]">No Assessment Results Yet</h2>
        <p className="mb-6 text-[#5E5E61]">Complete an assessment to see your personalized results and recommendations here.</p>
        <button
          onClick={handleGetStarted}
          className="px-6 py-3 rounded-lg font-semibold transition bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
        >
          Start an Assessment to See Results
        </button>
      </div>
    );

    // Calculate time spent
    const timeTracking = results.timeTracking || {};
    const totalTime = Object.values(timeTracking).reduce((total, level) => {
      return total + (level?.duration || 0);
    }, 0);
    const totalTimeMinutes = Math.round(totalTime / 60);

    // Group questions by level
    const questionsByLevel = {
      easy: [],
      medium: [],
      advanced: []
    };

    if (results.questions && Array.isArray(results.questions)) {
      results.questions.forEach(question => {
        if (question && question.level && questionsByLevel[question.level]) {
          questionsByLevel[question.level].push(question);
        }
      });
    }

    return (
      <div className="max-w-6xl mx-auto animate-fadeIn p-6">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-center text-[#1A1A1E]">Assessment Results Dashboard</h1>
          <div className="flex items-center space-x-4">
            <div className="text-sm flex items-center text-[#5E5E61]">
              <span className="flex h-3 w-3 mr-2">
                <span className="animate-ping absolute h-3 w-3 rounded-full bg-green-400 opacity-75"></span>
                <span className="relative h-3 w-3 rounded-full bg-green-500"></span>
              </span>
              Live updates enabled • Last updated: {new Date().toLocaleTimeString()}
              {updateTrigger > 0 && (
                <span className="ml-2 px-2 py-1 rounded-full text-xs bg-green-100 text-green-800 animate-pulse-once">
                  Updated
                </span>
              )}
            </div>
            <button
              onClick={handleRefresh}
              className="px-3 py-1 rounded-lg text-sm font-semibold bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
            >
              Refresh
            </button>
          </div>
        </div>

        {/* Overall Performance Summary */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-8">
          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h2 className="text-xl font-semibold mb-4 text-[#6C63FF]">Overall Score</h2>
            <div className={`text-4xl font-bold text-center ${getScoreColor(results.score || 0)}`}>
              {(results.score || 0)}%
            </div>
            <div className="text-center text-sm mt-2 text-[#5E5E61]">
              Updated in real-time
            </div>
          </div>

          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h2 className="text-xl font-semibold mb-4 text-[#2ECC71]">Progress</h2>
            <div className="text-2xl font-bold text-center text-[#2ECC71]">
              {results.answeredQuestions || 0} / {results.totalQuestions || 0}
            </div>
            <div className="text-center text-sm mt-2 text-[#5E5E61]">
              Questions answered
            </div>
          </div>

          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h2 className="text-xl font-semibold mb-4 text-[#F39C12]">Correct Answers</h2>
            <div className="text-2xl font-bold text-center text-[#F39C12]">
              {results.correctAnswers || 0}
            </div>
            <div className="text-center text-sm mt-2 text-[#5E5E61]">
              Out of {results.totalQuestions || 0}
            </div>
          </div>

          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h2 className="text-xl font-semibold mb-4 text-[#9B59B6]">Time Spent</h2>
            <div className="text-2xl font-bold text-center text-[#9B59B6]">
              {totalTimeMinutes} min
            </div>
            <div className="text-center text-sm mt-2 text-[#5E5E61]">
              Total assessment time
            </div>
          </div>
        </div>

        {/* Performance by Level */}
        <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
          <h2 className="text-2xl font-semibold mb-6 text-[#6C63FF]">Performance by Difficulty Level</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {['easy', 'medium', 'advanced'].map(level => {
              const levelQuestions = questionsByLevel[level] || [];
              const correctCount = levelQuestions.filter(q => q && q.isCorrect).length;
              const totalCount = levelQuestions.length;
              const percentage = totalCount > 0 ? Math.round((correctCount / totalCount) * 100) : 0;

              return (
                <div key={level} className="p-4 rounded-lg border border-[#E2E2E6] bg-white">
                  <h3 className="font-semibold text-lg mb-2 capitalize text-[#1A1A1E]">{level} Level</h3>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-[#5E5E61]">Accuracy</span>
                    <span className={`font-bold ${getScoreColor(percentage)}`}>{percentage}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2 mb-2">
                    <div
                      className="h-2 rounded-full"
                      style={{
                        width: `${percentage}%`,
                        background: level === 'easy' ? '#10B981' : level === 'medium' ? '#F59E0B' : '#EF4444'
                      }}
                    ></div>
                  </div>
                  <div className="text-sm text-[#5E5E61]">
                    {correctCount} / {totalCount} questions correct
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Additional sections for skill proficiency, strengths, etc. can be added here */}

        {/* Action Buttons */}
        <div className="text-center mt-8">
          <button
            onClick={handleGetStarted}
            className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white mr-4 mb-4"
          >
            Start New Assessment
          </button>
          <button
            onClick={() => navigate('/assessment-results')}
            className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#2ECC71] to-[#27ae60] text-white mr-4 mb-4"
          >
            View Detailed Results
          </button>
        </div>
      </div>
    );
  };

  // Answers tab content
  const renderAnswers = () => {
    if (loading && !results) return <Loader message="Loading your answers..." />;
    if (error) return <div className="error text-red-500 p-4">{error}</div>;
    if (!results || !results.questions || !Array.isArray(results.questions)) return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold mb-4 text-[#1A1A1E]">No Answers Yet</h2>
        <p className="mb-6 text-[#5E5E61]">Complete an assessment to see your answers here.</p>
        <button
          onClick={handleGetStarted}
          className="px-6 py-3 rounded-lg font-semibold transition bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
        >
          Start an Assessment
        </button>
      </div>
    );

    return (
      <div className="max-w-6xl mx-auto p-6">
        <h1 className="text-3xl font-bold mb-8 text-center text-[#1A1A1E]">My Answers</h1>

        {/* Summary Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h3 className="text-lg font-semibold mb-3 text-[#6C63FF]">Answered Questions</h3>
            <div className="text-3xl font-bold text-[#6C63FF]">
              {results.answeredQuestions || 0} / {results.totalQuestions || 0}
            </div>
          </div>

          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h3 className="text-lg font-semibold mb-3 text-[#2ECC71]">Correct Answers</h3>
            <div className="text-3xl font-bold text-[#2ECC71]">
              {results.correctAnswers || 0}
            </div>
          </div>

          <div className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
            <h3 className="text-lg font-semibold mb-3 text-[#F39C12]">Overall Score</h3>
            <div className={`text-3xl font-bold ${getScoreColor(results.score || 0)}`}>
              {(results.score || 0)}%
            </div>
          </div>
        </div>

        {/* Questions List */}
        <div className="space-y-6">
          {results.questions.map((question, index) => {
            const hasAnswer = question.isAnswered && question.userAnswer && question.userAnswer.trim();
            return (
              <div key={question.id || index} className={`border rounded-lg p-4 ${!hasAnswer ? 'border-orange-300 bg-orange-50' : 'bg-white border-[#E2E2E6]'}`}>
                <div className="flex justify-between items-start mb-3">
                  <h3 className="font-semibold text-[#1A1A1E]">
                    Question {index + 1}: {question.question || 'Unknown Question'}
                  </h3>
                  <div className="flex gap-2">
                    {!hasAnswer && (
                      <span className="px-2 py-1 rounded text-xs font-semibold bg-orange-100 text-orange-800">
                        Unanswered
                      </span>
                    )}
                    {hasAnswer && (
                      <span className={`px-2 py-1 rounded text-xs font-semibold ${question.isCorrect ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {question.isCorrect ? 'Correct' : 'Needs Improvement'}
                      </span>
                    )}
                  </div>
                </div>

                <div className="mb-3">
                  <p className="text-sm font-medium mb-1 text-[#5E5E61]">Your Answer:</p>
                  <div className={`p-3 rounded whitespace-pre-wrap ${!hasAnswer ? 'bg-orange-100 border-orange-200' : 'bg-gray-50'}`}>
                    {question.userAnswer || 'No answer provided'}
                  </div>
                </div>

                {question.analysis && (
                  <div>
                    <p className="text-sm font-medium mb-1 text-[#5E5E61]">Feedback:</p>
                    <div className="p-3 rounded bg-blue-50 text-sm">
                      {question.analysis.feedback || 'No feedback available'}
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  // Recommendations tab content
  const renderRecommendations = () => (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-8 text-center text-[#1A1A1E]">Career Recommendations</h1>

      {recommendations && recommendations.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {recommendations.map((rec, index) => (
            <div key={index} className="rounded-lg p-6 bg-white border border-[#E2E2E6]">
              <h2 className="text-xl font-bold mb-3 text-[#6C63FF]">{rec.role || 'Unknown Role'}</h2>
              <p className="mb-4 text-[#5E5E61]">{rec.description || 'No description available'}</p>

              {rec.skills && rec.skills.length > 0 && (
                <div className="mb-4">
                  <h3 className="font-semibold mb-2 text-[#1A1A1E]">Required Skills:</h3>
                  <div className="flex flex-wrap gap-2">
                    {rec.skills.map((skill, skillIndex) => (
                      <span key={skillIndex} className="px-3 py-1 rounded-full text-sm bg-[rgba(108,99,255,0.1)] text-[#6C63FF]">
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <button
                className="w-full py-2 px-4 rounded-lg font-semibold transition bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
                onClick={() => navigate('/category')}
              >
                Pursue This Career Path
              </button>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12 rounded-lg bg-white border border-[#E2E2E6]">
          <h2 className="text-2xl font-bold mb-4 text-[#1A1A1E]">No Recommendations Available</h2>
          <p className="mb-6 text-[#5E5E61]">Complete an assessment to receive personalized career recommendations.</p>
          <button
            className="px-6 py-3 rounded-lg font-semibold transition bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
            onClick={() => navigate('/category')}
          >
            Start an Assessment
          </button>
        </div>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Add CSS animations */}
      <style>{styles}</style>

      {/* Navigation Tabs */}
      <div className="border-b border-[#E2E2E6] bg-white">
        <div className="max-w-6xl mx-auto flex">
          <button
            className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'home'
                ? 'border-purple-500 text-purple-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
            onClick={() => setActiveTab('home')}
          >
            Home
          </button>
          <button
            className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'results'
                ? 'border-purple-500 text-purple-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
            onClick={() => setActiveTab('results')}
          >
            Results
          </button>
          <button
            className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'answers'
                ? 'border-purple-500 text-purple-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
            onClick={() => setActiveTab('answers')}
          >
            My Answers
          </button>
          <button
            className={`px-6 py-4 font-medium text-sm border-b-2 transition-colors ${
              activeTab === 'recommendations'
                ? 'border-purple-500 text-purple-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
            onClick={() => setActiveTab('recommendations')}
          >
            Recommendations
          </button>
        </div>
      </div>

      {/* Tab Content */}
      <div className="py-8">
        {activeTab === 'home' && renderHome()}
        {activeTab === 'results' && renderResults()}
        {activeTab === 'answers' && renderAnswers()}
        {activeTab === 'recommendations' && renderRecommendations()}
      </div>

      {/* Career Coach Chatbot with Assessment Results */}
      <CareerCoachDashboardChatbot assessmentResults={results} />
    </div>
  );
};

export default RealTimeDashboard;