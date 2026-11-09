import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import apiService from '../services/api';

const CareerCoachPage = () => {
  const [messages, setMessages] = useState([
    {
      type: 'bot',
      content: `Hello! I'm your Career Coach. I can help you with:
1. Analyzing job roles and required skills
2. Finding jobs that match your skills
3. Analyzing your resume

Just ask me anything!`
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const navigate = useNavigate();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = { type: 'user', content: inputMessage };
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await apiService.request('/career-coach/chat', {
        method: 'POST',
        body: JSON.stringify({ message: inputMessage })
      });

      let botResponse;
      if (response.success === false) {
        botResponse = { type: 'bot', content: response.message || 'Sorry, I couldn\'t process that request.' };
      } else if (response.job_role) {
        // Job role analysis response
        let responseText = `Job Role: ${response.job_role}\n`;
        responseText += `Category: ${response.category}\n`;
        responseText += `Required Skills (${response.total_skills}): ${response.required_skills.join(', ')}\n`;
        responseText += `\n${response.message}`;
        botResponse = { type: 'bot', content: responseText };
      } else if (response.skill_analysis) {
        // Skills analysis response
        let responseText = 'Skills Analysis Results:\n\n';
        for (const [skill, info] of Object.entries(response.skill_analysis.summary)) {
          responseText += `• ${skill}: Found in ${info.job_count} job roles\n`;
          if (info.jobs.length > 0) {
            responseText += `  Jobs: ${info.jobs.slice(0, 3).join(', ')}\n`;
          }
        }
        responseText += `\n${response.message}`;
        botResponse = { type: 'bot', content: responseText };
      } else if (response.extracted_skills) {
        // Resume analysis response
        let responseText = 'Resume Analysis Results:\n\n';
        responseText += `Extracted Skills (${response.skill_count}): ${response.extracted_skills.slice(0, 10).join(', ')}\n`;
        responseText += `Potential Job Matches (${response.potential_jobs.length}):\n`;
        response.potential_jobs.slice(0, 5).forEach(job => {
          responseText += `• ${job.job_role_name} (${job.match_percentage}% match)\n`;
        });
        botResponse = { type: 'bot', content: responseText };
      } else {
        botResponse = { type: 'bot', content: response.message || response.help || 'I processed your request successfully!' };
      }

      setMessages(prev => [...prev, botResponse]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = { type: 'bot', content: 'Sorry, I encountered an error. Please try again.' };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAnalyzeJobRole = async (jobRole) => {
    if (isLoading) return;

    const userMessage = { type: 'user', content: `Analyze ${jobRole} role` };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await apiService.request('/career-coach/analyze-job-role', {
        method: 'POST',
        body: JSON.stringify({ job_role: jobRole })
      });

      let botResponse;
      if (response.success === false) {
        botResponse = { type: 'bot', content: response.message || 'Sorry, I couldn\'t find that job role.' };
      } else {
        let responseText = `Job Role: ${response.job_role}\n`;
        responseText += `Category: ${response.category}\n`;
        if (response.description) {
          responseText += `Description: ${response.description}\n`;
        }
        responseText += `Required Skills (${response.total_skills}): ${response.required_skills.join(', ')}\n`;
        responseText += `\n${response.message}`;
        botResponse = { type: 'bot', content: responseText };
      }

      setMessages(prev => [...prev, botResponse]);
    } catch (error) {
      console.error('Error analyzing job role:', error);
      const errorMessage = { type: 'bot', content: 'Sorry, I encountered an error analyzing the job role. Please try again.' };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleAnalyzeSkills = async (skills) => {
    if (isLoading) return;

    const userMessage = { type: 'user', content: `Analyze ${skills} skills` };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await apiService.request('/career-coach/analyze-skills', {
        method: 'POST',
        body: JSON.stringify({ skills: skills.split(',') })
      });

      let botResponse;
      if (response.success === false) {
        botResponse = { type: 'bot', content: response.message || 'Sorry, I couldn\'t process those skills.' };
      } else {
        let responseText = 'Skills Analysis Results:\n\n';
        for (const [skill, info] of Object.entries(response.skill_analysis.summary)) {
          responseText += `• ${skill}: Found in ${info.job_count} job roles\n`;
          if (info.jobs.length > 0) {
            responseText += `  Jobs: ${info.jobs.slice(0, 3).join(', ')}\n`;
          }
        }
        responseText += `\n${response.message}`;
        botResponse = { type: 'bot', content: responseText };
      }

      setMessages(prev => [...prev, botResponse]);
    } catch (error) {
      console.error('Error analyzing skills:', error);
      const errorMessage = { type: 'bot', content: 'Sorry, I encountered an error analyzing the skills. Please try again.' };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const quickActions = [
    { label: 'Analyze Software Engineer', action: () => handleAnalyzeJobRole('Software Engineer') },
    { label: 'Analyze Python, Java, React', action: () => handleAnalyzeSkills('Python,Java,React') },
    { label: 'Help', action: () => setInputMessage('help') },
  ];

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-[#1A1A1E]">Career Coach</h1>
        <button
          onClick={() => navigate('/dashboard')}
          className="px-4 py-2 rounded-lg font-semibold bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white"
        >
          Back to Dashboard
        </button>
      </div>

      {/* Chat Container */}
      <div className="bg-white rounded-xl border border-[#E2E2E6] shadow-lg overflow-hidden flex flex-col h-[600px]">
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-gray-50">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                  message.type === 'user'
                    ? 'bg-[#6C63FF] text-white rounded-br-none'
                    : 'bg-white border border-[#E2E2E6] text-[#1A1A1E] rounded-bl-none'
                }`}
              >
                <pre className="whitespace-pre-wrap font-sans">{message.content}</pre>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-white border border-[#E2E2E6] text-[#1A1A1E] rounded-2xl rounded-bl-none px-4 py-3 max-w-[80%]">
                <div className="flex items-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-[#6C63FF] mr-2"></div>
                  <span>Thinking...</span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Quick Actions */}
        <div className="p-4 bg-gray-100 border-t border-[#E2E2E6]">
          <div className="flex flex-wrap gap-2">
            {quickActions.map((action, index) => (
              <button
                key={index}
                onClick={action.action}
                disabled={isLoading}
                className="px-3 py-1.5 text-sm rounded-lg bg-white border border-[#E2E2E6] text-[#6C63FF] hover:bg-[#6C63FF] hover:text-white transition-colors disabled:opacity-50"
              >
                {action.label}
              </button>
            ))}
          </div>
        </div>

        {/* Input Area */}
        <div className="p-4 bg-white border-t border-[#E2E2E6]">
          <div className="flex gap-2">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about job roles, skills, or resume analysis..."
              className="flex-1 border border-[#E2E2E6] rounded-lg px-4 py-2 resize-none focus:outline-none focus:ring-2 focus:ring-[#6C63FF]"
              rows="2"
              disabled={isLoading}
            />
            <button
              onClick={handleSendMessage}
              disabled={!inputMessage.trim() || isLoading}
              className="px-6 py-2 rounded-lg bg-gradient-to-r from-[#6C63FF] to-[#A8A2FF] text-white font-semibold hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              Send
            </button>
          </div>
          <p className="text-xs text-[#5E5E61] mt-2">
            Try: "Analyze Software Engineer role" or "Analyze Python, Java, React skills"
          </p>
        </div>
      </div>

      {/* Info Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
        <div className="bg-white rounded-lg border border-[#E2E2E6] p-6">
          <h3 className="text-lg font-semibold text-[#6C63FF] mb-2">Job Role Analysis</h3>
          <p className="text-[#5E5E61] text-sm">
            Get detailed analysis of required skills for any job role in our database
          </p>
        </div>
        <div className="bg-white rounded-lg border border-[#E2E2E6] p-6">
          <h3 className="text-lg font-semibold text-[#2ECC71] mb-2">Skills Analysis</h3>
          <p className="text-[#5E5E61] text-sm">
            Find job roles that require your skills and see where they're mentioned
          </p>
        </div>
        <div className="bg-white rounded-lg border border-[#E2E2E6] p-6">
          <h3 className="text-lg font-semibold text-[#F39C12] mb-2">Resume Analysis</h3>
          <p className="text-[#5E5E61] text-sm">
            Analyze your resume to identify skills and suitable job matches
          </p>
        </div>
      </div>
    </div>
  );
};

export default CareerCoachPage;