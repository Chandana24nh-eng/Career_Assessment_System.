import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import apiService from '../services/api';

const FinalResultsPage = () => {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showAnswers, setShowAnswers] = useState(false);
  const [answerFilter, setAnswerFilter] = useState('all'); // 'all', 'correct', 'incorrect', 'unanswered'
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

  if (loading) return <Loader message="Loading your final assessment results..." />;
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

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4 text-[#1A1A1E]">Assessment Results</h1>
        <p className="text-xl text-[#5E5E61]">
          Detailed analysis of your assessment for {jobRole || 'Selected Role'}
        </p>
      </div>

      {/* Overall Summary Section */}
      <div className="rounded-lg p-8 mb-8 text-center bg-white border border-[#E2E2E6] shadow-lg">
        <h2 className="text-2xl font-bold mb-4 text-[#1A1A1E]">Overall Performance</h2>
        <div className={`text-6xl font-bold mb-2 ${getScoreColor(results.overallScore || 0)}`}>
          {Math.round(results.overallScore || 0)}%
        </div>
        <div className="text-lg text-[#5E5E61]">
          {(results.overallScore || 0) >= 80 ? 'Excellent' : (results.overallScore || 0) >= 60 ? 'Good' : 'Needs Improvement'}
        </div>
        <div className="w-full bg-gray-200 rounded-full h-4 mt-6">
          <div
            className="h-4 rounded-full"
            style={{
              width: `${results.overallScore || 0}%`,
              background: (results.overallScore || 0) >= 80 ? '#10B981' : (results.overallScore || 0) >= 60 ? '#F59E0B' : '#EF4444'
            }}
          ></div>
        </div>

        {/* Difficulty Level Breakdown */}
        <div className="mt-8">
          <h3 className="text-xl font-bold mb-4 text-[#1A1A1E]">Difficulty Level Breakdown</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {['easy', 'medium', 'advanced'].map(level => (
              <div key={level} className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                <h4 className="font-semibold mb-2 capitalize text-[#6C63FF]">{level}</h4>
                <div className="text-2xl font-bold text-[#1A1A1E]">
                  {(results.sections && results.sections[level] && results.sections[level].accuracy !== undefined) ? `${results.sections[level].accuracy}%` : 'N/A'}
                </div>
                <div className="text-sm text-[#5E5E61]">
                  {(results.sections && results.sections[level]) ?
                    `${results.sections[level].correct || 0}/${results.sections[level].total || 0} Correct` :
                    'N/A'}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Technical Track Section */}
      {showTechnical && results && results.analysis && results.analysis.technical && (
        <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
          <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">Technical Track</h2>

          {/* Technical Skill Performance */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Technical Skill Performance</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                <h4 className="font-semibold mb-3 text-[#2ECC71]">Strengths</h4>
                {results.analysis.technical && results.analysis.technical.strengths && Array.isArray(results.analysis.technical.strengths) && results.analysis.technical.strengths.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {results.analysis.technical.strengths.map((strength, idx) => (
                      <span key={`tech-strength-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#2ecc71]/10 text-[#2ECC71]">
                        {strength}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-[#5E5E61]">No specific strengths identified</p>
                )}
              </div>

              <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                <h4 className="font-semibold mb-3 text-[#E74C3C]">Areas for Improvement</h4>
                {results.analysis.technical && results.analysis.technical.weaknesses && Array.isArray(results.analysis.technical.weaknesses) && results.analysis.technical.weaknesses.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {results.analysis.technical.weaknesses.map((weakness, idx) => (
                      <span key={`tech-weakness-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#e74c3c]/10 text-[#E74C3C]">
                        {weakness}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-[#5E5E61]">No specific weaknesses identified</p>
                )}
              </div>
            </div>
          </div>

          {/* Technical Projects */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Technical Projects</h3>
            {results.analysis.technical && results.analysis.technical.projects && Array.isArray(results.analysis.technical.projects) && results.analysis.technical.projects.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {results.analysis.technical.projects.map((project, idx) => (
                  <div key={`tech-project-${idx}`} className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                    <h4 className="font-semibold text-[#1A1A1E]">{project}</h4>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No technical projects recommended</p>
            )}
          </div>

          {/* Technical Upskilling Plan */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Technical Upskilling Plan</h3>
            {results.analysis.technical && results.analysis.technical.roadmap && Array.isArray(results.analysis.technical.roadmap) && results.analysis.technical.roadmap.length > 0 ? (
              <div className="space-y-3">
                {results.analysis.technical.roadmap.map((step, idx) => (
                  <div key={`tech-roadmap-${idx}`} className="flex items-start">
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
              <p className="text-[#5E5E61]">No upskilling roadmap available</p>
            )}
          </div>

          {/* Technical Resources */}
          <div>
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Technical Resources</h3>
            {results.analysis.technical && results.analysis.technical.resources && Array.isArray(results.analysis.technical.resources) && results.analysis.technical.resources.length > 0 ? (
              <div className="flex flex-wrap gap-3">
                {results.analysis.technical.resources.map((resource, idx) => (
                  <span key={`tech-resource-${idx}`} className="px-4 py-2 rounded-lg bg-[#6c63ff]/10 text-[#6C63FF]">
                    {resource}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No resources recommended</p>
            )}
          </div>
        </div>
      )}

      {/* Non-Technical Track Section */}
      {showNonTechnical && results && results.analysis && results.analysis.nonTechnical && (
        <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
          <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">Non-Technical Track</h2>

          {/* Soft-Skills Performance */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Soft-Skills Performance</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                <h4 className="font-semibold mb-3 text-[#2ECC71]">Strengths</h4>
                {results.analysis.nonTechnical && results.analysis.nonTechnical.strengths && Array.isArray(results.analysis.nonTechnical.strengths) && results.analysis.nonTechnical.strengths.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {results.analysis.nonTechnical.strengths.map((strength, idx) => (
                      <span key={`nontech-strength-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#2ecc71]/10 text-[#2ECC71]">
                        {strength}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-[#5E5E61]">No specific strengths identified</p>
                )}
              </div>

              <div className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                <h4 className="font-semibold mb-3 text-[#E74C3C]">Areas for Improvement</h4>
                {results.analysis.nonTechnical && results.analysis.nonTechnical.weaknesses && Array.isArray(results.analysis.nonTechnical.weaknesses) && results.analysis.nonTechnical.weaknesses.length > 0 ? (
                  <div className="flex flex-wrap gap-2">
                    {results.analysis.nonTechnical.weaknesses.map((weakness, idx) => (
                      <span key={`nontech-weakness-${idx}`} className="px-3 py-1 rounded-full text-sm bg-[#e74c3c]/10 text-[#E74C3C]">
                        {weakness}
                      </span>
                    ))}
                  </div>
                ) : (
                  <p className="text-[#5E5E61]">No specific weaknesses identified</p>
                )}
              </div>
            </div>
          </div>

          {/* Non-Technical Projects */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Non-Technical Projects</h3>
            {results.analysis.nonTechnical && results.analysis.nonTechnical.projects && Array.isArray(results.analysis.nonTechnical.projects) && results.analysis.nonTechnical.projects.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {results.analysis.nonTechnical.projects.map((project, idx) => (
                  <div key={`nontech-project-${idx}`} className="p-4 rounded-lg border bg-white border-[#E2E2E6]">
                    <h4 className="font-semibold text-[#1A1A1E]">{project}</h4>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No non-technical projects recommended</p>
            )}
          </div>

          {/* Non-Technical Upskilling Plan */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Non-Technical Upskilling Plan</h3>
            {results.analysis.nonTechnical && results.analysis.nonTechnical.roadmap && Array.isArray(results.analysis.nonTechnical.roadmap) && results.analysis.nonTechnical.roadmap.length > 0 ? (
              <div className="space-y-3">
                {results.analysis.nonTechnical.roadmap.map((step, idx) => (
                  <div key={`nontech-roadmap-${idx}`} className="flex items-start">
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
              <p className="text-[#5E5E61]">No upskilling roadmap available</p>
            )}
          </div>

          {/* Non-Technical Resources */}
          <div>
            <h3 className="text-xl font-semibold mb-4 text-[#6C63FF]">Non-Technical Resources</h3>
            {results.analysis.nonTechnical && results.analysis.nonTechnical.resources && Array.isArray(results.analysis.nonTechnical.resources) && results.analysis.nonTechnical.resources.length > 0 ? (
              <div className="flex flex-wrap gap-3">
                {results.analysis.nonTechnical.resources.map((resource, idx) => (
                  <span key={`nontech-resource-${idx}`} className="px-4 py-2 rounded-lg bg-[#6c63ff]/10 text-[#6C63FF]">
                    {resource}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-[#5E5E61]">No resources recommended</p>
            )}
          </div>
        </div>
      )}

      {/* Career Recommendations Section */}
      <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6]">
        <h2 className="text-2xl font-bold mb-6 text-[#1A1A1E]">Career Recommendations</h2>
        {results.career && results.career.recommendedRoles && Array.isArray(results.career.recommendedRoles) && results.career.recommendedRoles.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {results.career.recommendedRoles.map((role, idx) => (
              <div key={`career-role-${idx}`} className="p-6 rounded-lg border bg-white border-[#E2E2E6]">
                <h3 className="text-xl font-bold mb-3 text-[#6C63FF]">{(role && role.name) ? role.name : 'Role Name'}</h3>
                <p className="mb-4 text-[#5E5E61]">{(role && role.reason) ? role.reason : 'No reason provided'}</p>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-[#5E5E61]">Match: {(role && role.matchPercentage) ? `${role.matchPercentage}%` : 'N/A'}</span>
                  <span className="px-2 py-1 rounded text-xs bg-[#2ecc71]/10 text-[#2ECC71]">
                    {(role && role.growthPotential) ? role.growthPotential : 'Growth Potential'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-[#5E5E61]">No career recommendations available</p>
        )}
      </div>

      {/* Action Buttons */}
      <div className="text-center flex flex-wrap justify-center gap-4 mb-8">
        <button
          onClick={() => setShowAnswers(prev => !prev)}
          className="px-7 py-3.5 rounded-lg font-semibold text-base transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#3498DB] to-[#2980B9] text-white"
        >
          {showAnswers ? 'Hide Answers' : 'View Answers & Explanations'}
        </button>
        <button
          onClick={() => navigate('/dashboard')}
          className="px-7 py-3.5 rounded-lg font-semibold text-base transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#2ECC71] to-[#27ae60] text-white"
        >
          Open Full Dashboard
        </button>
        <button
          onClick={() => navigate('/chatbot')}
          className="px-7 py-3.5 rounded-lg font-semibold text-base transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#8E44AD] to-[#9B59B6] text-white"
        >
          Ask Career Chatbot
        </button>
        <button
          onClick={() => navigate('/category')}
          className="px-7 py-3.5 rounded-lg font-semibold text-base transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
        >
          Start New Assessment
        </button>
        <button
          onClick={() => window.print()}
          className="px-7 py-3.5 rounded-lg font-semibold text-base transition shadow-lg transform hover:scale-105 bg-gradient-to-r from-[#F39C12] to-[#F1C40F] text-white"
        >
          Print Results
        </button>
      </div>

      {/* Inline View Answers Section */}
      {showAnswers && results && Array.isArray(results.questions) && (
        <div className="rounded-lg p-6 mb-8 bg-white border border-[#E2E2E6] shadow-md">
          <div className="flex flex-wrap justify-between items-center gap-4 mb-6">
            <div>
              <h2 className="text-2xl font-bold text-[#1A1A1E]">Question & Answer Review</h2>
              <p className="text-sm text-[#5E5E61]">
                {results.answeredQuestions || 0} of {results.totalQuestions || 0} answered • {results.correctAnswers || 0} correct
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              {[
                { key: 'all', label: 'All' },
                { key: 'correct', label: 'Correct' },
                { key: 'incorrect', label: 'Incorrect' },
                { key: 'unanswered', label: 'Unanswered' },
              ].map(f => (
                <button
                  key={f.key}
                  onClick={() => setAnswerFilter(f.key)}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium ${
                    answerFilter === f.key
                      ? 'bg-[#6C63FF] text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-4">
            {results.questions
              .filter(q => {
                if (answerFilter === 'correct') return q.isAnswered && q.isCorrect;
                if (answerFilter === 'incorrect') return q.isAnswered && !q.isCorrect;
                if (answerFilter === 'unanswered') return !q.isAnswered;
                return true;
              })
              .map((q, idx) => (
                <div
                  key={q.id || idx}
                  className={`p-4 rounded-lg border ${
                    !q.isAnswered
                      ? 'border-orange-200 bg-orange-50/40'
                      : q.isCorrect
                      ? 'border-green-200 bg-green-50/30'
                      : 'border-red-200 bg-red-50/30'
                  }`}
                >
                  <div className="flex flex-wrap justify-between items-start gap-2 mb-2">
                    <h3 className="font-semibold text-[#1A1A1E]">
                      Q{idx + 1}. {q.question}
                    </h3>
                    <div className="flex gap-2 text-xs">
                      <span className="px-2 py-1 rounded bg-purple-100 text-purple-800 capitalize">{q.level}</span>
                      <span className="px-2 py-1 rounded bg-blue-100 text-blue-800 capitalize">
                        {(q.codingSkill || q.skill || 'general').replace(/_/g, ' ')}
                      </span>
                      <span
                        className={`px-2 py-1 rounded font-semibold ${
                          !q.isAnswered
                            ? 'bg-orange-100 text-orange-800'
                            : q.isCorrect
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}
                      >
                        {!q.isAnswered ? 'Not Answered' : q.isCorrect ? 'Correct' : 'Incorrect'}
                      </span>
                    </div>
                  </div>

                  {q.description && q.type === 'coding' && (
                    <p className="text-sm text-[#5E5E61] mb-3">{q.description}</p>
                  )}

                  {Array.isArray(q.options) && q.options.length > 0 && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-2 mb-3">
                      {q.options.map((opt, oIdx) => {
                        const isUserChoice = q.userAnswer === opt;
                        const isRightChoice = q.correct_answer === opt;
                        return (
                          <div
                            key={oIdx}
                            className={`px-3 py-2 rounded border text-sm ${
                              isRightChoice
                                ? 'border-green-500 bg-green-100 text-green-900 font-medium'
                                : isUserChoice
                                ? 'border-red-400 bg-red-100 text-red-900'
                                : 'border-gray-200 bg-white text-gray-700'
                            }`}
                          >
                            {opt}
                            {isRightChoice && <span className="ml-2 text-xs font-bold">(Correct Answer)</span>}
                            {isUserChoice && !isRightChoice && <span className="ml-2 text-xs font-bold">(Your Answer)</span>}
                          </div>
                        );
                      })}
                    </div>
                  )}

                  <div className="text-sm space-y-1">
                    <p>
                      <span className="font-semibold text-[#5E5E61]">Your Answer: </span>
                      <span className="text-[#1A1A1E] font-mono whitespace-pre-wrap">
                        {q.isAnswered ? q.userAnswer : 'No answer provided'}
                      </span>
                    </p>
                    {q.correct_answer && (
                      <p>
                        <span className="font-semibold text-green-700">Correct Answer: </span>
                        <span className="text-green-800">{q.correct_answer}</span>
                      </p>
                    )}
                    {q.explanation && (
                      <p className="text-[#5E5E61] bg-blue-50 p-2 rounded mt-2">
                        <span className="font-semibold text-blue-900">Explanation: </span>
                        {q.explanation}
                      </p>
                    )}
                    {q.analysis && q.analysis.feedback && (
                      <p className="text-[#5E5E61] bg-gray-50 p-2 rounded mt-2">
                        <span className="font-semibold">Feedback: </span>
                        {q.analysis.feedback}
                        {q.analysis.score !== undefined ? ` (Score: ${q.analysis.score}%)` : ''}
                      </p>
                    )}
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default FinalResultsPage;