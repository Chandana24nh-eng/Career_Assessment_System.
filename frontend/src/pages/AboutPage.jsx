import React from 'react';
import { useNavigate } from 'react-router-dom';

const AboutPage = () => {
  const navigate = useNavigate();

  const handleGetStarted = () => {
    navigate('/category');
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-8 text-center" style={{ color: '#1A1A1E' }}>About Career Assessment System</h1>

      <div className="rounded-xl p-8 mb-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-bold mb-4" style={{ color: '#6C63FF' }}>Our Mission</h2>
        <p className="mb-6" style={{ color: '#5E5E61' }}>
          We aim to empower professionals by providing accurate, comprehensive skill assessments that
          help them understand their strengths, identify areas for improvement, and discover the best
          career paths for their unique talents.
        </p>

        <h2 className="text-2xl font-bold mb-4" style={{ color: '#2ECC71' }}>What We Offer</h2>
        <div className="space-y-4">
          <div>
            <h3 className="text-xl font-semibold mb-2" style={{ color: '#6C63FF' }}>Technical Assessment (Coding)</h3>
            <p className="mb-4" style={{ color: '#5E5E61' }}>
              Our technical assessments evaluate coding proficiency across multiple programming languages
              and frameworks. With real-world challenges and coding environments, we provide an accurate
              measure of your technical capabilities.
            </p>
          </div>

          <div>
            <h3 className="text-xl font-semibold mb-2" style={{ color: '#2ECC71' }}>Non-Technical Assessment</h3>
            <p className="mb-4" style={{ color: '#5E5E61' }}>
              Communication, leadership, and problem-solving are crucial for career success. Our non-technical
              assessments use scenario-based questions to evaluate these essential abilities.
            </p>
          </div>

          <div>
            <h3 className="text-xl font-semibold mb-2" style={{ color: '#F39C12' }}>Personalized Recommendations</h3>
            <p className="mb-4" style={{ color: '#5E5E61' }}>
              Based on your assessment results, we provide tailored career recommendations and skill
              development plans to help you achieve your professional goals.
            </p>
          </div>
        </div>
      </div>

      <div className="rounded-xl p-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-bold mb-4" style={{ color: '#F39C12' }}>Why Choose Us?</h2>
        <ul className="list-disc list-inside space-y-2" style={{ color: '#5E5E61' }}>
          <li>Comprehensive assessment covering both technical and soft skills</li>
          <li>Real-time feedback and scoring</li>
          <li>Industry-recognized evaluation standards</li>
          <li>Personalized career recommendations</li>
          <li>Continuous skill development tracking</li>
          <li>Support for 300+ job roles across technical and non-technical fields</li>
        </ul>
      </div>

      <div className="text-center mt-12">
        <button
          onClick={handleGetStarted}
          className="px-8 py-4 rounded-lg font-semibold transition-all duration-300 transform hover:scale-105"
          style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
        >
          Get Started with Assessment
        </button>
      </div>
    </div>
  );
};

export default AboutPage;