import React from 'react';
import { useNavigate } from 'react-router-dom';

const CategoryPage = () => {
  const navigate = useNavigate();

  const handleCategorySelect = (category) => {
    // Store selected category in localStorage
    localStorage.setItem('selectedCategory', category);
    // Store assessment type for later use
    const assessmentType = category === 'Technical' ? 'technical' : 'soft-skills';
    localStorage.setItem('assessmentType', assessmentType);
    // Store track for later use
    const track = category === 'Technical' ? 'technical' : 'nonTechnical';
    localStorage.setItem('track', track);
    // Navigate to job role selection
    navigate('/job-role');
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold mb-4" style={{ color: '#6C63FF' }}>Select Your Category</h1>
        <p className="text-xl" style={{ color: '#5E5E61' }}>
          Choose the category that best matches your career interests
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div
          className="rounded-xl shadow-lg p-8 transition-all duration-300 transform hover:scale-105 cursor-pointer"
          style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}
          onClick={() => handleCategorySelect('Technical')}
        >
          <div className="text-center">
            <div className="text-6xl mb-6" style={{ color: '#6C63FF' }}>
              💻
            </div>
            <h2 className="text-3xl font-bold mb-4" style={{ color: '#1A1A1E' }}>Technical</h2>
            <p className="text-lg mb-6" style={{ color: '#5E5E61' }}>
              Assess your coding and technical skills across various programming languages and technologies
            </p>
            <div className="flex flex-wrap justify-center gap-2">
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(108, 99, 255, 0.1)', color: '#6C63FF' }}>Python</span>
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(108, 99, 255, 0.1)', color: '#6C63FF' }}>Java</span>
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(108, 99, 255, 0.1)', color: '#6C63FF' }}>JavaScript</span>
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(108, 99, 255, 0.1)', color: '#6C63FF' }}>SQL</span>
            </div>
          </div>
        </div>

        <div
          className="rounded-xl shadow-lg p-8 transition-all duration-300 transform hover:scale-105 cursor-pointer"
          style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}
          onClick={() => handleCategorySelect('Non-Technical')}
        >
          <div className="text-center">
            <div className="text-6xl mb-6" style={{ color: '#2ECC71' }}>
              🗣️
            </div>
            <h2 className="text-3xl font-bold mb-4" style={{ color: '#1A1A1E' }}>Non-Technical</h2>
            <p className="text-lg mb-6" style={{ color: '#5E5E61' }}>
              Evaluate your soft skills, communication abilities, and leadership qualities
            </p>
            <div className="flex flex-wrap justify-center gap-2">
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(46, 204, 113, 0.1)', color: '#2ECC71' }}>Communication</span>
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(46, 204, 113, 0.1)', color: '#2ECC71' }}>Leadership</span>
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(46, 204, 113, 0.1)', color: '#2ECC71' }}>Problem Solving</span>
              <span className="px-3 py-1 rounded-full text-sm" style={{ backgroundColor: 'rgba(46, 204, 113, 0.1)', color: '#2ECC71' }}>Teamwork</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CategoryPage;