import React, { createContext, useContext, useState } from 'react';

const AssessmentContext = createContext();

export const AssessmentProvider = ({ children }) => {
  const [assessmentData, setAssessmentData] = useState({
    category: '',
    jobRole: '',
    selectedSkills: [],
    assessmentId: '',
    answers: {},
    timeTracking: {
      easy: 0,
      medium: 0,
      advanced: 0,
      codingTasks: 0,
      softSkills: 0
    }
  });

  const updateAssessmentData = (data) => {
    setAssessmentData(prev => ({
      ...prev,
      ...data
    }));
  };

  const resetAssessment = () => {
    setAssessmentData({
      category: '',
      jobRole: '',
      selectedSkills: [],
      assessmentId: '',
      answers: {},
      timeTracking: {
        easy: 0,
        medium: 0,
        advanced: 0,
        codingTasks: 0,
        softSkills: 0
      }
    });
  };

  return (
    <AssessmentContext.Provider value={{
      assessmentData,
      updateAssessmentData,
      resetAssessment
    }}>
      {children}
    </AssessmentContext.Provider>
  );
};

export const useAssessment = () => {
  const context = useContext(AssessmentContext);
  if (!context) {
    throw new Error('useAssessment must be used within an AssessmentProvider');
  }
  return context;
};