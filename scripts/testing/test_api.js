const http = require('http');
const querystring = require('querystring');

function testEndpoint(path, callback) {
  const options = {
    hostname: 'localhost',
    port: 3006,
    path: path,
    method: 'GET'
  };

  const req = http.request(options, (res) => {
    let data = '';

    res.on('data', (chunk) => {
      data += chunk;
    });

    res.on('end', () => {
      console.log(`Status Code: ${res.statusCode}`);
      console.log(`Path: ${path}`);
      console.log(`Response: ${data.substring(0, 200)}${data.length > 200 ? '...' : ''}`);
      console.log('---');
      if (callback) callback();
    });
  });

  req.on('error', (error) => {
    console.error(`Problem with request to ${path}: ${error.message}`);
    if (callback) callback();
  });

  req.end();
}

// Test multiple endpoints
console.log('Testing API endpoints...\n');

testEndpoint('/api/categories', () => {
  testEndpoint('/api/jobRoles?category=Technical', () => {
    // Test with properly encoded query parameter
    const params = querystring.stringify({ jobRole: 'Software Engineer' });
    testEndpoint(`/api/skills?${params}`, () => {
      console.log('API testing completed');
    });
  });
});