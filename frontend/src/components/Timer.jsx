import React, { useState, useEffect } from 'react';

const Timer = ({ initialTime = 300, onTimeout, strictMode = false, globalMode = false }) => {
  const [timeLeft, setTimeLeft] = useState(initialTime);
  const [isActive, setIsActive] = useState(true); // Start immediately in strict mode

  useEffect(() => {
    let interval = null;
    if (isActive && timeLeft > 0) {
      interval = setInterval(() => {
        setTimeLeft(timeLeft => timeLeft - 1);
      }, 1000);
    } else if (timeLeft === 0) {
      setIsActive(false);
      if (onTimeout) onTimeout();
    }
    return () => clearInterval(interval);
  }, [isActive, timeLeft, onTimeout]);

  // Reset timer when initialTime changes (for new questions)
  useEffect(() => {
    setTimeLeft(initialTime);
    if (strictMode) {
      setIsActive(true); // Auto-start in strict mode
    }
  }, [initialTime, strictMode]);

  const formatTime = () => {
    const hours = Math.floor(timeLeft / 3600);
    const minutes = Math.floor((timeLeft % 3600) / 60);
    const seconds = timeLeft % 60;

    if (hours > 0) {
      return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }
    return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  };

  // Determine color based on time left
  const timeColor = timeLeft <= 30 ? 'text-red-600' : timeLeft <= 60 ? 'text-yellow-600' : 'text-gray-800';

  return (
    <div className="timer">
      <div className={`text-xl font-bold ${timeColor}`}>{formatTime()}</div>
      {strictMode && (
        <div className="mt-1 text-xs text-gray-500">No pause</div>
      )}
      {globalMode && (
        <div className="mt-1 text-xs text-gray-500">Global timer</div>
      )}
    </div>
  );
};

export default Timer;