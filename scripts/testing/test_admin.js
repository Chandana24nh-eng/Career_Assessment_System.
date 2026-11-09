const axios = require('axios');

// Test the admin functionality
async function testAdmin() {
  const baseUrl = 'http://localhost:3006/api';

  try {
    // First login as admin to get token
    console.log('Logging in as admin...');
    const adminLoginResponse = await axios.post(`${baseUrl}/admin/login`, {
      email: 'admin@careersystem.com',
      password: 'admin123'
    });

    const adminToken = adminLoginResponse.data.token;
    console.log('Admin login successful. Token:', adminToken);

    // Get all users
    console.log('\nFetching all users...');
    const usersResponse = await axios.get(`${baseUrl}/admin/users`);

    console.log('Users retrieved:', usersResponse.data);

    // Get all interviews
    console.log('\nFetching all interviews...');
    const interviewsResponse = await axios.get(`${baseUrl}/admin/interviews`);

    console.log('Interviews retrieved:', interviewsResponse.data);

  } catch (error) {
    console.error('Error:', error.response ? error.response.data : error.message);
  }
}

testAdmin();