import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import SkillChip from '../components/SkillChip';
import { skillService } from '../services/skillService';
import { assessmentService } from '../services/assessmentService';
import apiService from '../services/api';

const SelectSkillsPage = () => {
  const [skills, setSkills] = useState([]);
  const [selectedSkills, setSelectedSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const selectedJobRoleString = localStorage.getItem('selectedJobRole') || '';
  let selectedJobRole = selectedJobRoleString;
  let selectedJobRoleName = selectedJobRoleString;

  try {
    const jobRoleObj = JSON.parse(selectedJobRoleString);
    if (typeof jobRoleObj === 'object' && jobRoleObj.job_role_name) {
      selectedJobRoleName = jobRoleObj.job_role_name;
    }
  } catch (e) {
    // If it's not JSON, treat as a string
    selectedJobRoleName = selectedJobRoleString;
  }

  const selectedCategory = localStorage.getItem('selectedCategory') || 'Technical';
  const assessmentType = localStorage.getItem('assessmentType') || 'technical';
  const track = localStorage.getItem('track') || 'both';

  useEffect(() => {
    const fetchSkills = async () => {
      try {
        setLoading(true);
        // Check if job role is selected
        if (!selectedJobRoleName) {
          setError('No job role selected. Please go back and select a job role.');
          setLoading(false);
          return;
        }

        const data = await skillService.getSkills(selectedJobRoleString, selectedCategory);
        console.log('Skills data received:', data); // Debug log
        setSkills(data);
      } catch (err) {
        console.error('Error fetching skills:', err); // Debug log
        setError('Failed to load skills. Please try again.');
      } finally {
        setLoading(false);
      }
    };

    fetchSkills();
  }, [selectedJobRoleString]);

  const handleSkillToggle = (skillName) => {
    setSelectedSkills(prev => {
      if (prev.includes(skillName)) {
        return prev.filter(skill => skill !== skillName);
      } else {
        return [...prev, skillName];
      }
    });
  };

  const handleStartAssessment = async () => {
    if (selectedSkills.length === 0) {
      setError('Please select at least one skill to continue.');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      // Get user ID from localStorage
      let userId = 'user123'; // Default user ID
      try {
        const user = JSON.parse(localStorage.getItem('user') || '{}');
        userId = user.id || userId;
      } catch (e) {
        console.warn('Could not parse user from localStorage');
      }

      const isTechnical = selectedCategory.toLowerCase() === 'technical';
      const resolvedAssessmentType = isTechnical ? 'technical' : 'soft-skills';
      const resolvedTrack = isTechnical ? 'technical' : 'nonTechnical';

      // Persist selected skills & track settings cleanly; clear any stale assessmentId
      localStorage.setItem('selectedSkills', JSON.stringify(selectedSkills));
      localStorage.setItem('assessmentType', resolvedAssessmentType);
      localStorage.setItem('track', resolvedTrack);
      localStorage.removeItem('assessmentId');

      console.log('Generating assessment with:', {
        userId,
        jobRole: selectedJobRoleName,
        selectedSkills,
        assessmentType: resolvedAssessmentType,
        track: resolvedTrack
      });

      // Generate assessment questions
      const response = await assessmentService.generateQuestions(
        userId,
        selectedJobRoleName,
        selectedSkills,
        !isTechnical
      );

      console.log('Assessment generation response:', response);

      if (response.error) {
        throw new Error(response.error);
      }

      if (!response.assessmentId) {
        throw new Error('No assessment ID received');
      }

      // Store assessment ID in localStorage
      localStorage.setItem('assessmentId', response.assessmentId);

      // Navigate directly to assessment page
      if (isTechnical) {
        navigate('/technical-assessment');
      } else {
        navigate('/non-technical-assessment');
      }
    } catch (err) {
      console.error('Error starting assessment:', err);
      setError('Failed to start assessment: ' + (err.message || 'Unknown error'));
      setLoading(false);
    }
  };

  if (loading) return <Loader message="Loading skills..." />;

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold mb-2" style={{ color: '#1A1A1E' }}>
          Select Skills for {selectedJobRoleName}
        </h1>
        <p className="text-lg" style={{ color: '#5E5E61' }}>
          Choose the skills you want to be assessed on
        </p>
      </div>

      {error && (
        <div className="rounded-lg p-4 mb-6 text-center" style={{ backgroundColor: 'rgba(231, 76, 60, 0.1)', border: '1px solid #E74C3C', color: '#C0392B' }}>
          {error}
        </div>
      )}

      <div className="rounded-lg p-6 mb-8" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <h2 className="text-2xl font-semibold mb-6" style={{ color: '#1A1A1E' }}>Available Skills</h2>
        <div className="flex flex-wrap gap-3">
          {skills && skills.length > 0 ? (
            skills.map((skill, index) => (
              <SkillChip
                key={index}
                skill={skill.displayName || skill.name.replace(/_/g, ' ')}
                isSelected={selectedSkills.includes(skill.name)}
                onClick={() => handleSkillToggle(skill.name)}
              />
            ))
          ) : (
            <p style={{ color: '#5E5E61' }}>No skills available for this job role.</p>
          )}
        </div>
      </div>

      <div className="text-center">
        <button
          onClick={handleStartAssessment}
          disabled={selectedSkills.length === 0 || loading}
          className="px-8 py-4 rounded-lg font-semibold text-lg transition shadow-lg transform hover:scale-105 disabled:opacity-50"
          style={{
            background: selectedSkills.length > 0
              ? 'linear-gradient(90deg, #6C63FF, #A8A2FF)'
              : 'linear-gradient(90deg, #B0A8FF, #D0CCFF)',
            color: '#FFFFFF'
          }}
        >
          Start {selectedCategory} Assessment for {selectedJobRoleName} →
        </button>
      </div>
    </div>
  );
};

export default SelectSkillsPage;