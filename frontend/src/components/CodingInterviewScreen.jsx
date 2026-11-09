import React, { useState, useEffect } from 'react';
import Timer from '../components/Timer';

const CodingInterviewScreen = ({ question, onCodeChange, onRunTestCases, onSubmit, difficulty, onTimeout, totalQuestions, questionIndex }) => {
  const [code, setCode] = useState(question.template || '');
  const [language, setLanguage] = useState('python');
  const [testResults, setTestResults] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const [runAttempts, setRunAttempts] = useState(0);
  const maxAttempts = 3; // Max 2-3 attempts as specified

  // Calculate time limit based on difficulty and number of questions
  // For the whole section, not per question
  const getTimeLimit = (diff, numQuestions) => {
    let baseTime;
    switch(diff) {
      case 'easy': baseTime = 15 * 60;   // 15 minutes per question
        break;
      case 'medium': baseTime = 25 * 60; // 25 minutes per question
        break;
      case 'hard': baseTime = 45 * 60;   // 45 minutes per question
        break;
      default: baseTime = 25 * 60;       // 25 minutes per question
    }
    // Total time for all questions in the section
    return baseTime * (numQuestions || 1);
  };

  // For individual question timer, use per-question timing
  const getQuestionTimeLimit = (diff) => {
    switch(diff) {
      case 'easy': return 15 * 60;   // 15 minutes
      case 'medium': return 25 * 60; // 25 minutes
      case 'hard': return 45 * 60;   // 45 minutes
      default: return 25 * 60;       // 25 minutes default
    }
  };

  const timeLimit = getQuestionTimeLimit(difficulty || 'medium');

  const handleCodeChange = (e) => {
    const newCode = e.target.value;
    setCode(newCode);
    onCodeChange(newCode);
  };

  const handleRunTestCases = async () => {
    if (runAttempts >= maxAttempts) {
      alert(`Maximum attempts (${maxAttempts}) reached for this question`);
      return;
    }

    setIsRunning(true);
    setRunAttempts(runAttempts + 1);

    try {
      // Simulate running test cases
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Mock test results
      const mockResults = [
        { id: 1, passed: Math.random() > 0.3, output: '5', expected: '5' },
        { id: 2, passed: Math.random() > 0.5, output: '10', expected: '10' },
        { id: 3, passed: Math.random() > 0.7, output: '15', expected: '16' }
      ];

      setTestResults(mockResults);
    } catch (error) {
      console.error('Error running test cases:', error);
    } finally {
      setIsRunning(false);
    }
  };

  const handleSubmit = () => {
    onSubmit(code, language);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-lg font-semibold text-gray-800">Coding Interview</h2>
          <p className="text-sm text-gray-600">Question {questionIndex + 1} of {totalQuestions || 1}. Difficulty: {difficulty || 'medium'}</p>
        </div>
        <Timer initialTime={timeLimit} onTimeout={onTimeout} strictMode={true} />
      </div>

      <div className="mb-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">{question.question}</h3>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Question Panel */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h4 className="font-semibold mb-2">Problem Statement</h4>
          <div className="text-sm text-gray-700">
            <p>Implement a function that solves the given problem.</p>
            <p className="mt-2">Time Complexity: O(n)</p>
            <p>Space Complexity: O(1)</p>
          </div>
        </div>

        {/* Code Editor */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <label className="font-medium">Language:</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="border border-gray-300 rounded px-2 py-1 text-sm"
            >
              <option value="python">Python</option>
              <option value="javascript">JavaScript</option>
              <option value="java">Java</option>
              <option value="cpp">C++</option>
            </select>
          </div>

          <textarea
            value={code}
            onChange={handleCodeChange}
            className="w-full h-64 p-3 border border-gray-300 rounded-lg font-mono text-sm"
            placeholder="Write your code here..."
            spellCheck="false"
          />
        </div>
      </div>

      {/* Test Case Results */}
      {testResults.length > 0 && (
        <div className="mt-6 bg-gray-50 p-4 rounded-lg">
          <h4 className="font-semibold mb-2">Test Results</h4>
          <div className="space-y-2">
            {testResults.map((result, index) => (
              <div key={index} className="flex items-center text-sm">
                <span className={`mr-2 ${result.passed ? 'text-green-600' : 'text-red-600'}`}>
                  {result.passed ? '✅' : '❌'}
                </span>
                <span>Test {index + 1}: Output: {result.output}, Expected: {result.expected}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Buttons */}
      <div className="flex justify-between mt-6">
        <div className="text-sm text-gray-600">
          Attempts left: {maxAttempts - runAttempts}
        </div>
        <div className="flex space-x-2">
          <button
            onClick={handleRunTestCases}
            disabled={isRunning || runAttempts >= maxAttempts}
            className={`px-4 py-2 rounded-lg ${
              isRunning || runAttempts >= maxAttempts
                ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
                : 'bg-yellow-500 hover:bg-yellow-600 text-white'
            }`}
          >
            {isRunning ? 'Running...' : 'Run Test Cases'}
          </button>
          <button
            onClick={handleSubmit}
            className="bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-lg"
          >
            Submit Code
          </button>
        </div>
      </div>
    </div>
  );
};

export default CodingInterviewScreen;