import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Loader from '../components/Loader';
import { jobRoleService } from '../services/jobRoleService';

const JobRolePage = () => {
  const [jobRoles, setJobRoles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');

  const navigate = useNavigate();

  const selectedCategory = localStorage.getItem('selectedCategory') || 'Technical';

  useEffect(() => {
    const fetchJobRoles = async () => {
      try {
        setLoading(true);
        const data = await jobRoleService.getJobRoles(selectedCategory);
        setJobRoles(data);
      } catch (err) {
        setError('Failed to load job roles');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchJobRoles();
  }, [selectedCategory]);

  const handleJobRoleSelect = (jobRole) => {
    // Store selected job role in localStorage or context
    localStorage.setItem('selectedJobRole', JSON.stringify(jobRole));
    navigate('/select-skills');
  };

  const filteredJobRoles = jobRoles.filter(role =>
    role.job_role_name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) return <Loader message="Loading job roles..." />;
  if (error) return <div className="error text-red-500 p-4">{error}</div>;

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold mb-2" style={{ color: '#6C63FF' }}>
          {selectedCategory} Job Roles
        </h1>
        <p className="text-xl" style={{ color: '#5E5E61' }}>
          Select a job role to assess your skills
        </p>
      </div>

      <div className="mb-8">
        <div className="flex flex-col md:flex-row gap-4 mb-4">
          <input
            type="text"
            placeholder="Search job roles..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="flex-1 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            style={{ border: '1px solid #2525c0', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '1rem' }}
          />

        </div>
        <div className="text-sm text-gray-600">
          Showing {filteredJobRoles.length} of {jobRoles.length} job roles
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredJobRoles.map((role, index) => (
          <div
            key={role.job_role_id}
            className="rounded-xl shadow-md p-6 transition-all duration-300 transform hover:scale-105"
            style={{ backgroundColor: '#d9d5f0' }}
          >
            <div className="flex justify-between items-start mb-2">
              <h2 className="text-xl font-semibold" style={{ color: '#6C63FF' }}>{role.job_role_name}</h2>
            </div>

            <div className="mb-4">
              <p className="text-sm text-gray-600">
                Required Skills: {role.required_skills.length}
              </p>
            </div>

            <button
              onClick={() => handleJobRoleSelect(role)}
              className="w-full py-3 px-4 font-semibold rounded-lg transition-all duration-300 transform hover:scale-105 shadow-lg bg-gradient-to-r from-purple-500 to-purple-600 text-white hover:from-purple-600 hover:to-purple-700"
            >
              Select Job Role
            </button>
          </div>
        ))}
      </div>

      {filteredJobRoles.length === 0 && (
        <div className="text-center py-12">
          <p className="text-xl text-gray-600">No job roles match your criteria</p>
          <p className="text-gray-500 mt-2">Try adjusting your search or filter options</p>
        </div>
      )}

      <div className="text-center mt-12">
        <button
          onClick={() => navigate('/category')}
          className="px-6 py-3 rounded-lg font-semibold transition shadow-lg transform hover:scale-105"
          style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#ffffff' }}
        >
          {'←'} Back to Categories
        </button>
      </div>
    </div>
  );
};

export default JobRolePage;