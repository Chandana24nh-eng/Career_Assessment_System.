import React, { useState, useEffect } from 'react';
import Timer from '../components/Timer';
import apiService from '../services/api';

const ScenarioHRInterviewScreen = ({ question, onAnswerChange, onSubmit, onTimeout, minWords = 150, maxWords = 250 }) => {
  const [answer, setAnswer] = useState('');
  const [wordCount, setWordCount] = useState(0);
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [mlScore, setMlScore] = useState(null);
  const [mlLabel, setMlLabel] = useState('');

  // HR questions get 2-3 minutes as specified
  const timeLimit = 3 * 60; // 3 minutes

  useEffect(() => {
    const words = answer.trim().split(/\s+/).filter(word => word.length > 0);
    setWordCount(words.length);
  }, [answer]);

  const handleAnswerChange = (e) => {
    const text = e.target.value;
    setAnswer(text);
    onAnswerChange(text);
  };

  const handleSubmit = async () => {
    if (wordCount < minWords) {
      alert(`Please write at least ${minWords} words. Current: ${wordCount} words.`);
      return;
    }

    if (wordCount > maxWords) {
      alert(`Please keep your answer under ${maxWords} words. Current: ${wordCount} words.`);
      return;
    }

    setIsSubmitted(true);

    // Submit to ML service for scoring
    try {
      const mlResponse = await apiService.request('/ml/hr-score', {
        method: 'POST',
        body: JSON.stringify({ answerText: answer })
      });

      setMlScore(mlResponse.score);
      setMlLabel(mlResponse.label);

      // Submit with ML score
      onSubmit({
        text: answer,
        mlScore: mlResponse.score,
        mlLabel: mlResponse.label
      });
    } catch (error) {
      console.error('Error scoring answer with ML:', error);
      // Fallback to submitting without ML score
      onSubmit(answer);
    }
  };

  const handleTimeout = async () => {
    if (answer.trim()) {
      // Even on timeout, try to submit with ML scoring if there's an answer
      try {
        const mlResponse = await apiService.request('/ml/hr-score', {
          method: 'POST',
          body: JSON.stringify({ answerText: answer })
        });

        setMlScore(mlResponse.score);
        setMlLabel(mlResponse.label);

        onSubmit({
          text: answer,
          mlScore: mlResponse.score,
          mlLabel: mlResponse.label
        });
      } catch (error) {
        console.error('Error scoring answer with ML:', error);
        onSubmit(answer);
      }
    } else {
      setIsSubmitted(true);
      onTimeout();
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-lg font-semibold text-gray-800">Scenario/HR Interview</h2>
          <p className="text-sm text-gray-600">Answer the question in detail (150-250 words)</p>
        </div>
        <Timer initialTime={timeLimit} onTimeout={handleTimeout} strictMode={true} />
      </div>

      <div className="mb-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">{question.question}</h3>

        <div className="mb-4">
          <textarea
            value={answer}
            onChange={handleAnswerChange}
            disabled={isSubmitted}
            className="w-full h-48 p-3 border border-gray-300 rounded-lg"
            placeholder="Type your answer here..."
          />
        </div>

        <div className="flex justify-between items-center">
          <div className={`text-sm ${wordCount < minWords ? 'text-red-600' : wordCount > maxWords ? 'text-red-600' : 'text-gray-600'}`}>
            Word count: {wordCount} / {minWords}-{maxWords}
          </div>
          {mlScore !== null && (
            <div className={`text-sm font-semibold ${mlLabel === 'Good' ? 'text-green-600' : mlLabel === 'Average' ? 'text-yellow-600' : 'text-red-600'}`}>
              ML Score: {mlScore.toFixed(1)}/10 ({mlLabel})
            </div>
          )}
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-600">Voice input:</span>
            <button className="px-3 py-1 bg-gray-200 rounded-lg text-sm">
              🎤 Record
            </button>
          </div>
        </div>
      </div>

      <div className="flex justify-end">
        <button
          onClick={handleSubmit}
          disabled={isSubmitted || wordCount < minWords || wordCount > maxWords}
          className={`px-4 py-2 rounded-lg ${
            isSubmitted || wordCount < minWords || wordCount > maxWords
              ? 'bg-gray-200 text-gray-500 cursor-not-allowed'
              : 'bg-blue-500 hover:bg-blue-600 text-white'
          }`}
        >
          Submit
        </button>
      </div>
    </div>
  );
};

export default ScenarioHRInterviewScreen;