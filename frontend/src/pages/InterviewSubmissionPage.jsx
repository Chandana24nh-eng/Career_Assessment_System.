import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import apiService from '../services/api';

const InterviewSubmissionPage = () => {
  const [isProcessing, setIsProcessing] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const submitFinalInterview = async () => {
      try {
        // Get interview ID from localStorage
        const interviewId = localStorage.getItem('interviewId') || 'interview_12345';

        // Submit final interview to backend
        const submissionData = {
          interviewId: interviewId,
        };

        await apiService.request('/interview/submit-final', {
          method: 'POST',
          body: JSON.stringify(submissionData)
        });

        // Simulate processing time after successful API call
        setTimeout(() => {
          setIsProcessing(false);
          // Redirect to results page after processing
          setTimeout(() => {
            navigate('/interview/results');
          }, 1000);
        }, 2000); // 2 seconds processing time after API call
      } catch (error) {
        console.error('Error submitting final interview:', error);
        setIsProcessing(false);
        // Still redirect to results after error
        setTimeout(() => {
          navigate('/interview/results');
        }, 1000);
      }
    };

    submitFinalInterview();
  }, [navigate]);

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-2xl mx-auto">
        <div className="bg-white rounded-lg shadow-md p-8 text-center">
          <div className="mb-6">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7"></path>
              </svg>
            </div>
            <h1 className="text-2xl font-bold text-gray-800 mb-2">Interview Completed!</h1>
            <p className="text-gray-600">We're processing your responses and generating results.</p>
          </div>

          {isProcessing ? (
            <div className="space-y-4">
              <div className="flex justify-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
              <p className="text-gray-700">Analyzing your responses...</p>
              <div className="w-full bg-gray-200 rounded-full h-2 mt-4">
                <div className="bg-blue-600 h-2 rounded-full animate-pulse" style={{ width: '75%' }}></div>
              </div>
            </div>
          ) : (
            <div>
              <p className="text-green-600 font-semibold">Processing complete!</p>
              <p className="text-gray-600 mt-2">Redirecting to results...</p>
            </div>
          )}

          <div className="mt-8 p-4 bg-gray-50 rounded-lg">
            <p className="text-sm text-gray-600">
              Please do not refresh or navigate away. Your interview data is being securely processed.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default InterviewSubmissionPage;