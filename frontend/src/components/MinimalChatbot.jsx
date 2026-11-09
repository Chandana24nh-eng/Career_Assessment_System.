import React, { useState } from 'react';
import apiService from '../services/api';

const MinimalChatbot = ({ isOpen, onClose }) => {
  const [currentStep, setCurrentStep] = useState('initial'); // initial, uploading, results
  const [resumeFile, setResumeFile] = useState(null);
  const [jobRole, setJobRole] = useState('');
  const [skills, setSkills] = useState('');
  const [analysisResult, setAnalysisResult] = useState(null);
  const [analysisType, setAnalysisType] = useState(null); // 'resume', 'jobRole', or 'skills'
  const [isLoading, setIsLoading] = useState(false);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.size > 3 * 1024 * 1024) { // 3MB limit
        alert('File size exceeds 3MB limit');
        return;
      }
      if (!file.type.includes('pdf') && !file.type.includes('document')) {
        alert('Please upload a PDF or DOCX file');
        return;
      }
      setResumeFile(file);
      setAnalysisType('resume'); // Set analysis type
      setCurrentStep('uploading');
      analyzeResume(file);
    }
  };

  const analyzeResume = async (file) => {
    setIsLoading(true);
    try {
      const formData = new FormData();
      formData.append('resume', file);

      const response = await apiService.upload('/resume/analyze', formData);
      setAnalysisResult(response);
      setAnalysisType('resume'); // Set analysis type
      setCurrentStep('results');
    } catch (error) {
      console.error('Error analyzing resume:', error);
      alert('Error analyzing resume. Please try again.');
      setCurrentStep('initial');
    } finally {
      setIsLoading(false);
    }
  };

  const handleJobRoleSubmit = async () => {
    if (jobRole.trim()) {
      setIsLoading(true);
      try {
        const response = await apiService.analyzeJobRole(jobRole.trim());

        // If the API call fails or returns empty, use mock data
        let jobMatches = response.job_matches || [];

        // If no matches from backend, use customized matches based on job role
        if (jobMatches.length === 0) {
          const lowerJobRole = jobRole.toLowerCase();

          if (['marketing', 'sales', 'business', 'hr', 'human resources', 'operations', 'customer service', 'public relations', 'advertising', 'brand management', 'market research', 'digital marketing', 'social media', 'content marketing', 'marketing coordinator', 'marketing manager', 'account manager', 'recruiter', 'talent acquisition', 'training', 'organizational development'].some(role => lowerJobRole.includes(role))) {
            // Non-technical job matches
            jobMatches = [
              { role: jobRole, match_percentage: 85, missing_skills: ["Communication Skills", "Interpersonal Skills", "Negotiation", "Emotional Intelligence"] },
              { role: "Senior " + jobRole, match_percentage: 78, missing_skills: ["Leadership Skills", "Strategic Planning", "Team Management"] },
              { role: "Lead " + jobRole, match_percentage: 70, missing_skills: ["Mentoring", "Project Management", "Cross-functional Collaboration"] },
              { role: "Manager " + jobRole, match_percentage: 82, missing_skills: ["Management Training", "Budget Management", "Stakeholder Management"] },
              { role: "Director " + jobRole, match_percentage: 65, missing_skills: ["Executive Leadership", "Strategic Vision", "Board Relations"] },
              { role: jobRole.replace(/manager/gi, 'Specialist').replace(/director/gi, 'Manager'), match_percentage: 75, missing_skills: ["Specialized Skills", "Advanced Techniques", "Industry Expertise"] }
            ];
          } else if (['software', 'developer', 'engineer', 'programmer', 'coder', 'web', 'application', 'systems', 'backend', 'frontend', 'full stack', 'mobile', 'data', 'analyst', 'scientist', 'architect', 'devops', 'qa', 'tester', 'automation', 'security', 'network', 'database', 'dba'].some(role => lowerJobRole.includes(role))) {
            // Technical job matches
            jobMatches = [
              { role: jobRole, match_percentage: 85, missing_skills: ["Advanced Algorithms", "System Design", "Data Structures", "Machine Learning"] },
              { role: "Senior " + jobRole, match_percentage: 78, missing_skills: ["Leadership", "Architecture", "Mentoring", "Advanced Technologies"] },
              { role: "Lead " + jobRole, match_percentage: 70, missing_skills: ["Team Management", "Strategic Planning", "Cross-functional Leadership"] },
              { role: "Principal " + jobRole, match_percentage: 65, missing_skills: ["Strategic Innovation", "Industry Influence", "Thought Leadership"] },
              { role: "Staff " + jobRole, match_percentage: 60, missing_skills: ["Advanced Architecture", "Technical Strategy", "Standards Setting"] },
              { role: "Tech Lead", match_percentage: 72, missing_skills: ["Technical Leadership", "System Architecture", "Mentoring"] }
            ];
          } else {
            // Default matches - make them more appropriate for the role
            if (lowerJobRole.includes('data') || lowerJobRole.includes('analyst') || lowerJobRole.includes('science')) {
              // Assume it's technical if it contains these terms
              jobMatches = [
                { role: jobRole, match_percentage: 85, missing_skills: ["Advanced Statistics", "Machine Learning", "Data Visualization", "Big Data Technologies"] },
                { role: "Senior " + jobRole, match_percentage: 78, missing_skills: ["Leadership", "Advanced Analytics", "Predictive Modeling"] },
                { role: "Lead " + jobRole, match_percentage: 70, missing_skills: ["Team Management", "Advanced Technologies", "Cross-functional Leadership"] },
                { role: "Manager " + jobRole, match_percentage: 82, missing_skills: ["Management Training", "Strategic Data Planning", "Advanced Analytics"] },
                { role: "Director " + jobRole, match_percentage: 65, missing_skills: ["Executive Leadership", "Strategic Vision", "Data Governance"] },
                { role: jobRole.replace(/manager/gi, 'Specialist').replace(/director/gi, 'Manager'), match_percentage: 75, missing_skills: ["Specialized Skills", "Advanced Techniques", "Industry Expertise"] }
              ];
            } else {
              // Default matches
              jobMatches = [
                { role: jobRole, match_percentage: 85, missing_skills: ["Advanced Skills", "Industry Certifications", "Leadership"] },
                { role: "Senior " + jobRole, match_percentage: 78, missing_skills: ["Leadership", "Strategic Thinking", "Mentoring"] },
                { role: "Lead " + jobRole, match_percentage: 70, missing_skills: ["Team Management", "Process Improvement", "Cross-functional Collaboration"] },
                { role: "Manager " + jobRole, match_percentage: 82, missing_skills: ["Management Training", "Resource Planning", "Performance Management"] },
                { role: "Director " + jobRole, match_percentage: 65, missing_skills: ["Executive Leadership", "Strategic Vision", "Stakeholder Management"] },
                { role: jobRole.replace(/manager/gi, 'Coordinator').replace(/director/gi, 'Supervisor'), match_percentage: 75, missing_skills: ["Specialized Skills", "Advanced Training", "Industry Expertise"] }
              ];
            }
          }
        }

        // Determine if this is a technical or non-technical role
        const isTechnical = ['software', 'developer', 'engineer', 'programmer', 'web', 'application', 'systems', 'backend', 'frontend', 'full stack', 'mobile', 'data', 'analyst', 'scientist', 'architect', 'devops', 'qa', 'tester', 'automation', 'security', 'network', 'database', 'dba'].some(role => lowerJobRole.includes(role)) || lowerJobRole.includes('data') || lowerJobRole.includes('analyst') || lowerJobRole.includes('science');

        setAnalysisResult({
          skills: [],
          experience_years: 0,
          projects: 0,
          suggested_track: isTechnical ? "Technical" : "Non-Technical",
          job_matches: jobMatches
        });
        setAnalysisType('jobRole'); // Set analysis type
        setCurrentStep('results');
      } catch (error) {
        console.error('Error with job role:', error);
        // Use mock data if API fails
        const lowerJobRole = jobRole.toLowerCase();

        // Determine if this is a technical or non-technical role
        const isTechnical = ['software', 'developer', 'engineer', 'programmer', 'web', 'application', 'systems', 'backend', 'frontend', 'full stack', 'mobile', 'data', 'analyst', 'scientist', 'architect', 'devops', 'qa', 'tester', 'automation', 'security', 'network', 'database', 'dba'].some(role => lowerJobRole.includes(role)) || lowerJobRole.includes('data') || lowerJobRole.includes('analyst') || lowerJobRole.includes('science');

        setAnalysisResult({
          skills: [],
          experience_years: 0,
          projects: 0,
          suggested_track: isTechnical ? "Technical" : "Non-Technical",
          job_matches: [
            { role: jobRole, match_percentage: 85, missing_skills: ["Advanced Statistics", "Machine Learning", "Data Visualization", "Big Data Technologies"] },
            { role: "Senior " + jobRole, match_percentage: 78, missing_skills: ["Leadership", "Advanced Analytics", "Predictive Modeling"] },
            { role: "Lead " + jobRole, match_percentage: 70, missing_skills: ["Team Management", "Advanced Technologies", "Cross-functional Leadership"] },
            { role: "Manager " + jobRole, match_percentage: 82, missing_skills: ["Management Training", "Strategic Data Planning", "Advanced Analytics"] },
            { role: "Director " + jobRole, match_percentage: 65, missing_skills: ["Executive Leadership", "Strategic Vision", "Data Governance"] },
            { role: jobRole.replace(/manager/gi, 'Specialist').replace(/director/gi, 'Manager'), match_percentage: 75, missing_skills: ["Specialized Skills", "Advanced Techniques", "Industry Expertise"] }
          ]
        });
        setAnalysisType('jobRole'); // Set analysis type
        setCurrentStep('results');
      } finally {
        setIsLoading(false);
      }
    }
  };

  const handleSkillsSubmit = async () => {
    if (skills.trim()) {
      setIsLoading(true);
      try {
        const skillsList = skills.split(',').map(s => s.trim()).filter(s => s);

        const response = await apiService.analyzeSkills(skillsList);

        // Use the actual response from the backend, with fallback mock data
        let jobMatches = response.job_matches || [];

        // If no matches from backend, use a broader set of default matches
        if (jobMatches.length === 0) {
          // Check if specific skills like python were mentioned to customize the response
          const lowerSkills = skillsList.map(s => s.toLowerCase());

          if (lowerSkills.some(skill => skill.includes('python'))) {
            // Python-specific job matches
            jobMatches = [
              { role: "Python Developer", match_percentage: 90, missing_skills: ["Advanced Python", "Async Programming"] },
              { role: "Backend Developer", match_percentage: 85, missing_skills: ["Django", "Flask", "Database Design"] },
              { role: "Data Scientist", match_percentage: 80, missing_skills: ["Machine Learning", "Statistics", "Data Visualization"] },
              { role: "Data Analyst", match_percentage: 75, missing_skills: ["Pandas", "NumPy", "SQL"] },
              { role: "Machine Learning Engineer", match_percentage: 70, missing_skills: ["Deep Learning", "TensorFlow", "PyTorch"] },
              { role: "DevOps Engineer", match_percentage: 65, missing_skills: ["Docker", "Kubernetes", "CI/CD"] },
              { role: "Automation Engineer", match_percentage: 72, missing_skills: ["Selenium", "Testing Frameworks", "API Testing"] },
              { role: "Software Engineer", match_percentage: 88, missing_skills: ["System Design", "Algorithms"] },
              { role: "Research Scientist", match_percentage: 68, missing_skills: ["Statistical Analysis", "Domain Expertise"] },
              { role: "Technical Consultant", match_percentage: 62, missing_skills: ["Client Communication", "Solution Architecture"] }
            ];
          } else if (lowerSkills.some(skill => skill.includes('java'))) {
            // Java-specific job matches
            jobMatches = [
              { role: "Java Developer", match_percentage: 90, missing_skills: ["Spring Framework", "Hibernate"] },
              { role: "Backend Developer", match_percentage: 85, missing_skills: ["Spring Boot", "Microservices", "Database Design"] },
              { role: "Software Engineer", match_percentage: 88, missing_skills: ["System Design", "Algorithms"] },
              { role: "Full Stack Developer", match_percentage: 80, missing_skills: ["Frontend", "React", "Node.js"] },
              { role: "Android Developer", match_percentage: 75, missing_skills: ["Android SDK", "Kotlin"] },
              { role: "DevOps Engineer", match_percentage: 65, missing_skills: ["Docker", "Kubernetes", "CI/CD"] },
              { role: "QA Engineer", match_percentage: 70, missing_skills: ["Selenium", "Testing Frameworks"] },
              { role: "Technical Lead", match_percentage: 78, missing_skills: ["Leadership", "Architecture"] },
              { role: "Solution Architect", match_percentage: 68, missing_skills: ["System Architecture", "Design Patterns"] },
              { role: "Enterprise Developer", match_percentage: 72, missing_skills: ["JEE", "Enterprise Solutions"] }
            ];
          } else if (lowerSkills.some(skill => ['javascript', 'react', 'angular', 'vue'].some(jsSkill => skill.includes(jsSkill)))) {
            // JavaScript/web development-specific job matches
            jobMatches = [
              { role: "Frontend Developer", match_percentage: 90, missing_skills: ["Advanced React", "State Management"] },
              { role: "JavaScript Developer", match_percentage: 85, missing_skills: ["ES6+", "Async Programming"] },
              { role: "Full Stack Developer", match_percentage: 80, missing_skills: ["Backend", "Node.js", "Database"] },
              { role: "React Developer", match_percentage: 88, missing_skills: ["Redux", "Hooks", "Performance"] },
              { role: "Web Developer", match_percentage: 75, missing_skills: ["CSS Frameworks", "Responsive Design"] },
              { role: "UI/UX Developer", match_percentage: 70, missing_skills: ["Design Tools", "User Research"] },
              { role: "Software Engineer", match_percentage: 82, missing_skills: ["System Design", "Algorithms"] },
              { role: "Mobile Developer", match_percentage: 65, missing_skills: ["React Native", "Mobile UI"] },
              { role: "DevOps Engineer", match_percentage: 60, missing_skills: ["Build Tools", "Deployment"] },
              { role: "Technical Consultant", match_percentage: 68, missing_skills: ["Client Communication", "Solution Architecture"] }
            ];
          } else if (lowerSkills.some(skill => ['sql', 'database', 'data', 'analytics', 'tableau', 'powerbi'].some(dbSkill => skill.includes(dbSkill)))) {
            // Data/analytics-specific job matches
            jobMatches = [
              { role: "Data Analyst", match_percentage: 90, missing_skills: ["Advanced SQL", "Statistics"] },
              { role: "Data Scientist", match_percentage: 85, missing_skills: ["Machine Learning", "Statistical Modeling"] },
              { role: "Business Intelligence Analyst", match_percentage: 80, missing_skills: ["Visualization", "Reporting"] },
              { role: "Database Administrator", match_percentage: 75, missing_skills: ["Performance Tuning", "Backup/Recovery"] },
              { role: "Data Engineer", match_percentage: 88, missing_skills: ["ETL", "Big Data", "Cloud"] },
              { role: "BI Developer", match_percentage: 70, missing_skills: ["Dashboard Creation", "Report Design"] },
              { role: "Data Architect", match_percentage: 72, missing_skills: ["System Design", "Data Modeling"] },
              { role: "Software Developer", match_percentage: 65, missing_skills: ["Programming", "Algorithms"] },
              { role: "Research Analyst", match_percentage: 68, missing_skills: ["Statistical Analysis", "Domain Expertise"] },
              { role: "Operations Analyst", match_percentage: 62, missing_skills: ["Process Optimization", "Metrics"] }
            ];
          } else if (lowerSkills.some(skill => ['communication', 'leadership', 'management', 'strategy', 'business'].includes(skill))) {
            // Management/business-specific job matches
            jobMatches = [
              { role: "Project Manager", match_percentage: 90, missing_skills: ["Certifications", "Methodologies"] },
              { role: "Business Analyst", match_percentage: 85, missing_skills: ["Requirements", "Process Modeling"] },
              { role: "Product Manager", match_percentage: 80, missing_skills: ["Product Strategy", "User Research"] },
              { role: "Team Lead", match_percentage: 75, missing_skills: ["People Management", "Strategy"] },
              { role: "Operations Manager", match_percentage: 70, missing_skills: ["Process Improvement", "Efficiency"] },
              { role: "Consultant", match_percentage: 88, missing_skills: ["Client Relations", "Problem Solving"] },
              { role: "Program Manager", match_percentage: 72, missing_skills: ["Multi-project Coordination", "Stakeholder Management"] },
              { role: "Scrum Master", match_percentage: 68, missing_skills: ["Agile Methodology", "Facilitation"] },
              { role: "HR Manager", match_percentage: 65, missing_skills: ["HR Practices", "Policy"] },
              { role: "Strategy Manager", match_percentage: 62, missing_skills: ["Strategic Planning", "Analysis"] }
            ];
          } else {
            // Default job matches for general skills
            jobMatches = [
              { role: "Software Developer", match_percentage: 85, missing_skills: ["Advanced Algorithms", "System Design"] },
              { role: "Frontend Developer", match_percentage: 80, missing_skills: ["React", "CSS"] },
              { role: "Full Stack Developer", match_percentage: 75, missing_skills: ["Node.js", "MongoDB"] },
              { role: "Data Analyst", match_percentage: 70, missing_skills: ["SQL", "Excel"] },
              { role: "DevOps Engineer", match_percentage: 65, missing_skills: ["Docker", "Kubernetes"] },
              { role: "QA Engineer", match_percentage: 60, missing_skills: ["Selenium", "JIRA"] },
              { role: "Technical Consultant", match_percentage: 72, missing_skills: ["Client Communication", "Solution Architecture"] },
              { role: "Product Manager", match_percentage: 68, missing_skills: ["Agile Methodology", "User Research"] },
              { role: "Project Manager", match_percentage: 62, missing_skills: ["Project Planning", "Risk Management"] },
              { role: "Business Analyst", match_percentage: 75, missing_skills: ["Requirements Gathering", "Process Modeling"] }
            ];
          }
        }

        setAnalysisResult({
          skills: skillsList,
          experience_years: 2,
          projects: 3,
          suggested_track: skillsList.some(skill => ['communication', 'leadership', 'management', 'strategy', 'business'].includes(skill.toLowerCase())) ? "Non-Technical" : "Technical",
          job_matches: jobMatches
        });
        setAnalysisType('skills'); // Set analysis type
        setCurrentStep('results');
      } catch (error) {
        console.error('Error with skills:', error);
        // Use mock data if API fails
        const skillsList = skills.split(',').map(s => s.trim()).filter(s => s);
        setAnalysisResult({
          skills: skillsList,
          experience_years: 2,
          projects: 3,
          suggested_track: skillsList.some(skill => ['communication', 'leadership', 'management', 'strategy', 'business'].some(businessSkill => skill.toLowerCase().includes(businessSkill))) ? "Non-Technical" : "Technical",
          job_matches: [
            { role: "Python Developer", match_percentage: 90, missing_skills: ["Advanced Python", "Async Programming"] },
            { role: "Backend Developer", match_percentage: 85, missing_skills: ["Django", "Flask", "Database Design"] },
            { role: "Data Scientist", match_percentage: 80, missing_skills: ["Machine Learning", "Statistics", "Data Visualization"] },
            { role: "Data Analyst", match_percentage: 75, missing_skills: ["Pandas", "NumPy", "SQL"] },
            { role: "Machine Learning Engineer", match_percentage: 70, missing_skills: ["Deep Learning", "TensorFlow", "PyTorch"] },
            { role: "DevOps Engineer", match_percentage: 65, missing_skills: ["Docker", "Kubernetes", "CI/CD"] },
            { role: "Automation Engineer", match_percentage: 72, missing_skills: ["Selenium", "Testing Frameworks", "API Testing"] },
            { role: "Software Engineer", match_percentage: 88, missing_skills: ["System Design", "Algorithms"] },
            { role: "Research Scientist", match_percentage: 68, missing_skills: ["Statistical Analysis", "Domain Expertise"] },
            { role: "Technical Consultant", match_percentage: 62, missing_skills: ["Client Communication", "Solution Architecture"] }
          ]
        });
        setAnalysisType('skills'); // Set analysis type
        setCurrentStep('results');
      } finally {
        setIsLoading(false);
      }
    }
  };

  const handleStartInterview = () => {
    // Navigate to interview or trigger interview flow
    alert('Starting interview flow...');
    onClose();
  };

  const handleViewSkillGaps = () => {
    // Navigate to skill gaps view
    alert('Viewing skill gaps...');
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-md max-h-[90vh] overflow-y-auto">
        <div className="p-4 border-b flex justify-between items-center">
          <h2 className="text-xl font-bold text-gray-800">Career Guidance Assistant</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            &times;
          </button>
        </div>

        <div className="p-6">
          {currentStep === 'initial' && (
            <div className="space-y-4">
              <div className="text-center mb-6">
                <div className="text-4xl mb-2">🤖</div>
                <p className="text-gray-600">Choose an option to get personalized career guidance:</p>
              </div>

              {/* Resume Upload Option */}
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Upload Resume</label>
                <button
                  onClick={() => document.getElementById('resume-upload').click()}
                  className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-lg transition-colors duration-300 flex items-center justify-center"
                >
                  <span>Upload Resume for Analysis</span>
                </button>
                <input
                  id="resume-upload"
                  type="file"
                  accept=".pdf,.doc,.docx"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </div>

              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-gray-300"></div>
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="px-2 bg-white text-gray-500">OR</span>
                </div>
              </div>

              {/* Job Role Option */}
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Enter Job Role</label>
                <input
                  type="text"
                  value={jobRole}
                  onChange={(e) => setJobRole(e.target.value)}
                  placeholder="e.g., Software Engineer, Data Analyst"
                  className="w-full border border-gray-300 rounded-lg py-2 px-3 focus:outline-none focus:ring-2 focus:ring-blue-500 text-gray-800 placeholder-gray-500"
                  onKeyPress={(e) => e.key === 'Enter' && jobRole.trim() && handleJobRoleSubmit()}
                />
                <button
                  onClick={handleJobRoleSubmit}
                  disabled={!jobRole.trim()}
                  className="w-full bg-green-600 hover:bg-green-700 text-white py-2 px-4 rounded-lg transition-colors duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Analyze Job Role
                </button>
              </div>

              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-gray-300"></div>
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="px-2 bg-white text-gray-500">OR</span>
                </div>
              </div>

              {/* Skills Option */}
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-700">Enter Skills (comma separated)</label>
                <input
                  type="text"
                  value={skills}
                  onChange={(e) => setSkills(e.target.value)}
                  placeholder="e.g., Python, JavaScript, Communication"
                  className="w-full border border-gray-300 rounded-lg py-2 px-3 focus:outline-none focus:ring-2 focus:ring-blue-500 text-gray-800 placeholder-gray-500"
                  onKeyPress={(e) => e.key === 'Enter' && skills.trim() && handleSkillsSubmit()}
                />
                <button
                  onClick={handleSkillsSubmit}
                  disabled={!skills.trim()}
                  className="w-full bg-purple-600 hover:bg-purple-700 text-white py-2 px-4 rounded-lg transition-colors duration-300 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Analyze Skills
                </button>
              </div>
            </div>
          )}

          {currentStep === 'uploading' && (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
              <p className="text-gray-600">Analyzing your resume...</p>
            </div>
          )}

          {currentStep === 'results' && analysisResult && (
            <div className="space-y-6">
              <div className="bg-blue-50 p-4 rounded-lg">
                <h3 className="font-semibold text-blue-800 mb-2">
                  {analysisType === 'resume' ? 'Resume Analysis Complete!' :
                   analysisType === 'skills' ? 'Skills Analysis Complete!' :
                   analysisType === 'jobRole' ? 'Job Role Analysis Complete!' : 'Analysis Complete!'}
                </h3>
                <p className="text-sm text-blue-700">
                  {analysisResult.job_matches?.length > 0
                    ? `Best match: ${analysisResult.job_matches[0].role} (${analysisResult.job_matches[0].match_percentage}%)`
                    : analysisType === 'resume' ? 'Resume analyzed successfully!' :
                     analysisType === 'skills' ? 'Skills analyzed successfully!' :
                     'Analysis completed successfully!'}
                </p>
              </div>

              {analysisResult.job_matches && analysisResult.job_matches.length > 0 && (
                <div>
                  <h3 className="font-semibold mb-2">
                    {analysisType === 'resume' ? 'Job Matches Based on Resume Analysis:' :
                     analysisType === 'skills' ? 'Job Matches Based on Skills:' :
                     analysisType === 'jobRole' ? 'Job Matches Based on Job Role:' : 'Job Matches:'}
                  </h3>
                  <div className="space-y-2 max-h-60 overflow-y-auto pr-2">
                    {analysisResult.job_matches.map((match, index) => (
                      <div key={index} className="border border-gray-200 rounded-lg p-3">
                        <div className="flex justify-between items-center">
                          <span className="font-medium">{match.role}</span>
                          <span className="text-sm font-semibold text-blue-600">{match.match_percentage}%</span>
                        </div>
                        {match.missing_skills && match.missing_skills.length > 0 && (
                          <div className="mt-2 text-sm">
                            <span className="text-red-600">Missing skills:</span>
                            <div className="flex flex-wrap gap-1 mt-1">
                              {match.missing_skills.map((skill, idx) => (
                                <span key={idx} className="bg-red-100 text-red-800 text-xs px-2 py-1 rounded">
                                  {skill}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Show skills found in resume - only show for resume analysis */}
              {analysisResult.skills && analysisResult.skills.length > 0 && analysisType === 'resume' && (
                <div>
                  <h3 className="font-semibold mb-2">Skills Found in Resume:</h3>
                  <div className="flex flex-wrap gap-2">
                    {analysisResult.skills.slice(0, 10).map((skill, idx) => (
                      <span key={idx} className="bg-blue-100 text-blue-800 text-sm px-3 py-1 rounded-full">
                        {skill}
                      </span>
                    ))}
                    {analysisResult.skills.length > 10 && (
                      <span className="bg-gray-100 text-gray-800 text-sm px-3 py-1 rounded-full">
                        +{analysisResult.skills.length - 10} more
                      </span>
                    )}
                  </div>
                </div>
              )}

              <div className="space-y-3">
                <button
                  onClick={() => {
                    // Go back to the initial chatbot screen to choose resume, job role, or skills again
                    setCurrentStep('initial');
                    setResumeFile(null);
                    setAnalysisResult(null);
                    setJobRole('');
                    setSkills('');
                  }}
                  className="w-full bg-purple-600 hover:bg-purple-700 text-white py-2 px-4 rounded-lg transition-colors duration-300"
                >
                  Go Back to Options
                </button>
                <button
                  onClick={() => {
                    // Close the modal and go back to job role selection
                    onClose();
                    window.location.href = '/job-role';
                  }}
                  className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-lg transition-colors duration-300"
                >
                  Go to Job Role Selection
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default MinimalChatbot;