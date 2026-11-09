const fs = require('fs');
const path = require('path');

// Directory containing the skill JSON files
const skillsDir = path.join(__dirname, '../data/skills');

// Sets to track duplicates
const questionTexts = new Set();
const optionTexts = new Set();
const duplicateQuestions = [];
const duplicateOptions = [];

// Function to check for duplicates
function checkForDuplicates(question, skillName) {
  // Check for duplicate questions
  if (questionTexts.has(question.question)) {
    duplicateQuestions.push({
      skill: skillName,
      questionId: question.id,
      questionText: question.question
    });
  } else {
    questionTexts.add(question.question);
  }

  // Check for duplicate options
  if (question.options && Array.isArray(question.options)) {
    question.options.forEach((option, index) => {
      if (optionTexts.has(option)) {
        duplicateOptions.push({
          skill: skillName,
          questionId: question.id,
          optionIndex: index,
          optionText: option
        });
      } else {
        optionTexts.add(option);
      }
    });
  }
}

// Function to process a skill file
function processSkillFile(filePath) {
  try {
    const fileName = path.basename(filePath, '.json');
    const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));

    // Process questions in each difficulty level
    ['easy', 'medium', 'advanced'].forEach(level => {
      if (data.questions && data.questions[level]) {
        data.questions[level].forEach(question => {
          checkForDuplicates(question, fileName);
        });
      }
    });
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

  // Output results
  console.log(`Found ${duplicateQuestions.length} duplicate questions:`);
  duplicateQuestions.forEach(dup => {
    console.log(`  Skill: ${dup.skill}, Question ID: ${dup.questionId}`);
    console.log(`    Text: ${dup.questionText.substring(0, 100)}...`);
  });

  console.log(`\nFound ${duplicateOptions.length} duplicate options:`);
  duplicateOptions.forEach(dup => {
    console.log(`  Skill: ${dup.skill}, Question ID: ${dup.questionId}, Option ${dup.optionIndex}`);
    console.log(`    Text: ${dup.optionText.substring(0, 100)}...`);
  });

  // Write detailed report to file
  const report = {
    duplicateQuestions,
    duplicateOptions
  };

  fs.writeFileSync(
    path.join(__dirname, 'duplicate_report.json'),
    JSON.stringify(report, null, 2)
  );

  console.log('\nDetailed report saved to duplicate_report.json');
});