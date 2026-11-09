import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useUser } from './context/UserContext';
import Navbar from './components/Navbar';
import Login from './pages/Login';
import DashboardPage from './pages/RealTimeDashboard';
import CategoryPage from './pages/CategoryPage';
import JobRolePage from './pages/JobRolePage';
import SelectSkillsPage from './pages/SelectSkillsPage';
import TechnicalAssessmentPage from './pages/TechnicalAssessmentPage';
import SoftSkillsAssessmentPage from './pages/SoftSkillsAssessmentPage';
import RecommendationsPage from './pages/RecommendationsPage';
import HomePage from './pages/HomePage';
import AboutPage from './pages/AboutPage';
import ContactPage from './pages/ContactPage';
import Chatbot from './pages/Chatbot';
import FinalResultsPage from './pages/FinalResultsPage';
import AssessmentResultsPage from './pages/AssessmentResultsPage';

import InterviewPage from './pages/InterviewPage';
import InterviewResultsPage from './pages/InterviewResultsPage';
import InterviewSubmissionPage from './pages/InterviewSubmissionPage';
import ResultPage from './pages/ResultPage';
import CareerCoachPage from './pages/CareerCoachPage';

function App() {
  const { isAuthenticated } = useUser();

  return (
    <div className="min-h-screen bg-gray-50">
      {isAuthenticated && <Navbar />}
      <Routes>
        <Route path="/" element={isAuthenticated ? <Navigate to="/home" /> : <Login />} />
        <Route path="/login" element={<Login />} />
        <Route path="/home" element={isAuthenticated ? <HomePage /> : <Navigate to="/login" />} />
        <Route path="/category" element={isAuthenticated ? <CategoryPage /> : <Navigate to="/login" />} />
        <Route path="/job-role" element={isAuthenticated ? <JobRolePage /> : <Navigate to="/login" />} />
        <Route path="/select-skills" element={isAuthenticated ? <SelectSkillsPage /> : <Navigate to="/login" />} />
        <Route path="/technical-assessment" element={isAuthenticated ? <TechnicalAssessmentPage /> : <Navigate to="/login" />} />
        <Route path="/non-technical-assessment" element={isAuthenticated ? <SoftSkillsAssessmentPage /> : <Navigate to="/login" />} />
        <Route path="/final-result" element={isAuthenticated ? <FinalResultsPage /> : <Navigate to="/login" />} />
        <Route path="/assessment-results" element={isAuthenticated ? <AssessmentResultsPage /> : <Navigate to="/login" />} />
        <Route path="/dashboard" element={isAuthenticated ? <DashboardPage /> : <Navigate to="/login" />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/contact" element={<ContactPage />} />
        <Route path="/chatbot" element={<Chatbot />} />

        {/* Interview Routes */}
        <Route path="/interview/:round" element={isAuthenticated ? <InterviewPage /> : <Navigate to="/login" />} />
        <Route path="/interview/results" element={isAuthenticated ? <ResultPage /> : <Navigate to="/login" />} />
        <Route path="/interview/submission" element={isAuthenticated ? <InterviewSubmissionPage /> : <Navigate to="/login" />} />
      </Routes>
    </div>
  );
}

export default App;