const fs = require('fs');
const path = require('path');

// Directory containing skill JSON files
const skillsDir = path.join(__dirname, '..', 'data', 'skills');

// Function to check for duplicates and validate structure
function accurateVerification() {
  console.log('Performing accurate verification of the dataset...');

  // Get all JSON files in the skills directory
  const files = fs.readdirSync(skillsDir).filter(file => file.endsWith('.json'));

  let totalMCQQuestions = 0;
  let totalOpenEndedQuestions = 0;
  let totalFiles = 0;
  let mcqFormatIssues = 0;
  let openEndedFormatIssues = 0;
  let genericContentIssues = 0;

  // Track all MCQ questions to check for duplicates
  const allMCQQuestions = new Set();
  const duplicateMCQs = [];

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
            // Check if this is an MCQ (has options and correct_answer) or open-ended (has type)
            if (questionObj.options && questionObj.correct_answer) {
              // This is an MCQ
              totalMCQQuestions++;

              // Check if question has proper structure
              if (!questionObj.question) {
                console.log(`✗ Missing question text in ${file} - ${difficulty} - question ${index + 1}`);
                mcqFormatIssues++;
                return;
              }

              // Check if there are exactly 4 options
              if (questionObj.options.length !== 4) {
                console.log(`✗ Incorrect number of options in ${file} - ${difficulty} - question ${index + 1}: ${questionObj.options.length} options`);
                mcqFormatIssues++;
              }

              // Check if correct answer is in the options
              if (!questionObj.options.includes(questionObj.correct_answer)) {
                console.log(`✗ Correct answer not found in options in ${file} - ${difficulty} - question ${index + 1}`);
                mcqFormatIssues++;
              }

              // Check for generic content
              if (questionObj.question.includes('X problem') ||
                  questionObj.question.includes('problem #') ||
                  questionObj.options.some(option => option.includes('X problem')) ||
                  questionObj.correct_answer.includes('X problem')) {
                console.log(`✗ Generic content found in ${file} - ${difficulty} - question ${index + 1}`);
                genericContentIssues++;
              }

              // Check for duplicates
              if (allMCQQuestions.has(questionObj.question)) {
                duplicateMCQs.push({
                  file: file,
                  difficulty: difficulty,
                  question: questionObj.question
                });
              } else {
                allMCQQuestions.add(questionObj.question);
              }
            } else if (questionObj.type) {
              // This is an open-ended question
              totalOpenEndedQuestions++;

              // Check if question has proper structure based on type
              if (!questionObj.question) {
                console.log(`✗ Missing question text in ${file} - ${difficulty} - question ${index + 1}`);
                openEndedFormatIssues++;
                return;
              }

              // Check for generic content
              if (questionObj.question.includes('X problem') ||
                  questionObj.question.includes('problem #')) {
                console.log(`✗ Generic content found in ${file} - ${difficulty} - question ${index + 1}`);
                genericContentIssues++;
              }

              // Validate based on type
              switch (questionObj.type) {
                case 'text':
                  if (!questionObj.expected_keywords || !Array.isArray(questionObj.expected_keywords)) {
                    console.log(`✗ Missing expected_keywords in text question in ${file} - ${difficulty} - question ${index + 1}`);
                    openEndedFormatIssues++;
                  }
                  break;
                case 'voice':
                  if (!questionObj.expected_keywords || !Array.isArray(questionObj.expected_keywords)) {
                    console.log(`✗ Missing expected_keywords in voice question in ${file} - ${difficulty} - question ${index + 1}`);
                    openEndedFormatIssues++;
                  }
                  break;
                case 'coding':
                  if (!questionObj.evaluation_type) {
                    console.log(`✗ Missing evaluation_type in coding question in ${file} - ${difficulty} - question ${index + 1}`);
                    openEndedFormatIssues++;
                  }
                  break;
                default:
                  console.log(`✗ Unknown question type "${questionObj.type}" in ${file} - ${difficulty} - question ${index + 1}`);
                  openEndedFormatIssues++;
              }
            } else {
              // Neither MCQ nor open-ended format
              console.log(`✗ Unknown question format in ${file} - ${difficulty} - question ${index + 1}`);
              mcqFormatIssues++;
            }
          });
        }
      });

      // Check coding tasks
      if (jsonData.coding_tasks && Array.isArray(jsonData.coding_tasks)) {
        jsonData.coding_tasks.forEach((task, index) => {
          if (!task.title || !task.description || !task.difficulty) {
            console.log(`✗ Incomplete coding task in ${file} - task ${index + 1}`);
            mcqFormatIssues++;
          }

          // Check if title is generic
          if (task.title && task.title.includes('X problem')) {
            console.log(`✗ Generic title still found in ${file} - task ${index + 1}`);
            genericContentIssues++;
          }
        });
      }

    } catch (error) {
      console.log(`✗ Error processing ${file}: ${error.message}`);
      mcqFormatIssues++;
    }
  });

  // Report findings
  console.log(`\nAccurate Verification Results:`);
  console.log(`✓ Total files processed: ${totalFiles}`);
  console.log(`✓ Total MCQ questions: ${totalMCQQuestions}`);
  console.log(`✓ Total open-ended questions: ${totalOpenEndedQuestions}`);
  console.log(`✓ Unique MCQ questions: ${allMCQQuestions.size}`);

  if (duplicateMCQs.length > 0) {
    console.log(`⚠ Duplicate MCQ questions found: ${duplicateMCQs.length}`);
    // Show first 5 duplicates as examples
    duplicateMCQs.slice(0, 5).forEach(dup => {
      console.log(`  - "${dup.question}" in ${dup.file} (${dup.difficulty})`);
    });
    if (duplicateMCQs.length > 5) {
      console.log(`  ... and ${duplicateMCQs.length - 5} more duplicates`);
    }
  } else {
    console.log(`✓ No duplicate MCQ questions found`);
  }

  if (mcqFormatIssues === 0 && openEndedFormatIssues === 0 && genericContentIssues === 0) {
    console.log(`\n🎉 All verifications passed! The dataset is ready.`);
  } else {
    console.log(`\n⚠ Issues found:`);
    if (mcqFormatIssues > 0) {
      console.log(`  - MCQ format issues: ${mcqFormatIssues}`);
    }
    if (openEndedFormatIssues > 0) {
      console.log(`  - Open-ended question format issues: ${openEndedFormatIssues}`);
    }
    if (genericContentIssues > 0) {
      console.log(`  - Generic content issues: ${genericContentIssues}`);
    }
  }
}

// Run the verification
accurateVerification();