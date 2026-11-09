import React from 'react';
import { useNavigate } from 'react-router-dom';
import Chatbot from '../components/Chatbot';

const ChatbotPage = () => {
  const navigate = useNavigate();

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#F7F7FA', color: '#1A1A1E' }}>
      <div className="container mx-auto px-4 py-8">

        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold" style={{ color: '#6C63FF' }}>
            🧠 Career Guidance Chatbot
          </h1>
          <button
            onClick={() => navigate(-1)}
            className="py-2 px-4 rounded-md transition-colors duration-300"
            style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
          >
            Back
          </button>
        </div>

        <div
          className="mb-6 p-6 rounded-xl"
          style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}
        >
          <h2 className="text-xl font-semibold mb-2" style={{ color: '#6C63FF' }}>
            Career Guidance Assistant
          </h2>

          <p className="mb-4" style={{ color: '#5E5E61' }}>
            I'm your friendly career guidance assistant. I can help you understand suitable career
            roles based on your skills and interests, suggest skill gaps to improve, recommend
            real-world projects, and provide details about job roles.
          </p>
        </div>

        <div className="h-96 md:h-[500px] mb-6">
          <Chatbot />
        </div>
      </div>
    </div>
  );
};

export default ChatbotPage;
