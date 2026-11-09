const fs = require('fs');
const path = require('path');

// Directory containing the skill JSON files
const skillsDir = path.join(__dirname, '../data/skills');

// Function to fix MCQ formatting
function fixMCQFormatting(question) {
  // Only process questions with options (MCQs)
  if (question.options && Array.isArray(question.options)) {
    // Ensure we have exactly 4 options (3 wrong + 1 correct)
    if (question.options.length !== 4) {
      console.log(`Warning: Question ${question.id} has ${question.options.length} options instead of 4`);
    }

    // Ensure correct_answer contains the full text, not just a letter
    if (question.correct_answer && typeof question.correct_answer === 'string') {
      // If correct_answer is just a letter (A, B, C, D), we need to fix it
      if (question.correct_answer.length === 1 && /[A-D]/.test(question.correct_answer)) {
        const optionIndex = question.correct_answer.charCodeAt(0) - 'A'.charCodeAt(0);
        if (optionIndex < question.options.length) {
          question.correct_answer = question.options[optionIndex];
        }
      }

      // Ensure the correct answer is one of the options
      if (!question.options.includes(question.correct_answer)) {
        console.log(`Warning: Correct answer for question ${question.id} not found in options`);
      }
    }
  }
  return question;
}

// Function to process a skill file
function processSkillFile(filePath) {
  try {
    const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));

    // Process questions in each difficulty level
    ['easy', 'medium', 'advanced'].forEach(level => {
      if (data.questions && data.questions[level]) {
        data.questions[level] = data.questions[level].map(question =>
          fixMCQFormatting(question)
        );
      }
    });

    // Write the updated data back to the file
    fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
    console.log(`Processed ${filePath}`);
  } catch (error) {
    console.error(`Error processing ${filePath}:`, error.message);
  }
}

// Process all skill files
fs.readdir(skillsDir, (err, files) => {
  if (err) {
    console.error('Error reading skills directory:', err);
    return;
  }

  files.filter(file => file.endsWith('.json')).forEach(file => {
    const filePath = path.join(skillsDir, file);
    processSkillFile(filePath);
  });

  console.log('Finished processing all skill files');
});