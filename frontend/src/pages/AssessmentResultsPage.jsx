import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import apiService from '../services/api';
import realtimeService from '../services/realtimeService';

const AssessmentResultsPage = () => {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const assessmentId = localStorage.getItem('assessmentId');
  const jobRoleRaw = localStorage.getItem('selectedJobRole');
  // Parse jobRole in case it's stored as an object
  let jobRole = jobRoleRaw || 'Unknown Role';
  try {
    const parsedJobRole = JSON.parse(jobRoleRaw);
    if (parsedJobRole && typeof parsedJobRole === 'object') {
      jobRole = parsedJobRole.job_role_name || parsedJobRole.jobRoleName || parsedJobRole.name || 'Unknown Role';
    }
  } catch (e) {
    // If it's not JSON, use as is
    jobRole = jobRoleRaw || 'Unknown Role';
  }
  const track = localStorage.getItem('track') || 'both';
  const selectedSkills = JSON.parse(localStorage.getItem('selectedSkills') || '[]');

  useEffect(() => {
    const fetchResults = async () => {
      try {
        if (!assessmentId) {
          throw new Error('No assessment ID found');
        }

        const data = await apiService.getResults(assessmentId);
        setResults(data);
        setLoading(false);
      } catch (err) {
        setError('Failed to load results: ' + err.message);
        setLoading(false);
      }
    };

    fetchResults();

    // Set up real-time updates
    if (assessmentId) {
      realtimeService.setAssessmentId(assessmentId);

      const handleRealtimeUpdate = (data) => {
        if (data) {
          setResults(data);
          setLoading(false);
        }
      };

      realtimeService.addListener(handleRealtimeUpdate);
      realtimeService.startPolling(5000); // Update every 5 seconds

      // Cleanup
      return () => {
        realtimeService.removeListener(handleRealtimeUpdate);
        realtimeService.stopPolling();
      };
    }
  }, [assessmentId]);

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (score) => {
    if (score >= 80) return 'bg-green-100';
    if (score >= 60) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  const getFitLevel = (matchPercentage) => {
    if (matchPercentage >= 80) return 'High';
    if (matchPercentage >= 60) return 'Medium';
    return 'Low';
  };

  // Calculate statistics for each difficulty level
  const getLevelStats = (level) => {
    if (!results || !results.questions) {
      return { accuracy: 0, correct: 0, total: 0 };
    }

    const levelQuestions = results.questions.filter(q => q.level === level);
    const total = levelQuestions.length;
    const correct = levelQuestions.filter(q => q.isCorrect).length;
    const accuracy = total > 0 ? Math.round((correct / total) * 100) : 0;

    return { accuracy, correct, total };
  };

  // Calculate overall score based on correct answers
  const calculateOverallScore = () => {
    if (!results || !results.questions) {
      return 0;
    }

    const totalQuestions = results.questions.length;
    const correctAnswers = results.questions.filter(q => q.isCorrect).length;

    if (totalQuestions === 0) {
      return 0;
    }

    return Math.round((correctAnswers / totalQuestions) * 100);
  };

  if (loading) return <Loader message="Loading your assessment results..." />;
  if (error) return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="error text-red-500 p-4 bg-red-900/40 rounded-lg border border-red-700/50">{error}</div>
      <button
        onClick={() => navigate('/category')}
        className="mt-4 px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
      >
        Start New Assessment
      </button>
    </div>
  );

  // Determine which sections to show based on track
  const showTechnical = track === 'technical' || track === 'both';
  const showNonTechnical = track === 'nonTechnical' || track === 'both';

  // Calculate the real overall score
  const overallScore = calculateOverallScore();

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 text-[#1A1A1E]">Assessment Results</h1>
        <p className="text-xl text-[#5E5E61]">
          Detailed analysis of your assessment for: <span className="font-semibold">{jobRole}</span>
        </p>
      </div>

      {/* Overall Performance Section */}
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
          Updated in real-time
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

      {/* My Answers Section */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">📝 My Answers</h2>
        <p className="mb-6 text-[#5E5E61]">
          Review your answers and see detailed feedback for each question.
        </p>

        {results.questions && results.questions.length > 0 ? (
          <div className="space-y-6">
            {['easy', 'medium', 'advanced'].map(level => {
              const levelQuestions = results.questions.filter(q => q.level === level);
              return levelQuestions.length > 0 ? (
                <div key={level} className="border rounded-lg p-4">
                  <h3 className="text-xl font-semibold mb-4 capitalize text-[#6C63FF]">{level} Level Questions</h3>
                  <div className="space-y-6">
                    {levelQuestions.map((question, idx) => {
                      // Find if this question was answered
                      const answeredQuestion = results.questions.find(q => q.id === question.id);

                      return (
                        <div key={question.id} className="border-b pb-4 last:border-b-0">
                          <div className="flex justify-between items-start mb-2">
                            <h4 className="font-medium text-[#1A1A1E]">Q{idx + 1}: {question.question}</h4>
                            <span className={`px-2 py-1 rounded text-xs ${
                              answeredQuestion && answeredQuestion.isCorrect ? 'bg-green-100 text-green-800' :
                              answeredQuestion && answeredQuestion.isAnswered ? 'bg-red-100 text-red-800' : 'bg-gray-100 text-gray-800'
                            }`}>
                              {answeredQuestion && answeredQuestion.isAnswered ?
                                (answeredQuestion.isCorrect ? 'Correct' : 'Incorrect') : 'Not Answered'}
                            </span>
                          </div>
                          <div className="mt-2">
                            <p className="text-sm font-medium text-[#5E5E61]">Your Answer:</p>
                            <p className={`mt-1 p-3 rounded-lg font-mono text-sm ${
                              answeredQuestion && answeredQuestion.isAnswered ? 'bg-gray-50' : 'bg-red-50 border border-red-200'
                            }`}>
                              {answeredQuestion && answeredQuestion.isAnswered ? answeredQuestion.userAnswer : 'No answer provided'}
                            </p>
                          </div>
                          {answeredQuestion && answeredQuestion.correct_answer && (
                            <div className="mt-2">
                              <p className="text-sm font-medium text-green-700">Correct Answer:</p>
                              <p className="mt-1 p-2.5 bg-green-50 text-green-900 rounded-lg text-sm">{answeredQuestion.correct_answer}</p>
                            </div>
                          )}
                          {answeredQuestion && answeredQuestion.explanation && (
                            <div className="mt-2">
                              <p className="text-sm font-medium text-blue-800">Explanation:</p>
                              <p className="mt-1 p-2.5 bg-blue-50 text-[#1A1A1E] rounded-lg text-sm">{answeredQuestion.explanation}</p>
                            </div>
                          )}
                          {answeredQuestion && answeredQuestion.analysis && answeredQuestion.isAnswered && (
                            <div className="mt-3">
                              <p className="text-sm font-medium text-[#5E5E61]">Feedback:</p>
                              <p className="mt-1 p-3 bg-gray-100 rounded-lg text-sm">{answeredQuestion.analysis.feedback}</p>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              ) : null;
            })}
          </div>
        ) : (
          <p className="text-[#5E5E61]">No questions available to display.</p>
        )}
      </div>

      {/* Technical Track */}
      {showTechnical && results?.analysis?.technical && (
        <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
          <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">💻 Technical Track</h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
            <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
              <h4 className="font-semibold mb-3 text-[#2ECC71]">Technical Strengths</h4>
              {results.analysis.technical.strengths?.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {results.analysis.technical.strengths.map((strength, idx) => (
                    <span key={`t-str-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#2ecc71]/10 text-[#2ECC71]">{strength}</span>
                  ))}
                </div>
              ) : (
                <p className="text-[#5E5E61]">Complete more technical questions to highlight strengths.</p>
              )}
            </div>
            <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
              <h4 className="font-semibold mb-3 text-[#E74C3C]">Areas for Improvement</h4>
              {results.analysis.technical.weaknesses?.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {results.analysis.technical.weaknesses.map((weakness, idx) => (
                    <span key={`t-weak-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#e74c3c]/10 text-[#E74C3C]">{weakness}</span>
                  ))}
                </div>
              ) : (
                <p className="text-[#5E5E61]">No technical weaknesses flagged.</p>
              )}
            </div>
          </div>

          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">🛠️ Technical Projects</h3>
            {results.analysis.technical.projects?.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {results.analysis.technical.projects.map((project, idx) => (
                  <div key={`t-proj-${idx}`} className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                    <h4 className="font-semibold text-[#1A1A1E]">{project}</h4>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No technical projects recommended.</p>
            )}
          </div>

          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">🚀 Technical Upskilling Plan</h3>
            {results.analysis.technical.roadmap?.length > 0 ? (
              <div className="space-y-3">
                {results.analysis.technical.roadmap.map((step, idx) => (
                  <div key={`t-road-${idx}`} className="flex items-start">
                    <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mr-3 bg-[#6C63FF] text-white">{idx + 1}</div>
                    <div className="p-3 rounded-lg bg-[#6c63ff]/10 flex-1">
                      <p className="text-[#1A1A1E]">{step}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No upskilling roadmap available.</p>
            )}
          </div>

          <div>
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">📚 Technical Resources</h3>
            {results.analysis.technical.resources?.length > 0 ? (
              <div className="flex flex-wrap gap-3">
                {results.analysis.technical.resources.map((resource, idx) => (
                  <span key={`t-res-${idx}`} className="px-4 py-2 rounded-lg bg-[#6c63ff]/10 text-[#6C63FF]">{resource}</span>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No resources recommended.</p>
            )}
          </div>
        </div>
      )}

      {/* Non-Technical Track */}
      {showNonTechnical && (
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">🧠 Non-Technical Track</h2>

        {/* Soft-Skills Performance */}
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">⭐ Soft-Skills Performance</h3>

          {/* Show strengths only if score > 50% */}
          {overallScore > 50 && (
            <div className="mb-6">
              <h4 className="font-semibold mb-3 text-[#2ECC71]">Strengths</h4>
              {results.analysis.nonTechnical && results.analysis.nonTechnical.strengths && results.analysis.nonTechnical.strengths.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {results.analysis.nonTechnical.strengths.map((strength, idx) => (
                    <span key={`strength-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#2ecc71]/10 text-[#2ECC71]">
                      {strength}
                    </span>
                  ))}
                </div>
              ) : (
                <p className="text-[#5E5E61]">No strengths identified based on your current score.</p>
              )}
            </div>
          )}

          {/* Show weaknesses if score < 50% or always if needed */}
          <div>
            <h4 className="font-semibold mb-3 text-[#E74C3C]">
              {overallScore < 50 ? 'Areas for Improvement' : 'Areas for Improvement'}
            </h4>
            {results.analysis.nonTechnical && results.analysis.nonTechnical.weaknesses && results.analysis.nonTechnical.weaknesses.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {results.analysis.nonTechnical.weaknesses.map((weakness, idx) => (
                  <span key={`weakness-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#e74c3c]/10 text-[#E74C3C]">
                    {weakness}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No areas identified yet.</p>
            )}
          </div>
        </div>

        {/* Non-Technical Projects */}
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">📁 Non-Technical Projects</h3>
          {results.analysis.nonTechnical && results.analysis.nonTechnical.projects && results.analysis.nonTechnical.projects.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {results.analysis.nonTechnical.projects.map((project, idx) => (
                <div key={`project-${idx}`} className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                  <h4 className="font-semibold text-[#1A1A1E]">{project}</h4>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-[#5E5E61]">No recommended non-technical projects based on current score.</p>
          )}
        </div>

        {/* Non-Technical Upskilling Plan */}
        <div className="mb-8">
          <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">🚀 Non-Technical Upskilling Plan</h3>
          {results.analysis.nonTechnical && results.analysis.nonTechnical.roadmap && results.analysis.nonTechnical.roadmap.length > 0 ? (
            <div className="space-y-3">
              {results.analysis.nonTechnical.roadmap.map((step, idx) => (
                <div key={`roadmap-${idx}`} className="flex items-start">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center mr-3 bg-[#6C63FF] text-white">
                    {idx + 1}
                  </div>
                  <div className="p-3 rounded-lg bg-[#6c63ff]/10">
                    <p className="text-[#1A1A1E]">{step}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-[#5E5E61]">No upskilling roadmap available.</p>
          )}
        </div>

        {/* Non-Technical Resources */}
        <div>
          <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">📚 Non-Technical Resources</h3>
          {results.analysis.nonTechnical && results.analysis.nonTechnical.resources && results.analysis.nonTechnical.resources.length > 0 ? (
            <div className="flex flex-wrap gap-3">
              {results.analysis.nonTechnical.resources.map((resource, idx) => (
                <span key={`resource-${idx}`} className="px-4 py-2 rounded-lg bg-[#6c63ff]/10 text-[#6C63FF]">
                  {resource}
                </span>
              ))}
            </div>
          ) : (
            <p className="text-[#5E5E61]">No recommended resources.</p>
          )}
        </div>
      </div>
      )}

      {/* Career Recommendations - Score Based */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">💼 Score-Based Career Recommendations</h2>
        <p className="mb-6 text-[#5E5E61]">
          Based on your score, here are suggested career paths along with development focus areas.
        </p>

        {results.career && results.career.recommendedRoles && results.career.recommendedRoles.length > 0 ? (
          <div>
            {/* Career Recommendations Table */}
            <div className="overflow-x-auto mb-8">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Role</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Match</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Fit Level</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {results.career.recommendedRoles.map((role, idx) => (
                    <tr key={`role-${idx}`}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{role.name}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{role.matchPercentage}%</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <span className={`px-2 py-1 rounded-full text-xs ${
                          role.matchPercentage >= 80 ? 'bg-green-100 text-green-800' :
                          role.matchPercentage >= 60 ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {getFitLevel(role.matchPercentage)}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Development Areas */}
            <div>
              <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Development Areas Required to Qualify</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                  <h4 className="font-semibold mb-2 text-[#1A1A1E]">Communication Skills</h4>
                  <p className="text-sm text-[#5E5E61]">Focus on improving presentation and interpersonal communication abilities.</p>
                </div>
                <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                  <h4 className="font-semibold mb-2 text-[#1A1A1E]">Leadership Development</h4>
                  <p className="text-sm text-[#5E5E61]">Enhance team management and decision-making capabilities.</p>
                </div>
                <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                  <h4 className="font-semibold mb-2 text-[#1A1A1E]">Strategic Thinking</h4>
                  <p className="text-sm text-[#5E5E61]">Develop skills in planning, analysis, and long-term vision creation.</p>
                </div>
                <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                  <h4 className="font-semibold mb-2 text-[#1A1A1E]">Problem Solving</h4>
                  <p className="text-sm text-[#5E5E61]">Strengthen analytical and creative problem-solving techniques.</p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <p className="text-[#5E5E61]">No career recommendations available at this time.</p>
        )}
      </div>

      {/* Skills-Based Career Recommendations */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">🎯 Skills-Based Career Recommendations</h2>
        <p className="mb-6 text-[#5E5E61]">
          Based on your selected skills ({selectedSkills.join(', ')}), here are career paths that match your expertise.
        </p>

        {/* Skills-Based Job Recommendations Table */}
        <div className="overflow-x-auto mb-8">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Job Role</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Skills Matched</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Career Level</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {(results.career && results.career.skillsBasedRecommendations && results.career.skillsBasedRecommendations.length > 0) ? (
                results.career.skillsBasedRecommendations.map((rec, idx) => (
                  <tr key={`skills-rec-${idx}`}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{rec.jobRole}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{rec.skillsMatched.join(', ')}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{rec.careerLevel}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="3" className="px-6 py-4 text-center text-sm text-gray-500">
                    No skills-based recommendations available
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Skills Development Recommendations */}
        <div>
          <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Skills-Based Development Recommendations</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
              <h4 className="font-semibold mb-2 text-[#1A1A1E]">Upskill Path</h4>
              <p className="text-sm text-[#5E5E61]">Based on your selected skills, consider advancing to more specialized roles in your domain.</p>
            </div>
            <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
              <h4 className="font-semibold mb-2 text-[#1A1A1E]">Certification Path</h4>
              <p className="text-sm text-[#5E5E61]">Pursue certifications relevant to your selected skills to enhance your marketability.</p>
            </div>
            <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
              <h4 className="font-semibold mb-2 text-[#1A1A1E]">Industry Applications</h4>
              <p className="text-sm text-[#5E5E61]">Explore how your skills apply to emerging technologies and industry trends.</p>
            </div>
            <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
              <h4 className="font-semibold mb-2 text-[#1A1A1E]">Career Growth</h4>
              <p className="text-sm text-[#5E5E61]">Leverage your skills to transition into leadership or specialized technical roles.</p>
            </div>
          </div>
        </div>
      </div>

      {/* Summary of Questions Attempted */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">✅ Summary of Questions Attempted</h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Level</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Attempted</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Correct</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Accuracy</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {['easy', 'medium', 'advanced'].map(level => {
                const stats = getLevelStats(level);
                return (
                  <tr key={level}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 capitalize">{level}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{stats.total}</td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{stats.correct}</td>
                    <td className={`px-6 py-4 whitespace-nowrap text-sm ${getScoreColor(stats.accuracy)}`}>{stats.accuracy}%</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="text-center">
        <button
          onClick={() => navigate('/category')}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white mr-4 mb-4"
        >
          ✅ Start New Assessment
        </button>
        <button
          onClick={() => window.print()}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#F39C12] to-[#F1C40F] text-white mb-4"
        >
          ✅ Print Results
        </button>
      </div>
    </div>
  );
};

export default AssessmentResultsPage;