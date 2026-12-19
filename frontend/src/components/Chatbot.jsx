import React, { useState, useRef, useEffect } from 'react';
import apiService from '../services/api';

const Chatbot = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Hello! How can I assist you today? You can ask me about job roles, skills, or upload your resume for personalized advice.",
      sender: 'bot',
      timestamp: new Date()
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [resumeData, setResumeData] = useState(null);
  const [showResumeUpload, setShowResumeUpload] = useState(false);
  const resumeInputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleResumeUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    if (file.size > 3 * 1024 * 1024) { // 3MB limit
      alert('File size exceeds 3MB limit');
      return;
    }
    if (!file.type.includes('pdf') && !file.type.includes('document')) {
      alert('Please upload a PDF or DOCX file');
      return;
    }

    setIsLoading(true);
    try {
      const formData = new FormData();
      formData.append('resume', file);

      const response = await apiService.upload('/resume/analyze', formData);
      setResumeData(response);

      // Add bot message confirming resume upload
      const botMessage = {
        id: Date.now() + 1,
        text: `Resume uploaded successfully! I've analyzed your resume and found skills: ${response.skills?.join(', ') || 'N/A'}. You can now ask me questions based on your resume.`,
        sender: 'bot',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error uploading resume:', error);
      const errorMessage = {
        id: Date.now() + 1,
        text: "Error uploading resume. Please try again.",
        sender: 'bot',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const getParsedContext = () => {
    let jobRole = localStorage.getItem('selectedJobRole') || '';
    try {
      const parsed = JSON.parse(jobRole);
      if (parsed && typeof parsed === 'object') {
        jobRole = parsed.job_role_name || parsed.name || '';
      }
    } catch (e) {
      // plain string
    }
    return {
      jobRole,
      category: localStorage.getItem('selectedCategory') || '',
      skills: JSON.parse(localStorage.getItem('selectedSkills') || '[]'),
      assessmentId: localStorage.getItem('assessmentId') || '',
      resumeData: resumeData || null
    };
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const currentInput = inputValue.trim();
    // Add user message to chat
    const userMessage = {
      id: Date.now(),
      text: currentInput,
      sender: 'user',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const context = getParsedContext();

      // Send message to backend
      const response = await apiService.request('/chatbot/interact', {
        method: 'POST',
        body: JSON.stringify({
          userId: localStorage.getItem('userId') || 'anonymous',
          message: currentInput,
          context
        })
      });

      // Add bot response to chat
      const botMessage = {
        id: Date.now() + 1,
        text: response.response || "I'm here to help with your career guidance. You can ask about job matches, skill gaps, or how to apply your skills in real projects.",
        sender: 'bot',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      // Provide a friendly error message
      const errorMessage = {
        id: Date.now() + 1,
        text: "I'm here to help with your career guidance. You can ask about job matches, skill gaps, or how to apply your skills in real projects.",
        sender: 'bot',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const formatTime = (date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const handleSkillGapAnalysis = async () => {
    setIsLoading(true);
    try {
      // Add user message to chat
      const userMessage = {
        id: Date.now(),
        text: 'Analyze my skill gaps',
        sender: 'user',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, userMessage]);

      const context = getParsedContext();

      // Send message to backend
      const response = await apiService.request('/chatbot/interact', {
        method: 'POST',
        body: JSON.stringify({
          userId: localStorage.getItem('userId') || 'anonymous',
          message: 'Analyze my skill gaps',
          context
        })
      });

      // Add bot response to chat
      const botMessage = {
        id: Date.now() + 1,
        text: response.response || "I'm here to help with your career guidance. You can ask about job matches, skill gaps, or how to apply your skills in real projects.",
        sender: 'bot',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error getting skill gap analysis:', error);
      // Provide a friendly error message
      const errorMessage = {
        id: Date.now() + 1,
        text: "I'm here to help with your career guidance. You can ask about job matches, skill gaps, or how to apply your skills in real projects.",
        sender: 'bot',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full max-w-4xl mx-auto">
      <div className="flex-1 flex flex-col bg-white">
        <div className="p-4 border-b border-gray-200 bg-gray-50">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-xl font-bold text-gray-800">Career Guidance Assistant</h2>
              <p className="text-sm text-gray-600">Your friendly career advisor</p>
            </div>
            <div className="flex space-x-2">
              <button
                onClick={() => {
                  // Clear the conversation by resetting to initial state
                  setMessages([
                    {
                      id: 1,
                      text: "Hello! How can I assist you today? You can ask me about job roles, skills, or upload your resume for personalized advice.",
                      sender: 'bot',
                      timestamp: new Date()
                    }
                  ]);
                  setResumeData(null);
                }}
                className="bg-gray-200 hover:bg-gray-300 text-gray-800 rounded-lg px-3 py-2 transition-colors duration-300 text-sm"
                disabled={isLoading}
              >
                New Chat
              </button>
              <button
                onClick={() => window.history.back()}
                className="bg-blue-100 hover:bg-blue-200 text-blue-700 rounded-lg px-3 py-2 transition-colors duration-300 text-sm"
                disabled={isLoading}
              >
                Go Back
              </button>
            </div>
          </div>

          {/* Resume Upload Section */}
          <div className="mt-3 flex items-center space-x-2">
            <button
              onClick={() => {
                setShowResumeUpload(!showResumeUpload);
                if (!showResumeUpload) {
                  setTimeout(() => {
                    if (resumeInputRef.current) {
                      resumeInputRef.current.click();
                    }
                  }, 100);
                }
              }}
              className="bg-green-100 hover:bg-green-200 text-green-700 rounded-lg px-3 py-2 transition-colors duration-300 text-sm border border-green-300"
              disabled={isLoading}
            >
              {resumeData ? 'Update Resume' : 'Upload Resume'}
            </button>
            <button
              onClick={handleSkillGapAnalysis}
              className="bg-purple-100 hover:bg-purple-200 text-purple-700 rounded-lg px-3 py-2 transition-colors duration-300 text-sm border border-purple-300"
              disabled={isLoading}
            >
              Analyze Skill Gaps
            </button>
            {resumeData && (
              <span className="text-sm text-green-600 font-medium">Resume uploaded!</span>
            )}
            <input
              ref={resumeInputRef}
              type="file"
              accept=".pdf,.doc,.docx"
              onChange={handleResumeUpload}
              className="hidden"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs md:max-w-md lg:max-w-lg rounded-lg p-4 ${
                  message.sender === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-200 text-gray-800'
                }`}
              >
                <div className="text-sm whitespace-pre-wrap">{message.text}</div>
                <div className="text-xs mt-1 opacity-70">
                  {formatTime(message.timestamp)}
                </div>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-gray-200 text-gray-800 rounded-lg p-4">
                <div className="flex space-x-2">
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSendMessage} className="p-4 border-t border-gray-200 bg-white">
          <div className="flex space-x-2">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Ask about jobs, skills, or career advice... (e.g., 'What skills are needed for software engineer?', 'Tell me about data analyst roles', 'How can I improve based on my resume?')"
              className="flex-1 bg-gray-100 text-gray-800 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 placeholder-gray-500"
              disabled={isLoading}
            />
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white rounded-lg px-4 py-2 transition-colors duration-300 disabled:opacity-50"
              disabled={isLoading || !inputValue.trim()}
            >
              Send
            </button>
          </div>
          <div className="mt-2 text-xs text-gray-500">
            Try: "What skills are needed for software engineer?" or "Tell me about data analyst roles" or "How can I improve based on my resume?"
          </div>
        </form>
      </div>
    </div>
  );
};

export default Chatbot;