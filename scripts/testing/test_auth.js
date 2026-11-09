const axios = require('axios');

// Test the authentication system
async function testAuth() {
  const baseUrl = 'http://localhost:3006/api';

  try {
    // Test registration
    console.log('Testing user registration...');
    const registerResponse = await axios.post(`${baseUrl}/register`, {
      name: 'Test User',
      email: 'test' + Date.now() + '@example.com', // Use unique email
      phone: '1234567890',
      password: 'password123'
    });

    console.log('Registration successful:', registerResponse.data);

    // Test login
    console.log('\nTesting user login...');
    const loginResponse = await axios.post(`${baseUrl}/login`, {
      email: registerResponse.data.email,
      password: 'password123'
    });

    console.log('Login successful:', loginResponse.data);

    // Test admin login
    console.log('\nTesting admin login...');
    const adminLoginResponse = await axios.post(`${baseUrl}/admin/login`, {
      email: 'admin@careersystem.com',
      password: 'admin123'
    });

    console.log('Admin login successful:', adminLoginResponse.data);

  } catch (error) {
    console.error('Error:', error.response ? error.response.data : error.message);
  }
}

testAuth();