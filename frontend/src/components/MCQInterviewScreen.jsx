import React, { useState, useEffect } from 'react';
import Timer from '../components/Timer';

const MCQInterviewScreen = ({ question, onAnswerChange, onNext, onSkip, difficulty, onTimeout }) => {
  const [selectedOption, setSelectedOption] = useState('');
  const [isSubmitted, setIsSubmitted] = useState(false);

  // Calculate time limit based on difficulty
  const getTimeLimit = (diff) => {
    switch(diff) {
      case 'easy': return 45;   // 45 seconds
      case 'medium': return 60; // 60 seconds
      case 'hard': return 90;   // 90 seconds
      default: return 60;
    }
  };

  const timeLimit = getTimeLimit(difficulty || 'medium');

  useEffect(() => {
    // Reset when question changes
    setSelectedOption('');
    setIsSubmitted(false);
  }, [question]);

  const handleOptionChange = (option) => {
    if (!isSubmitted) {
      setSelectedOption(option);
      onAnswerChange(option);
    }
  };

  const handleNext = () => {
    setIsSubmitted(true);
    onNext();
  };

  const handleSkip = () => {
    setSelectedOption('');
    onAnswerChange('');
    setIsSubmitted(true);
    onSkip();
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-lg font-semibold text-gray-800">MCQ Interview</h2>
          <p className="text-sm text-gray-600">Difficulty: {difficulty || 'medium'}</p>
        </div>
        <Timer initialTime={timeLimit} onTimeout={onTimeout} strictMode={true} />
      </div>

      <div className="mb-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">{question.question}</h3>

        <div className="space-y-3">
          {question.options?.map((option, index) => (
            <div
              key={index}
              className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                selectedOption === option
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-300 hover:border-gray-400'
              } ${isSubmitted ? 'cursor-not-allowed' : ''}`}
              onClick={() => handleOptionChange(option)}
            >
              <label className="flex items-center cursor-pointer">
                <input
                  type="radio"
                  name="mcq-option"
                  value={option}
                  checked={selectedOption === option}
                  onChange={() => handleOptionChange(option)}
                  disabled={isSubmitted}
                  className="mr-3"
                />
                <span className={`${isSubmitted ? 'opacity-75' : ''}`}>{option}</span>
              </label>
            </div>
          ))}
        </div>
      </div>

      <div className="flex justify-between">
        <button
          onClick={handleSkip}
          disabled={isSubmitted}
          className={`px-4 py-2 rounded-lg ${
            isSubmitted
              ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
              : 'bg-yellow-500 hover:bg-yellow-600 text-white'
          }`}
        >
          Skip
        </button>
        <button
          onClick={handleNext}
          disabled={!selectedOption || isSubmitted}
          className={`px-4 py-2 rounded-lg ${
            !selectedOption || isSubmitted
              ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
              : 'bg-blue-500 hover:bg-blue-600 text-white'
          }`}
        >
          Next
        </button>
      </div>
    </div>
  );
};

export default MCQInterviewScreen;