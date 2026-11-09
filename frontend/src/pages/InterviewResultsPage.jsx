import React from 'react';
import { useNavigate } from 'react-router-dom';

const InterviewResultsPage = () => {
  const navigate = useNavigate();

  // Mock results data
  const results = {
    overallScore: 85,
    technicalScore: 92,
    softSkillsScore: 78,
    strengths: [
      "Problem Solving",
      "Technical Knowledge",
      "Communication"
    ],
    weaknesses: [
      "Time Management",
      "Confidence in Presentation"
    ],
    recommendations: [
      "Practice more coding challenges under time pressure",
      "Work on presenting solutions more confidently",
      "Review algorithms and data structures"
    ],
    suitableRoles: [
      "Software Engineer",
      "Backend Developer",
      "Data Analyst"
    ]
  };

  const handleRetakeInterview = () => {
    navigate('/interview/instructions');
  };

  const handleViewDetailedReport = () => {
    // In a real implementation, this would download or display a detailed PDF report
    alert('Detailed report would be downloaded here');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-xl shadow-lg overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-green-500 to-teal-600 p-6 text-white text-center">
            <h1 className="text-3xl font-bold">Interview Results</h1>
            <p className="mt-2 opacity-90">Congratulations on completing your interview!</p>
          </div>

          {/* Overall Score */}
          <div className="p-6 border-b">
            <div className="flex flex-col items-center">
              <div className="relative w-48 h-48">
                <svg className="w-full h-full" viewBox="0 0 100 100">
                  <circle
                    className="text-gray-200 stroke-current"
                    strokeWidth="10"
                    cx="50"
                    cy="50"
                    r="40"
                    fill="transparent"
                  ></circle>
                  <circle
                    className="text-green-500 stroke-current"
                    strokeWidth="10"
                    strokeLinecap="round"
                    cx="50"
                    cy="50"
                    r="40"
                    fill="transparent"
                    strokeDasharray="251.2"
                    strokeDashoffset={251.2 - (251.2 * results.overallScore) / 100}
                    transform="rotate(-90 50 50)"
                  ></circle>
                  <text x="50" y="50" className="text-2xl font-bold fill-current text-gray-700" textAnchor="middle" dy=".3em">
                    {results.overallScore}%
                  </text>
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-gray-800 mt-4">Overall Performance</h2>
              <p className="text-gray-600 mt-2">
                {results.overallScore >= 80
                  ? "Excellent performance! You're well-prepared for technical roles."
                  : results.overallScore >= 60
                    ? "Good performance with room for improvement."
                    : "Consider reviewing key concepts and practicing more."}
              </p>
            </div>
          </div>

          {/* Detailed Scores */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 p-6 border-b">
            <div className="bg-blue-50 rounded-lg p-4">
              <h3 className="font-semibold text-blue-800 mb-2">Technical Skills</h3>
              <div className="w-full bg-gray-200 rounded-full h-2.5">
                <div
                  className="bg-blue-600 h-2.5 rounded-full"
                  style={{ width: `${results.technicalScore}%` }}
                ></div>
              </div>
              <div className="flex justify-between mt-2">
                <span className="text-sm text-gray-600">Score</span>
                <span className="text-sm font-medium text-blue-600">{results.technicalScore}%</span>
              </div>
            </div>

            <div className="bg-purple-50 rounded-lg p-4">
              <h3 className="font-semibold text-purple-800 mb-2">Soft Skills</h3>
              <div className="w-full bg-gray-200 rounded-full h-2.5">
                <div
                  className="bg-purple-600 h-2.5 rounded-full"
                  style={{ width: `${results.softSkillsScore}%` }}
                ></div>
              </div>
              <div className="flex justify-between mt-2">
                <span className="text-sm text-gray-600">Score</span>
                <span className="text-sm font-medium text-purple-600">{results.softSkillsScore}%</span>
              </div>
            </div>
          </div>

          {/* Strengths and Weaknesses */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 p-6 border-b">
            <div>
              <h3 className="font-semibold text-green-700 mb-3 flex items-center">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                </svg>
                Your Strengths
              </h3>
              <ul className="space-y-2">
                {results.strengths.map((strength, index) => (
                  <li key={index} className="flex items-center">
                    <svg className="w-4 h-4 text-green-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7"></path>
                    </svg>
                    <span className="text-gray-700">{strength}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="font-semibold text-orange-700 mb-3 flex items-center">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
                </svg>
                Areas for Improvement
              </h3>
              <ul className="space-y-2">
                {results.weaknesses.map((weakness, index) => (
                  <li key={index} className="flex items-center">
                    <svg className="w-4 h-4 text-orange-500 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path>
                    </svg>
                    <span className="text-gray-700">{weakness}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Recommendations */}
          <div className="p-6 border-b">
            <h3 className="font-semibold text-gray-800 mb-3">Recommendations</h3>
            <ul className="space-y-2">
              {results.recommendations.map((recommendation, index) => (
                <li key={index} className="flex items-start">
                  <svg className="w-4 h-4 text-blue-500 mr-2 mt-0.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5l7 7-7 7"></path>
                  </svg>
                  <span className="text-gray-700">{recommendation}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Suitable Roles */}
          <div className="p-6 border-b">
            <h3 className="font-semibold text-gray-800 mb-3">Suggested Roles</h3>
            <div className="flex flex-wrap gap-2">
              {results.suitableRoles.map((role, index) => (
                <span
                  key={index}
                  className="bg-gradient-to-r from-blue-500 to-indigo-600 text-white px-3 py-1 rounded-full text-sm"
                >
                  {role}
                </span>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="p-6 flex flex-col sm:flex-row justify-center gap-4">
            <button
              onClick={handleRetakeInterview}
              className="bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white font-medium py-2 px-6 rounded-lg shadow transition duration-300"
            >
              Retake Interview
            </button>
            <button
              onClick={handleViewDetailedReport}
              className="bg-gradient-to-r from-green-500 to-teal-600 hover:from-green-600 hover:to-teal-700 text-white font-medium py-2 px-6 rounded-lg shadow transition duration-300"
            >
              Download Detailed Report
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default InterviewResultsPage;