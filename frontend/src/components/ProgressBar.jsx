import React from 'react';

const ProgressBar = ({ currentRound, totalRounds = 4 }) => {
  const rounds = Array.from({ length: totalRounds }, (_, i) => i + 1);

  return (
    <div className="progress-bar w-full mb-8">
      <div className="flex justify-between items-center mb-2">
        {rounds.map((round) => (
          <div key={round} className="flex flex-col items-center">
            <div
              className={`w-10 h-10 rounded-full flex items-center justify-center ${
                round <= currentRound
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-200 text-gray-500'
              }`}
            >
              {round}
            </div>
            <span className="text-xs mt-1 text-gray-600">
              {round === 1 && 'Intro'}
              {round === 2 && 'Questions'}
              {round === 3 && 'Assessment'}
              {round === 4 && 'Results'}
            </span>
          </div>
        ))}
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className="bg-blue-500 h-2 rounded-full transition-all duration-300"
          style={{ width: `${(currentRound / totalRounds) * 100}%` }}
        ></div>
      </div>
    </div>
  );
};

export default ProgressBar;