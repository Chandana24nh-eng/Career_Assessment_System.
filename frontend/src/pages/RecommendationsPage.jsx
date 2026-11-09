import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import apiService from '../services/api';

const RecommendationsPage = () => {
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
  const assessmentType = localStorage.getItem('assessmentType') || 'technical';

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

  if (loading) return <Loader message="Loading your assessment results..." />;
  if (error) return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="error text-red-500 p-4 bg-red-900/40 rounded-lg border border-red-700/50">{error}</div>
      <button
        onClick={() => navigate('/category')}
        className="mt-4 px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105"
        style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
      >
        Start New Assessment
      </button>
    </div>
  );

  // Calculate overall score based on assessment type
  let overallScore = 0;
  if (assessmentType === 'technical' && results.overallCodingScore) {
    overallScore = results.overallCodingScore;
  } else if (assessmentType === 'soft-skills' && results.overallSoftSkillsScore) {
    overallScore = results.overallSoftSkillsScore;
  } else {
    // Combined assessment - average of both scores
    const codingScore = results.overallCodingScore || 0;
    const softSkillsScore = results.overallSoftSkillsScore || 0;
    overallScore = (codingScore + softSkillsScore) / 2;
  }

  // Prepare skill analysis data
  const skillAnalysis = [];

  // Add coding skills analysis
  if (results.codingAnalysis && Object.keys(results.codingAnalysis).length > 0) {
    Object.entries(results.codingAnalysis).forEach(([questionId, analysis]) => {
      skillAnalysis.push({
        skill: 'Coding Skills',
        proficiency: analysis.score,
        strengths: analysis.strengths,
        improvementAreas: analysis.improvementAreas,
        recommendation: analysis.feedback
      });
    });
  }

  // Add soft skills analysis
  if (results.softSkillsAnalysis && Object.keys(results.softSkillsAnalysis).length > 0) {
    Object.entries(results.softSkillsAnalysis).forEach(([questionId, analysis]) => {
      skillAnalysis.push({
        skill: 'Soft Skills',
        proficiency: analysis.score,
        strengths: analysis.strengths,
        improvementAreas: analysis.improvementAreas,
        recommendation: analysis.feedback
      });
    });
  }

  // Use career recommendations from results or generate generic ones
  const careerRecommendations = results.career?.recommendedRoles || [];

  // If no career recommendations from API, generate generic ones
  if (careerRecommendations.length === 0) {
    if (overallScore >= 80) {
      careerRecommendations.push({
        name: jobRole,
        reason: "You have excellent skills for this role. Consider pursuing advanced positions or leadership opportunities.",
        matchPercentage: Math.round(overallScore),
        growthPotential: "High"
      });
    } else if (overallScore >= 60) {
      careerRecommendations.push({
        name: jobRole,
        reason: "You have good foundational skills. Focus on improving your weaker areas to advance.",
        matchPercentage: Math.round(overallScore),
        growthPotential: "Medium"
      });
    } else {
      careerRecommendations.push({
        name: `${jobRole} (Entry Level)`,
        reason: "You're at the beginning of your journey. Focus on building core competencies through practice and learning.",
        matchPercentage: Math.round(overallScore),
        growthPotential: "Medium"
      });
    }
  }

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4" style={{ color: '#1A1A1E' }}>Assessment Results</h1>
        <p className="text-xl" style={{ color: '#5E5E61' }}>
          Detailed analysis of your {assessmentType} assessment for {jobRole}
        </p>
      </div>

      {/* Overall Score Card */}
      <div className="rounded-lg p-8 mb-8 text-center" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6', boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)' }}>
        <h2 className="text-2xl font-bold mb-4" style={{ color: '#1A1A1E' }}>Overall Performance</h2>
        <div className={`text-6xl font-bold mb-2 ${getScoreColor(overallScore)}`}>
          {Math.round(overallScore)}%
        </div>
        <div className="text-lg" style={{ color: '#5E5E61' }}>
          {overallScore >= 80 ? 'Excellent' : overallScore >= 60 ? 'Good' : 'Needs Improvement'}
        </div>
        <div className="w-full bg-gray-200 rounded-full h-4 mt-6">
          <div
            className="h-4 rounded-full"
            style={{
              width: `${overallScore}%`,
              background: overallScore >= 80 ? '#10B981' : overallScore >= 60 ? '#F59E0B' : '#EF4444'
            }}
          ></div>
        </div>
      </div>

      {/* Skill Analysis */}
      <div className="rounded-lg p-6 mb-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-bold mb-6" style={{ color: '#1A1A1E' }}>Skill Analysis</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {skillAnalysis.map((skill, index) => (
            <div key={index} className="p-4 rounded-lg border" style={{ backgroundColor: '#FFFFFF', borderColor: '#E2E2E6' }}>
              <h3 className="text-xl font-semibold mb-3" style={{ color: '#1A1A1E' }}>{skill.skill}</h3>
              <div className="flex items-center justify-between mb-2">
                <span style={{ color: '#5E5E61' }}>Proficiency</span>
                <span className={`font-bold ${getScoreColor(skill.proficiency)}`}>{skill.proficiency}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
                <div
                  className="h-2 rounded-full"
                  style={{
                    width: `${skill.proficiency}%`,
                    background: skill.proficiency >= 80 ? '#10B981' : skill.proficiency >= 60 ? '#F59E0B' : '#EF4444'
                  }}
                ></div>
              </div>

              {skill.strengths && skill.strengths.length > 0 && (
                <div className="mb-3">
                  <h4 className="font-semibold mb-1" style={{ color: '#2ECC71' }}>Strengths</h4>
                  <div className="flex flex-wrap gap-2">
                    {skill.strengths.map((strength, idx) => (
                      <span key={idx} className="px-2 py-1 rounded text-xs" style={{ backgroundColor: 'rgba(46, 204, 113, 0.1)', color: '#2ECC71' }}>
                        {strength}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {skill.improvementAreas && skill.improvementAreas.length > 0 && (
                <div className="mb-3">
                  <h4 className="font-semibold mb-1" style={{ color: '#F39C12' }}>Areas for Improvement</h4>
                  <div className="flex flex-wrap gap-2">
                    {skill.improvementAreas.map((area, idx) => (
                      <span key={idx} className="px-2 py-1 rounded text-xs" style={{ backgroundColor: 'rgba(243, 156, 18, 0.1)', color: '#F39C12' }}>
                        {area}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="mt-3">
                <h4 className="font-semibold mb-1" style={{ color: '#6C63FF' }}>Recommendation</h4>
                <p className="text-sm" style={{ color: '#5E5E61' }}>{skill.recommendation}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Career Recommendations */}
      <div className="rounded-lg p-6 mb-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-bold mb-6" style={{ color: '#1A1A1E' }}>Career Recommendations</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {careerRecommendations.map((rec, index) => (
            <div key={index} className="p-6 rounded-lg border" style={{ backgroundColor: '#FFFFFF', borderColor: '#E2E2E6' }}>
              <h3 className="text-xl font-bold mb-3" style={{ color: '#6C63FF' }}>{rec.name}</h3>
              <p className="mb-4" style={{ color: '#5E5E61' }}>{rec.reason}</p>

              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold" style={{ color: '#1A1A1E' }}>Match:</span>
                <span className="font-bold" style={{
                  color: rec.matchPercentage >= 90 ? '#10B981' :
                         rec.matchPercentage >= 80 ? '#2ECC71' :
                         rec.matchPercentage >= 70 ? '#F59E0B' : '#EF4444'
                }}>
                  {rec.matchPercentage}%
                </span>
              </div>

              <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
                <div
                  className="h-2 rounded-full"
                  style={{
                    width: `${rec.matchPercentage}%`,
                    background: rec.matchPercentage >= 90 ? '#10B981' :
                                rec.matchPercentage >= 80 ? '#2ECC71' :
                                rec.matchPercentage >= 70 ? '#F59E0B' : '#EF4444'
                  }}
                ></div>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm" style={{ color: '#5E5E61' }}>Growth Potential:</span>
                <span className="px-2 py-1 rounded text-xs font-semibold" style={{
                  backgroundColor: rec.growthPotential === 'High' ? 'rgba(46, 204, 113, 0.1)' :
                                  rec.growthPotential === 'Medium' ? 'rgba(245, 158, 11, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                  color: rec.growthPotential === 'High' ? '#2ECC71' :
                         rec.growthPotential === 'Medium' ? '#F59E0B' : '#EF4444'
                }}>
                  {rec.growthPotential}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Action Buttons */}
      <div className="text-center">
        <button
          onClick={() => navigate('/category')}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 mr-4"
          style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
        >
          Start New Assessment
        </button>
        <button
          onClick={() => window.print()}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105"
          style={{ background: 'linear-gradient(90deg, #2ECC71, #27ae60)', color: '#FFFFFF' }}
        >
          Print Results
        </button>
      </div>
    </div>
  );
};

export default RecommendationsPage;