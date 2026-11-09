const fs = require('fs');
const path = require('path');

// Directory containing the skill JSON files
const skillsDir = path.join(__dirname, '../data/skills');

// Verification results
let totalFiles = 0;
let validFiles = 0;
let issues = [];

// Function to verify MCQ formatting
function verifyMCQFormatting(question, skillName, level, questionIndex) {
  const issuePrefix = `${skillName} - ${level} - Q${questionIndex + 1}: `;

  // Check if question has required fields
  if (!question.question) {
    issues.push(issuePrefix + "Missing question text");
    return false;
  }

  // For MCQs (questions with options)
  if (question.options && Array.isArray(question.options)) {
    // Check if we have exactly 4 options
    if (question.options.length !== 4) {
      issues.push(issuePrefix + `Expected 4 options, found ${question.options.length}`);
      return false;
    }

    // Check if correct_answer exists
    if (!question.correct_answer) {
      issues.push(issuePrefix + "Missing correct_answer");
      return false;
    }

    // Check if correct_answer is one of the options
    if (!question.options.includes(question.correct_answer)) {
      issues.push(issuePrefix + "correct_answer not found in options");
      return false;
    }

    // Check if all options are unique
    const uniqueOptions = new Set(question.options);
    if (uniqueOptions.size !== question.options.length) {
      issues.push(issuePrefix + "Duplicate options found");
      return false;
    }
  }

  // For open-ended questions (without options)
  // No specific validation needed for these as they don't have options

  return true;
}

// Function to process a skill file
function processSkillFile(filePath) {
  totalFiles++;
  try {
    const fileName = path.basename(filePath, '.json');
    const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));

    let fileValid = true;

    // Process questions in each difficulty level
    ['easy', 'medium', 'advanced'].forEach(level => {
      if (data.questions && data.questions[level]) {
        data.questions[level].forEach((question, index) => {
          if (!verifyMCQFormatting(question, fileName, level, index)) {
            fileValid = false;
          }
        });
      }
    });

    if (fileValid) {
      validFiles++;
    }

    return fileValid;
  } catch (error) {
    issues.push(`Error processing ${filePath}: ${error.message}`);
    return false;
  }
}

// Process all skill files
fs.readdir(skillsDir, (err, files) => {
  if (err) {
    console.error('Error reading skills directory:', err);
    return;
  }

  const jsonFiles = files.filter(file => file.endsWith('.json'));

  jsonFiles.forEach(file => {
    const filePath = path.join(skillsDir, file);
    processSkillFile(filePath);
  });

  // Output results
  console.log(`Verification Results:`);
  console.log(`Total files processed: ${totalFiles}`);
  console.log(`Valid files: ${validFiles}`);
  console.log(`Invalid files: ${totalFiles - validFiles}`);

  if (issues.length > 0) {
    console.log(`\nIssues found (${issues.length}):`);
    issues.forEach(issue => console.log(`  - ${issue}`));
  } else {
    console.log(`\nAll files passed verification!`);
  }

  // Write detailed report to file
  const report = {
    totalFiles,
    validFiles,
    invalidFiles: totalFiles - validFiles,
    issues
  };

  fs.writeFileSync(
    path.join(__dirname, 'verification_report.json'),
    JSON.stringify(report, null, 2)
  );

  console.log('\nDetailed report saved to verification_report.json');
});