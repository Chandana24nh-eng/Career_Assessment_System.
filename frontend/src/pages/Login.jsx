import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useUser } from '../context/UserContext';
import authService from '../services/authService';

const Login = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useUser();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!isLogin) {
      // Signup validation
      if (formData.password !== formData.confirmPassword) {
        setError("Passwords don't match");
        return;
      }

      if (formData.password.length < 6) {
        setError("Password must be at least 6 characters");
        return;
      }

      // Validate required fields for registration
      if (!formData.name.trim()) {
        setError("Full name is required");
        return;
      }

      if (!formData.email.trim()) {
        setError("Email is required");
        return;
      }

      // Email validation
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailRegex.test(formData.email)) {
        setError("Please enter a valid email address");
        return;
      }
    } else {
      // Login validation
      if (!formData.email.trim()) {
        setError("Email is required");
        return;
      }

      if (!formData.password) {
        setError("Password is required");
        return;
      }
    }

    try {
      setLoading(true);
      setError('');

      let response;
      if (isLogin) {
        // Login
        response = await authService.login({
          email: formData.email,
          password: formData.password
        });
      } else {
        // Register
        response = await authService.register({
          name: formData.name,
          email: formData.email,
          phone: formData.phone,
          password: formData.password
        });
      }

      // Use the UserContext login function
      login(response.user);

      // Navigate to home page after successful login/registration
      navigate('/home');
    } catch (err) {
      setError(err.message || (isLogin ? 'Login failed. Please try again.' : 'Registration failed. Please try again.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', backgroundColor: '#F7F7FA', padding: '1rem' }}>
      <div className="max-w-md w-full space-y-8 p-8 rounded-2xl shadow-2xl" style={{ backgroundColor: '#FFFFFF', border: '1px solid #E2E2E6' }}>
        <div className="text-center">
          <h2 className="mt-6 text-center text-3xl font-extrabold" style={{ color: '#6C63FF' }}>
            {isLogin ? 'Sign in to your account' : 'Create a new account'}
          </h2>
        </div>
        {error && (
          <div className="rounded-md p-4 text-center" style={{ backgroundColor: 'rgba(231, 76, 60, 0.1)', border: '1px solid #E74C3C', color: '#C0392B' }}>
            {error}
          </div>
        )}
        <form className="mt-8 space-y-6" onSubmit={handleSubmit}>
          {!isLogin && (
            <>
              <div>
                <label htmlFor="name" className="block text-sm font-medium" style={{ color: '#5E5E61' }}>
                  Full Name
                </label>
                <div className="mt-1">
                  <input
                    id="name"
                    name="name"
                    type="text"
                    required={!isLogin}
                    value={formData.name}
                    onChange={handleChange}
                    className="appearance-none relative block w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                    placeholder="Full Name"
                  />
                </div>
              </div>
              <div>
                <label htmlFor="phone" className="block text-sm font-medium" style={{ color: '#5E5E61' }}>
                  Phone Number
                </label>
                <div className="mt-1">
                  <input
                    id="phone"
                    name="phone"
                    type="tel"
                    value={formData.phone}
                    onChange={handleChange}
                    className="appearance-none relative block w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                    placeholder="Phone Number"
                  />
                </div>
              </div>
            </>
          )}
          <div>
            <label htmlFor="email" className="block text-sm font-medium" style={{ color: '#5E5E61' }}>
              Email address
            </label>
            <div className="mt-1">
              <input
                id="email"
                name="email"
                type="email"
                autoComplete="email"
                required
                value={formData.email}
                onChange={handleChange}
                className="appearance-none relative block w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                placeholder="Email address"
              />
            </div>
          </div>
          <div>
            <label htmlFor="password" className="block text-sm font-medium" style={{ color: '#5E5E61' }}>
              Password
            </label>
            <div className="mt-1">
              <input
                id="password"
                name="password"
                type="password"
                autoComplete={isLogin ? "current-password" : "new-password"}
                required
                value={formData.password}
                onChange={handleChange}
                className="appearance-none relative block w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                placeholder="Password"
              />
            </div>
          </div>
          {!isLogin && (
            <div>
              <label htmlFor="confirmPassword" className="block text-sm font-medium" style={{ color: '#5E5E61' }}>
                Confirm Password
              </label>
              <div className="mt-1">
                <input
                  id="confirmPassword"
                  name="confirmPassword"
                  type="password"
                  autoComplete="new-password"
                  required={!isLogin}
                  value={formData.confirmPassword}
                  onChange={handleChange}
                  className="appearance-none relative block w-full rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  style={{ border: '1px solid #E2E2E6', backgroundColor: '#FFFFFF', color: '#1A1A1E', padding: '0.75rem 1rem' }}
                  placeholder="Confirm Password"
                />
              </div>
            </div>
          )}

          <div>
            <button
              type="submit"
              disabled={loading}
              className="group relative w-full flex justify-center py-3 px-4 text-sm font-medium rounded-lg transition-all duration-300 transform hover:scale-105 shadow-lg"
              style={{ background: 'linear-gradient(90deg, #6C63FF, #A8A2FF)', color: '#FFFFFF' }}
            >
              {loading ? (
                <span className="flex items-center">
                  <svg className="animate-spin -ml-1 mr-3 h-5 w-5" style={{ color: '#FFFFFF' }} xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Processing...
                </span>
              ) : (
                <span>{isLogin ? 'Sign in' : 'Sign up'}</span>
              )}
            </button>
          </div>
        </form>
        <div className="text-center">
          <button
            onClick={() => setIsLogin(!isLogin)}
            className="font-medium transition-colors duration-300"
            style={{ color: '#6C63FF' }}
          >
            {isLogin ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default Login;