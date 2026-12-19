import React from 'react';

const SkillChip = ({ skill, isSelected, onClick, showProgress = false, proficiency = 0 }) => {
  return (
    <div
      onClick={onClick}
      className="relative cursor-pointer rounded-full px-4 py-2 m-1 transition-all duration-200"
      style={{
        backgroundColor: isSelected ? '#6C63FF' : '#F0F0F0',
        color: isSelected ? '#FFFFFF' : '#1A1A1E',
        border: isSelected ? '2px solid #6C63FF' : '2px solid #E2E2E6',
        boxShadow: isSelected ? '0 4px 6px rgba(108, 99, 255, 0.1)' : 'none'
      }}
      onMouseEnter={(e) => {
        if (!isSelected) {
          e.currentTarget.style.backgroundColor = '#E2E2E6';
        }
      }}
      onMouseLeave={(e) => {
        if (!isSelected) {
          e.currentTarget.style.backgroundColor = '#F0F0F0';
        }
      }}
    >
      <div className="flex items-center">
        <span>{skill}</span>
        {showProgress && (
          <div className="ml-2 w-6 h-6">
            <svg viewBox="0 0 36 36" className="circular-chart">
              <path className="circle-bg"
                d="M18 2.0845
                  a 15.9155 15.9155 0 0 1 0 31.831
                  a 15.9155 15.9155 0 0 1 0 -31.831"
                fill="none"
                stroke="#eee"
                strokeWidth="3"
              />
              <path className="circle"
                d="M18 2.0845
                  a 15.9155 15.9155 0 0 1 0 31.831
                  a 15.9155 15.9155 0 0 1 0 -31.831"
                fill="none"
                stroke={proficiency > 70 ? "#48bb78" : proficiency > 40 ? "#ecc94b" : "#e53e3e"}
                strokeWidth="3"
                strokeDasharray={`${proficiency}, 100`}
              />
              <text x="18" y="20.35" className="percentage text-xs" fill="white" fontSize="8" textAnchor="middle" dy=".3em">
                {proficiency}%
              </text>
            </svg>
          </div>
        )}
      </div>
    </div>
  );
};

export default SkillChip;