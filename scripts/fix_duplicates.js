const fs = require('fs');
const path = require('path');

// Directory containing the skill JSON files
const skillsDir = path.join(__dirname, '../data/skills');

// Sets to track used options
const usedOptions = new Set();

// Common option templates to generate variations
const optionTemplates = [
  "Primary method for implementing functionality in {skill}",
  "Standard approach for organizing code in {skill}",
  "Recommended technique for performance in {skill}",
  "Best practice for security in {skill}",
  "Deprecated method that should be avoided in {skill}",
  "Experimental feature with limited support in {skill}",
  "Alternative technique with different trade-offs in {skill}",
  "Secondary approach that reduces performance in {skill}"
];

// Function to generate a unique option
function generateUniqueOption(skillName, existingOptions) {
  let newOption;
  let attempts = 0;

  do {
    // Select a random template
    const template = optionTemplates[Math.floor(Math.random() * optionTemplates.length)];
    newOption = template.replace('{skill}', skillName);
    attempts++;
  } while ((usedOptions.has(newOption) || existingOptions.includes(newOption)) && attempts < 100);

  usedOptions.add(newOption);
  return newOption;
}

// Function to fix duplicate options in a question
function fixDuplicateOptions(question, skillName) {
  if (question.options && Array.isArray(question.options)) {
    const updatedOptions = [...question.options];

    // Check each option for duplicates
    for (let i = 0; i < updatedOptions.length; i++) {
      if (usedOptions.has(updatedOptions[i])) {
        // Generate a new unique option
        const newOption = generateUniqueOption(skillName, updatedOptions);
        updatedOptions[i] = newOption;

        // If this was the correct answer, update the correct_answer field
        if (question.correct_answer === question.options[i]) {
          question.correct_answer = newOption;
        }
      } else {
        usedOptions.add(updatedOptions[i]);
      }
    }

    question.options = updatedOptions;
  }
  return question;
}

// Function to process a skill file
function processSkillFile(filePath) {
  try {
    const fileName = path.basename(filePath, '.json');
    const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));

    // Process questions in each difficulty level
    ['easy', 'medium', 'advanced'].forEach(level => {
      if (data.questions && data.questions[level]) {
        data.questions[level] = data.questions[level].map(question =>
          fixDuplicateOptions(question, fileName)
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