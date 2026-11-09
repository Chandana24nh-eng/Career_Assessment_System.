const fs = require('fs');
const path = require('path');

// Directory containing the skill JSON files
const skillsDir = path.join(__dirname, '../data/skills');

// Track all options globally
const globalOptions = new Map();

// Function to generate a unique option
function generateUniqueOption(skillName, existingOptions, optionIndex) {
  const templates = [
    `Primary method for implementing functionality in ${skillName}`,
    `Standard approach for organizing code in ${skillName}`,
    `Recommended technique for performance in ${skillName}`,
    `Best practice for security in ${skillName}`,
    `Deprecated method that should be avoided in ${skillName}`,
    `Experimental feature with limited support in ${skillName}`,
    `Alternative technique with different trade-offs in ${skillName}`,
    `Secondary approach that reduces performance in ${skillName}`,
    `Essential principle for effective ${skillName} development`,
    `Key concept in ${skillName} implementation`,
    `Core technique for ${skillName} optimization`,
    `Fundamental approach to ${skillName} design`,
    `Critical aspect of ${skillName} architecture`,
    `Important consideration in ${skillName} projects`,
    `Common pattern in ${skillName} applications`,
    `Standard practice for ${skillName} maintenance`,
    `Typical strategy for ${skillName} troubleshooting`,
    `Regular method for ${skillName} testing`,
    `Usual approach to ${skillName} deployment`,
    `Normal procedure for ${skillName} integration`
  ];

  let attempts = 0;
  let newOption;

  do {
    const template = templates[(optionIndex + attempts) % templates.length];
    newOption = template;
    attempts++;
  } while ((globalOptions.has(newOption) || existingOptions.includes(newOption)) && attempts < 50);

  return newOption;
}

// Function to fix duplicate options in a question
function fixDuplicateOptions(question, skillName, questionIndex) {
  if (question.options && Array.isArray(question.options)) {
    const updatedOptions = [...question.options];

    // Check each option for duplicates
    for (let i = 0; i < updatedOptions.length; i++) {
      const originalOption = updatedOptions[i];

      // If this option already exists globally, generate a new one
      if (globalOptions.has(originalOption)) {
        const newOption = generateUniqueOption(skillName, updatedOptions, i);
        updatedOptions[i] = newOption;

        // If this was the correct answer, update the correct_answer field
        if (question.correct_answer === originalOption) {
          question.correct_answer = newOption;
        }

        console.log(`Fixed duplicate in ${skillName} Q${questionIndex + 1} option ${i}: "${originalOption}" -> "${newOption}"`);
      }

      // Add this option to global tracking
      globalOptions.set(updatedOptions[i], { skill: skillName, question: questionIndex, option: i });
    }

    question.options = updatedOptions;
  }
  return question;
}

// Function to build global option index first
function buildGlobalOptionIndex() {
  console.log('Building global option index...');

  const files = fs.readdirSync(skillsDir).filter(file => file.endsWith('.json'));

  files.forEach(file => {
    const filePath = path.join(skillsDir, file);
    const fileName = path.basename(filePath, '.json');

    try {
      const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));

      // Process questions in each difficulty level
      ['easy', 'medium', 'advanced'].forEach(level => {
        if (data.questions && data.questions[level]) {
          data.questions[level].forEach((question, index) => {
            if (question.options && Array.isArray(question.options)) {
              question.options.forEach((option, optionIndex) => {
                if (globalOptions.has(option)) {
                  // Mark as duplicate
                  const existing = globalOptions.get(option);
                  console.log(`Duplicate found: "${option}" in ${fileName} Q${index + 1} option ${optionIndex} (originally in ${existing.skill} Q${existing.question + 1} option ${existing.option})`);
                } else {
                  globalOptions.set(option, { skill: fileName, question: index, option: optionIndex });
                }
              });
            }
          });
        }
      });
    } catch (error) {
      console.error(`Error processing ${filePath}:`, error.message);
    }
  });

  console.log(`Found ${globalOptions.size} unique options across ${files.length} files`);
}

// Function to process a skill file
function processSkillFile(filePath) {
  try {
    const fileName = path.basename(filePath, '.json');
    const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));

    // Process questions in each difficulty level
    ['easy', 'medium', 'advanced'].forEach(level => {
      if (data.questions && data.questions[level]) {
        data.questions[level] = data.questions[level].map((question, index) =>
          fixDuplicateOptions(question, fileName, index)
        );
      }
    });

    // Write the updated data back to the file
    fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
    console.log(`Processed ${filePath}`);
    return true;
  } catch (error) {
    console.error(`Error processing ${filePath}:`, error.message);
    return false;
  }
}

// Main function
function main() {
  // First, build the global option index
  buildGlobalOptionIndex();

  // Then process all files to fix duplicates
  console.log('\nFixing duplicates...');
  const files = fs.readdirSync(skillsDir).filter(file => file.endsWith('.json'));

  let processed = 0;
  files.forEach(file => {
    const filePath = path.join(skillsDir, file);
    if (processSkillFile(filePath)) {
      processed++;
    }
  });

  console.log(`\nFinished processing ${processed}/${files.length} skill files`);
}

main();