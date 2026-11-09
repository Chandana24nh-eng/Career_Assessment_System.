import React, { useState } from 'react';
import apiService from '../services/api';

const QuestionCard = ({ question, onAnswer, selectedAnswer }) => {
  const [codeAnswer, setCodeAnswer] = useState(selectedAnswer || (question.template || ''));
  const [runResult, setRunResult] = useState(null);
  const [isRunning, setIsRunning] = useState(false);

  const handleOptionSelect = (option) => {
    onAnswer(option);
  };

  const handleCodeChange = (code) => {
    setCodeAnswer(code);
    onAnswer(code);
  };

  const handleRunCode = async () => {
    setIsRunning(true);
    setRunResult(null);

    try {
      // Determine the language based on the question or default to python
      const language = question.skill || 'python';

      const result = await apiService.runCode(codeAnswer, language);

      setIsRunning(false);
      setRunResult({
        success: result.success,
        output: result.success ? result.output : result.error,
        time: "0.05s",
        memory: "12.5MB"
      });
    } catch (error) {
      setIsRunning(false);
      setRunResult({
        success: false,
        output: `Error running code: ${error.message}`,
        time: null,
        memory: null
      });
    }
  };

  const handleRunTestCases = async () => {
    setIsRunning(true);
    setRunResult(null);

    try {
      // Determine the language based on the question or default to python
      const language = question.skill || 'python';

      // Get test cases from the question
      const testCases = question.testCases || [];

      const result = await apiService.runTestCases(codeAnswer, language, testCases);

      setIsRunning(false);

      if (result.error) {
        setRunResult({
          success: false,
          output: result.error,
          time: null,
          memory: null
        });
        return;
      }

      // Format the test results
      let output = `Test Results:\n\n`;
      result.results.forEach(test => {
        output += `${test.passed ? '✓' : '✗'} Test Case ${test.test_case}: ${test.passed ? 'PASSED' : 'FAILED'}\n`;
        if (!test.passed) {
          output += `  Input: ${test.input}\n`;
          output += `  Expected: ${test.expected}\n`;
          output += `  Actual: ${test.actual}\n`;
          output += `  Message: ${test.message}\n\n`;
        }
      });

      output += `\n${result.passed_tests}/${result.total_tests} test cases passed`;

      setRunResult({
        success: result.passed_tests === result.total_tests,
        output: output,
        time: "0.12s",
        memory: "15.2MB"
      });
    } catch (error) {
      setIsRunning(false);
      setRunResult({
        success: false,
        output: `Error running test cases: ${error.message}`,
        time: null,
        memory: null
      });
    }
  };

  const handleSaveAnswer = () => {
    onAnswer(codeAnswer);
    setRunResult({
      success: true,
      output: "Answer saved successfully!",
      time: null,
      memory: null
    });
  };

  const renderQuestionContent = () => {
    if (question.type === 'multiple-choice') {
      return (
        <div className="space-y-3">
          {question.options.map((option, index) => (
            <button
              key={`${question.id}-${index}`}
              onClick={() => handleOptionSelect(option)}
              className={`w-full text-left p-4 rounded-lg transition-colors duration-200 ${
                selectedAnswer === option
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-700 hover:bg-gray-600'
              }`}
            >
              {option}
            </button>
          ))}
        </div>
      );
    }

    if (question.type === 'text') {
      return (
        <textarea
          value={selectedAnswer}
          onChange={(e) => onAnswer(e.target.value)}
          placeholder="Type your answer here..."
          className="w-full bg-gray-700 text-white rounded-lg p-4 min-h-[150px] focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      );
    }

    if (question.type === 'coding') {
      return (
        <div className="space-y-6">
          {/* Problem Description */}
          {question.description && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Problem Description</h3>
              <p className="text-gray-300">{question.description}</p>
            </div>
          )}

          {/* Input Format */}
          {question.inputFormat && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Input Format</h3>
              <div className="bg-gray-900 p-4 rounded-lg">
                <p className="text-gray-300">{question.inputFormat}</p>
              </div>
            </div>
          )}

          {/* Output Format */}
          {question.outputFormat && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Output Format</h3>
              <div className="bg-gray-900 p-4 rounded-lg">
                <p className="text-gray-300">{question.outputFormat}</p>
              </div>
            </div>
          )}

          {/* Constraints */}
          {question.constraints && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Constraints</h3>
              <div className="bg-gray-900 p-4 rounded-lg">
                <p className="text-gray-300">{question.constraints}</p>
              </div>
            </div>
          )}

          {/* Sample Input */}
          {question.sampleInput && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Sample Input</h3>
              <pre className="bg-gray-900 p-4 rounded text-sm text-gray-300 overflow-x-auto">
                {question.sampleInput}
              </pre>
            </div>
          )}

          {/* Sample Output */}
          {question.sampleOutput && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Sample Output</h3>
              <pre className="bg-gray-900 p-4 rounded text-sm text-gray-300 overflow-x-auto">
                {question.sampleOutput}
              </pre>
            </div>
          )}

          {/* Expected Input/Output Explanation */}
          {question.expectedInputOutput && (
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">Expected Input/Output</h3>
              <div className="bg-blue-900/50 p-4 rounded-lg border border-blue-700/50">
                <p className="text-gray-300">{question.expectedInputOutput}</p>
              </div>
            </div>
          )}

          {/* Code Editor */}
          <div>
            <h3 className="text-lg font-semibold text-white mb-2">Your Solution</h3>
            <textarea
              value={codeAnswer}
              onChange={(e) => handleCodeChange(e.target.value)}
              placeholder="Write your code here..."
              className="w-full bg-gray-900 text-white rounded-lg p-4 font-mono min-h-[250px] focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          {/* Run Result Display */}
          {runResult && (
            <div className={`p-4 rounded-lg ${runResult.success ? 'bg-green-900/50 border border-green-700/50' : 'bg-red-900/50 border border-red-700/50'}`}>
              <h3 className="text-lg font-semibold mb-2 text-white">
                {runResult.success ? 'Success' : 'Error'}
              </h3>
              <pre className="text-gray-300 whitespace-pre-wrap">{runResult.output}</pre>
              {runResult.time && runResult.memory && (
                <div className="mt-2 text-sm text-gray-400">
                  Time: {runResult.time} | Memory: {runResult.memory}
                </div>
              )}
            </div>
          )}

          {/* Run and Test Buttons */}
          <div className="flex gap-3">
            <button
              className="px-4 py-2 bg-yellow-600 hover:bg-yellow-700 text-white rounded-lg transition-colors transform hover:scale-105 disabled:opacity-50"
              onClick={handleRunCode}
              disabled={isRunning}
            >
              {isRunning ? 'Running...' : 'Run Code'}
            </button>
            <button
              className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors transform hover:scale-105 disabled:opacity-50"
              onClick={handleRunTestCases}
              disabled={isRunning}
            >
              {isRunning ? 'Testing...' : 'Run Test Cases'}
            </button>
            <button
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors transform hover:scale-105"
              onClick={handleSaveAnswer}
            >
              Save Answer
            </button>
          </div>
        </div>
      );
    }

    return null;
  };

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <h2 className="text-xl font-bold text-white mb-4">{question.question}</h2>
      {renderQuestionContent()}
    </div>
  );
};

export default QuestionCard;