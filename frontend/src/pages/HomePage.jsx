import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useUser } from '../context/UserContext';

const HomePage = () => {
  const navigate = useNavigate();
  const { user } = useUser();

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Welcome, {user?.name || 'User'}!
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            Discover your ideal career path through comprehensive assessments and personalized recommendations.
          </p>
          <div className="space-x-4">
            <button
              onClick={() => navigate('/category')}
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-8 rounded-lg transition duration-300"
            >
              Get Started
            </button>
            <button
              onClick={() => navigate('/about')}
              className="bg-white hover:bg-gray-50 text-gray-800 font-semibold py-3 px-8 rounded-lg border border-gray-300 transition duration-300"
            >
              Learn More
            </button>
          </div>
        </div>

        {/* Added HR Interview and Assessment Options */}
        <div className="mt-12">
          <h2 className="text-3xl font-bold text-center text-gray-800 mb-8">Assessment Options</h2>
          <div className="grid md:grid-cols-2 gap-6 max-w-5xl mx-auto">
            <div
              className="bg-white p-6 rounded-lg shadow-md cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => navigate('/category')}
            >
              <div className="text-blue-600 text-3xl mb-4">📝</div>
              <h3 className="text-xl font-semibold mb-2">Technical Assessment</h3>
              <p className="text-gray-600">
                Evaluate your programming and technical skills with coding challenges and MCQs.
              </p>
            </div>
            <div
              className="bg-white p-6 rounded-lg shadow-md cursor-pointer hover:shadow-lg transition-shadow"
              onClick={() => navigate('/category')}
            >
              <div className="text-green-600 text-3xl mb-4">🎤</div>
              <h3 className="text-xl font-semibold mb-2">HR Interview</h3>
              <p className="text-gray-600">
                Practice HR interview questions and voice assessments with real-time feedback.
              </p>
            </div>

          </div>
        </div>
      </div>
    </div>
  );
};

export default HomePage;