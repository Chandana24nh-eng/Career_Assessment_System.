import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const InterviewInstructionsPage = () => {
  const navigate = useNavigate();

  // Get assessment type from localStorage
  const assessmentType = localStorage.getItem('assessmentType') || 'combined';

  // Auto-redirect after 5 seconds or on button click
  useEffect(() => {
    // Set a timeout to automatically redirect after 5 seconds
    const timer = setTimeout(() => {
      if (assessmentType === 'technical') {
        navigate('/technical-assessment');
      } else {
        navigate('/non-technical-assessment');
      }
    }, 5000);

    return () => clearTimeout(timer);
  }, [assessmentType, navigate]);

  const handleStartAssessment = () => {
    if (assessmentType === 'technical') {
      navigate('/technical-assessment');
    } else {
      navigate('/non-technical-assessment');
    }
  };

  // Determine which instructions to show based on assessment type
  const showTechnicalInstructions = assessmentType === 'technical';
  const showNonTechnicalInstructions = assessmentType === 'soft-skills' || assessmentType !== 'technical';

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <div className="bg-white rounded-xl shadow-lg overflow-hidden">
          <div className="bg-gradient-to-r from-blue-600 to-indigo-700 p-6 text-white">
            <h1 className="text-3xl font-bold">Assessment Instructions</h1>
            <p className="mt-2 opacity-90">Please read the following instructions carefully</p>
          </div>

          <div className="p-6">
            <div className="mb-8">
              <h2 className="text-xl font-semibold text-gray-800 mb-4">Assessment Structure</h2>

              {showTechnicalInstructions && (
                <div className="space-y-4">
                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">1</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Technical MCQ Questions (15-20)</h3>
                      <p className="text-gray-600 text-sm mt-1">Test your fundamental knowledge in your chosen domain.</p>
                    </div>
                  </div>

                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">2</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Coding Challenges (10-12)</h3>
                      <p className="text-gray-600 text-sm mt-1">Solve programming problems to demonstrate your technical skills.</p>
                    </div>
                  </div>

                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">3</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">HR/Scenario Questions (8-10)</h3>
                      <p className="text-gray-600 text-sm mt-1">Assess your soft skills and problem-solving abilities.</p>
                    </div>
                  </div>

                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">4</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Voice HR Assessment (8-10)</h3>
                      <p className="text-gray-600 text-sm mt-1">Demonstrate your communication abilities through voice-based questions.</p>
                    </div>
                  </div>
                </div>
              )}

              {showNonTechnicalInstructions && (
                <div className="space-y-4">
                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">1</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Non-Technical MCQ Questions (15-20)</h3>
                      <p className="text-gray-600 text-sm mt-1">Assess your soft skills, aptitude, and general knowledge.</p>
                    </div>
                  </div>

                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">2</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">HR/Scenario Questions (8-10)</h3>
                      <p className="text-gray-600 text-sm mt-1">Assess your soft skills and problem-solving abilities.</p>
                    </div>
                  </div>

                  <div className="flex items-start">
                    <div className="flex-shrink-0 h-6 w-6 rounded-full bg-blue-100 flex items-center justify-center mr-3 mt-1">
                      <span className="text-blue-800 text-sm font-medium">3</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Voice HR Assessment (8-10)</h3>
                      <p className="text-gray-600 text-sm mt-1">Demonstrate your communication abilities through voice-based questions.</p>
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="mb-8">
              <h2 className="text-xl font-semibold text-gray-800 mb-4">Important Guidelines</h2>
              <ul className="space-y-3">
                <li className="flex items-start">
                  <svg className="h-5 w-5 text-green-500 mr-2 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  <span>You will have <strong>30 minutes</strong> for each round</span>
                </li>
                <li className="flex items-start">
                  <svg className="h-5 w-5 text-green-500 mr-2 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  <span>All answers are automatically saved</span>
                </li>
                <li className="flex items-start">
                  <svg className="h-5 w-5 text-green-500 mr-2 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  <span>You cannot go back to previous rounds</span>
                </li>
                <li className="flex items-start">
                  <svg className="h-5 w-5 text-green-500 mr-2 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  <span>Ensure a stable internet connection throughout</span>
                </li>
                <li className="flex items-start">
                  <svg className="h-5 w-5 text-green-500 mr-2 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  <span>The assessment will proceed automatically through all rounds</span>
                </li>
              </ul>
            </div>

            <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-8">
              <div className="flex">
                <div className="flex-shrink-0">
                  <svg className="h-5 w-5 text-yellow-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="ml-3">
                  <p className="text-sm text-yellow-700">
                    <strong>Note:</strong> The assessment will automatically start in 5 seconds. Make sure you're ready before proceeding.
                  </p>
                </div>
              </div>
            </div>

            <div className="flex justify-center">
              <button
                onClick={handleStartAssessment}
                className="bg-gradient-to-r from-blue-600 to-indigo-700 hover:from-blue-700 hover:to-indigo-800 text-white font-bold py-3 px-8 rounded-lg shadow-lg transform transition hover:scale-105 duration-300 ease-in-out"
              >
                Start Assessment Now
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default InterviewInstructionsPage;