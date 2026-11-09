import React, { useState, useRef, useEffect } from 'react';
import apiService from '../services/api';

const CareerCoachDashboardChatbot = ({ assessmentResults = null }) => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: "Hello! I'm your Career Coach. I provide personalized guidance based on your assessment results. I can analyze your performance, identify skill gaps, recommend careers that match your skills, and suggest what to learn next. Ask me about your scores, improvement areas, or career paths!",
      sender: 'bot',
      timestamp: new Date()
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isOpen, setIsOpen] = useState(false);
  const [resumeData, setResumeData] = useState(null);
  const [currentAssessmentResults, setCurrentAssessmentResults] = useState(null);
  const resumeInputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  // Update assessment results when prop changes
  useEffect(() => {
    if (assessmentResults) {
      setCurrentAssessmentResults(assessmentResults);
    }
  }, [assessmentResults]);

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
        text: `Resume uploaded successfully! I've analyzed your resume and found skills: ${response.skills?.join(', ') || 'N/A'}. I can now provide personalized guidance based on both your assessment and resume.`,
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

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    // Add user message to chat
    const userMessage = {
      id: Date.now(),
      text: inputValue,
      sender: 'user',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Prepare assessment context with score-based information
      let assessmentContext = null;
      const resultsToUse = currentAssessmentResults || assessmentResults;

      if (resultsToUse) {
        // Calculate performance metrics from assessment results
        const totalQuestions = resultsToUse.questions?.length || 0;
        const answeredQuestions = resultsToUse.questions?.filter(q => q.userAnswer)?.length || 0;
        const correctAnswers = resultsToUse.questions?.filter(q => q.isCorrect)?.length || 0;
        const overallScore = totalQuestions > 0 ? Math.round((correctAnswers / totalQuestions) * 100) : 0;

        // Calculate performance by difficulty level
        const difficultyPerformance = {};
        ['easy', 'medium', 'advanced'].forEach(level => {
          const levelQuestions = resultsToUse.questions?.filter(q => q.level === level) || [];
          const levelCorrect = levelQuestions.filter(q => q.isCorrect).length;
          const levelScore = levelQuestions.length > 0 ? Math.round((levelCorrect / levelQuestions.length) * 100) : 0;

          difficultyPerformance[level] = {
            total: levelQuestions.length,
            correct: levelCorrect,
            score: levelScore
          };
        });

        // Identify weak areas
        const weakAreas = Object.keys(difficultyPerformance)
          .filter(level => difficultyPerformance[level].score < 70)
          .map(level => `${level} level (${difficultyPerformance[level].score}%)`);

        // Identify strong areas
        const strongAreas = Object.keys(difficultyPerformance)
          .filter(level => difficultyPerformance[level].score >= 80)
          .map(level => `${level} level (${difficultyPerformance[level].score}%)`);

        assessmentContext = {
          overallScore,
          totalQuestions,
          answeredQuestions,
          correctAnswers,
          difficultyPerformance,
          weakAreas,
          strongAreas,
          skills: JSON.parse(localStorage.getItem('selectedSkills') || '[]'),
          jobRole: localStorage.getItem('selectedJobRole') || ''
        };
      }

      // Get context from assessment results and localStorage
      const context = {
        jobRole: localStorage.getItem('selectedJobRole') || '',
        category: localStorage.getItem('selectedCategory') || '',
        skills: JSON.parse(localStorage.getItem('selectedSkills') || '[]'),
        assessmentId: localStorage.getItem('assessmentId') || '',
        resumeData: resumeData || null,
        assessmentResults: assessmentContext || null
      };

      // Send message to career coach backend
      const response = await apiService.chatWithCareerCoach(inputValue, localStorage.getItem('sessionId') || null, context);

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
    if (isLoading) return;

    setIsLoading(true);
    try {
      // Add user message to chat
      const userMessage = {
        id: Date.now(),
        text: 'Analyze my skill gaps based on my assessment results',
        sender: 'user',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, userMessage]);

      // Prepare assessment context with score-based information
      let assessmentContext = null;
      const resultsToUse = currentAssessmentResults || assessmentResults;

      if (resultsToUse) {
        // Calculate performance metrics from assessment results
        const totalQuestions = resultsToUse.questions?.length || 0;
        const answeredQuestions = resultsToUse.questions?.filter(q => q.userAnswer)?.length || 0;
        const correctAnswers = resultsToUse.questions?.filter(q => q.isCorrect)?.length || 0;
        const overallScore = totalQuestions > 0 ? Math.round((correctAnswers / totalQuestions) * 100) : 0;

        // Calculate performance by difficulty level
        const difficultyPerformance = {};
        ['easy', 'medium', 'advanced'].forEach(level => {
          const levelQuestions = resultsToUse.questions?.filter(q => q.level === level) || [];
          const levelCorrect = levelQuestions.filter(q => q.isCorrect).length;
          const levelScore = levelQuestions.length > 0 ? Math.round((levelCorrect / levelQuestions.length) * 100) : 0;

          difficultyPerformance[level] = {
            total: levelQuestions.length,
            correct: levelCorrect,
            score: levelScore
          };
        });

        // Identify weak areas
        const weakAreas = Object.keys(difficultyPerformance)
          .filter(level => difficultyPerformance[level].score < 70)
          .map(level => `${level} level (${difficultyPerformance[level].score}%)`);

        // Identify strong areas
        const strongAreas = Object.keys(difficultyPerformance)
          .filter(level => difficultyPerformance[level].score >= 80)
          .map(level => `${level} level (${difficultyPerformance[level].score}%)`);

        assessmentContext = {
          overallScore,
          totalQuestions,
          answeredQuestions,
          correctAnswers,
          difficultyPerformance,
          weakAreas,
          strongAreas,
          skills: JSON.parse(localStorage.getItem('selectedSkills') || '[]'),
          jobRole: localStorage.getItem('selectedJobRole') || ''
        };
      }

      // Get context from assessment results and localStorage
      const context = {
        jobRole: localStorage.getItem('selectedJobRole') || '',
        category: localStorage.getItem('selectedCategory') || '',
        skills: JSON.parse(localStorage.getItem('selectedSkills') || '[]'),
        assessmentId: localStorage.getItem('assessmentId') || '',
        resumeData: resumeData || null,
        assessmentResults: assessmentContext || null
      };

      // Send message to career coach backend
      const response = await apiService.chatWithCareerCoach('Analyze my skill gaps based on my assessment results', localStorage.getItem('sessionId') || null, context);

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

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  if (!isOpen) {
    return (
      <div className="fixed bottom-6 right-6 z-50">
        <button
          onClick={toggleChat}
          className="bg-gradient-to-r from-purple-600 to-blue-600 text-white p-4 rounded-full shadow-lg hover:shadow-xl transition-all duration-300 transform hover:scale-105"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
          </svg>
        </button>
      </div>
    );
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 w-96 h-96 flex flex-col shadow-xl rounded-lg overflow-hidden border border-gray-200">
      <div className="bg-gradient-to-r from-purple-600 to-blue-600 text-white p-3 flex justify-between items-center">
        <div>
          <h3 className="font-bold text-lg">Career Coach</h3>
          <p className="text-xs opacity-90">Real-time guidance</p>
        </div>
        <div className="flex space-x-2">
          <button
            onClick={handleSkillGapAnalysis}
            className="bg-white bg-opacity-20 hover:bg-opacity-30 text-white rounded px-2 py-1 text-xs transition-colors"
            disabled={isLoading}
          >
            Analyze Gaps
          </button>
          <button
            onClick={toggleChat}
            className="bg-white bg-opacity-20 hover:bg-opacity-30 text-white rounded-full w-6 h-6 flex items-center justify-center transition-colors"
          >
            ×
          </button>
        </div>
      </div>

      <div className="flex-1 flex flex-col bg-white">
        <div className="flex-1 overflow-y-auto p-3 space-y-3 bg-gray-50">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs rounded-lg p-3 ${
                  message.sender === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-200 text-gray-800'
                }`}
              >
                <div className="text-xs whitespace-pre-wrap">{message.text}</div>
                <div className="text-xs mt-1 opacity-70 text-right">
                  {formatTime(message.timestamp)}
                </div>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-gray-200 text-gray-800 rounded-lg p-3">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  <div className="w-2 h-2 bg-gray-600 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="p-2 border-t border-gray-200 bg-white">
          <form onSubmit={handleSendMessage} className="flex space-x-1">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Ask about your performance, skills to improve, or career recommendations..."
              className="flex-1 text-sm bg-gray-100 text-gray-800 rounded px-2 py-2 focus:outline-none focus:ring-1 focus:ring-blue-500"
              disabled={isLoading}
            />
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white rounded px-3 py-2 transition-colors disabled:opacity-50"
              disabled={isLoading || !inputValue.trim()}
            >
              Send
            </button>
          </form>

          {/* Quick action buttons */}
          <div className="mt-2 flex flex-wrap gap-1">
            <button
              onClick={() => setInputValue('How did I do on my assessment?')}
              className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 px-2 py-1 rounded transition-colors"
              disabled={isLoading}
            >
              How did I do?
            </button>
            <button
              onClick={() => setInputValue('What skills should I improve?')}
              className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 px-2 py-1 rounded transition-colors"
              disabled={isLoading}
            >
              Improve skills
            </button>
            <button
              onClick={() => setInputValue('What careers match my skills?')}
              className="text-xs bg-gray-100 hover:bg-gray-200 text-gray-700 px-2 py-1 rounded transition-colors"
              disabled={isLoading}
            >
              Career match
            </button>
          </div>
          <div className="mt-1 text-xs text-gray-500 px-1">
            <button
              onClick={() => {
                resumeInputRef.current?.click();
              }}
              className="text-blue-600 hover:underline"
              disabled={isLoading}
            >
              Upload Resume
            </button>
            <input
              ref={resumeInputRef}
              type="file"
              accept=".pdf,.doc,.docx"
              onChange={handleResumeUpload}
              className="hidden"
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default CareerCoachDashboardChatbot;