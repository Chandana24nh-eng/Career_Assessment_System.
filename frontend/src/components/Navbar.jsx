import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useUser } from '../context/UserContext';
import MinimalChatbot from './MinimalChatbot';

const Navbar = () => {
  const navigate = useNavigate();
  const { logout } = useUser();
  const [isChatbotOpen, setIsChatbotOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="bg-gray-800 text-white p-4">
      <div className="container mx-auto flex justify-between items-center">
        <div
          className="text-xl font-bold cursor-pointer"
          onClick={() => navigate('/home')}
        >
          Career Assessment System
        </div>
        <div className="flex items-center space-x-4">
          <button onClick={() => navigate('/home')} className="hover:text-gray-300">Home</button>
          <button onClick={() => navigate('/about')} className="hover:text-gray-300">About</button>
          <button onClick={() => navigate('/contact')} className="hover:text-gray-300">Contact</button>
          <button onClick={() => navigate('/chatbot')} className="hover:text-gray-300">Chatbot</button>
          <button onClick={() => setIsChatbotOpen(true)} className="hover:text-gray-300 bg-blue-600 px-3 py-1.5 rounded-lg text-sm">Quick Analyzer</button>
          <button onClick={handleLogout} className="hover:text-gray-300">Logout</button>
        </div>
      </div>
      <MinimalChatbot isOpen={isChatbotOpen} onClose={() => setIsChatbotOpen(false)} />
    </nav>
  );
};

export default Navbar;
