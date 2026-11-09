const fs = require('fs');
const path = require('path');

// Directory containing skill JSON files
const skillsDir = path.join(__dirname, '..', 'data', 'skills');

// Function to check for duplicates
function checkForDuplicates() {
  console.log('Performing final verification of the dataset...');

  // Get all JSON files in the skills directory
  const files = fs.readdirSync(skillsDir).filter(file => file.endsWith('.json'));

  let totalQuestions = 0;
  let totalFiles = 0;
  let issuesFound = 0;

  // Track all questions to check for duplicates
  const allQuestions = new Set();
  const duplicateQuestions = [];

  // Process each file
  files.forEach(file => {
    const filePath = path.join(skillsDir, file);
    try {
      const fileContent = fs.readFileSync(filePath, 'utf8');
      const jsonData = JSON.parse(fileContent);

      totalFiles++;

      // Check questions in each difficulty level
      ['easy', 'medium', 'advanced'].forEach(difficulty => {
        if (jsonData.questions && jsonData.questions[difficulty]) {
          jsonData.questions[difficulty].forEach((questionObj, index) => {
            totalQuestions++;

            // Check if question has proper structure
            if (!questionObj.question || !questionObj.options || !questionObj.correct_answer) {
              console.log(`✗ Missing data in ${file} - ${difficulty} - question ${index + 1}`);
              issuesFound++;
              return;
            }

            // Check if there are exactly 4 options
            if (questionObj.options.length !== 4) {
              console.log(`✗ Incorrect number of options in ${file} - ${difficulty} - question ${index + 1}: ${questionObj.options.length} options`);
              issuesFound++;
            }

            // Check if correct answer is in the options
            if (!questionObj.options.includes(questionObj.correct_answer)) {
              console.log(`✗ Correct answer not found in options in ${file} - ${difficulty} - question ${index + 1}`);
              issuesFound++;
            }

            // Check for duplicates
            if (allQuestions.has(questionObj.question)) {
              duplicateQuestions.push({
                file: file,
                difficulty: difficulty,
                question: questionObj.question
              });
            } else {
              allQuestions.add(questionObj.question);
            }
          });
        }
      });

      // Check coding tasks
      if (jsonData.coding_tasks && Array.isArray(jsonData.coding_tasks)) {
        jsonData.coding_tasks.forEach((task, index) => {
          if (!task.title || !task.description || !task.difficulty) {
            console.log(`✗ Incomplete coding task in ${file} - task ${index + 1}`);
            issuesFound++;
          }

          // Check if title is generic
          if (task.title && task.title.includes('X problem')) {
            console.log(`✗ Generic title still found in ${file} - task ${index + 1}`);
            issuesFound++;
          }
        });
      }

    } catch (error) {
      console.log(`✗ Error processing ${file}: ${error.message}`);
      issuesFound++;
    }
  });

  // Report findings
  console.log(`\nFinal Verification Results:`);
  console.log(`✓ Total files processed: ${totalFiles}`);
  console.log(`✓ Total questions checked: ${totalQuestions}`);
  console.log(`✓ Unique questions: ${allQuestions.size}`);

  if (duplicateQuestions.length > 0) {
    console.log(`⚠ Duplicate questions found: ${duplicateQuestions.length}`);
    // Show first 5 duplicates as examples
    duplicateQuestions.slice(0, 5).forEach(dup => {
      console.log(`  - "${dup.question}" in ${dup.file} (${dup.difficulty})`);
    });
    if (duplicateQuestions.length > 5) {
      console.log(`  ... and ${duplicateQuestions.length - 5} more duplicates`);
    }
  } else {
    console.log(`✓ No duplicate questions found`);
  }

  if (issuesFound === 0) {
    console.log(`\n🎉 All verifications passed! The dataset is ready.`);
  } else {
    console.log(`\n⚠ ${issuesFound} issues found. Please review the output above.`);
  }
}

// Run the verification
checkForDuplicates();