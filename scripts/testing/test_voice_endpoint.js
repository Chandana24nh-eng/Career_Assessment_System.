const axios = require('axios');

async function testVoiceAnalysis() {
  try {
    const response = await axios.post('http://localhost:3006/api/voice/analyze', {
      answer: "Python is a high-level programming language with simple syntax. Moreover, it's widely used for web development, data analysis, and artificial intelligence. For example, you can create a function in just a few lines of code. Additionally, Python has many libraries like NumPy and Pandas that make data manipulation easier. Therefore, it's an excellent choice for beginners and professionals alike.",
      skill_name: "Python",
      prompt: "Explain the fundamental concepts of Python"
    });

    console.log('Voice Analysis Result:');
    console.log(JSON.stringify(response.data, null, 2));
  } catch (error) {
    console.error('Error testing voice analysis:', error.message);
    if (error.response) {
      console.error('Response data:', error.response.data);
    }
  }
}

testVoiceAnalysis();