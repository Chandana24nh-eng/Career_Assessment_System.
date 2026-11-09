const fs = require('fs');
const path = require('path');

// Directory containing skill JSON files
const skillsDir = path.join(__dirname, '..', 'data', 'skills');

// Subject-specific question templates
const subjectTemplates = {
  // Programming languages
  'python': {
    easy: [
      "What is the primary use of Python's '{concept}'?",
      "Which Python {concept} would you use to {action}?",
      "What is the output of the following Python code involving {concept}?",
      "How do you {action} using Python {concept}?",
      "What is the correct syntax for {concept} in Python?",
      "Which Python {concept} is used for {purpose}?",
      "What happens when you {action} in Python?",
      "In Python, what is the purpose of {concept}?",
      "Which of the following is a valid Python {concept}?",
      "What is the difference between {concept1} and {concept2} in Python?"
    ],
    medium: [
      "What is the purpose of the __{method}__ method in a Python class?",
      "Which of the following is NOT a valid way to {action} in Python?",
      "What does the '{concept}' parameter do in Python {function}?",
      "What is the difference between '{concept1}' and '{concept2}' in Python?",
      "Which Python {concept} would be most appropriate for {scenario}?",
      "What is a potential issue with using {concept} in {scenario}?",
      "How would you optimize {concept} for {purpose}?",
      "What is the time complexity of {concept} operation in Python?",
      "Which design pattern is implemented by Python's {concept}?",
      "What are the advantages of using {concept} over {alternative}?"
    ],
    advanced: [
      "What is the Global Interpreter Lock (GIL) and how does it affect {concept}?",
      "Which of the following is NOT a valid Python {concept}?",
      "What is the purpose of the __{attribute}__ attribute in Python classes?",
      "What does the '{keyword}' keyword indicate in Python {context}?",
      "What is the primary benefit of using {concept} in Python?",
      "How does Python's {concept} handle {scenario}?",
      "What is the purpose of the '{function}' function in Python {context}?",
      "Which Python feature allows {action}?",
      "What is the difference between {concept1} and {concept2} in advanced Python?",
      "What are the performance implications of using {concept} in {scenario}?"
    ]
  },
  'javascript': {
    easy: [
      "Which keyword is used to {action} in JavaScript?",
      "What is the correct way to write {concept} in JavaScript?",
      "How do you {action} in JavaScript?",
      "Which method {action} in JavaScript?",
      "What is the output of {concept} in JavaScript?",
      "How do you write {concept} in JavaScript?",
      "Which operator is used for {action} in JavaScript?",
      "What is the correct way to {action} in JavaScript?",
      "Which event occurs when {scenario}?",
      "How do you {action} in JavaScript arrays?"
    ],
    medium: [
      "What is the purpose of the '{keyword}' keyword in JavaScript?",
      "Which of the following is NOT a valid way to {action} in JavaScript?",
      "What does the '{operator}' operator do in JavaScript?",
      "What is {concept} in JavaScript?",
      "Which method is used to {action} in JavaScript {context}?",
      "What is the difference between '{concept1}' and '{concept2}' in JavaScript?",
      "What does the '{syntax}' syntax provide in JavaScript?",
      "Which of the following is true about JavaScript {concept}?",
      "What is the purpose of the '{method}()' method in JavaScript {context}?",
      "How do you handle {concept} in JavaScript?"
    ],
    advanced: [
      "What is the Event Loop in JavaScript and how does it relate to {concept}?",
      "Which of the following is true about JavaScript's '{concept}' binding?",
      "What is the purpose of the '{method}()' method in JavaScript?",
      "What does the '{object}' object represent in JavaScript?",
      "Which of the following is NOT a valid JavaScript {concept}?",
      "What is the purpose of the '{type}' data type in JavaScript?",
      "What does the '{method}()' method do?",
      "What is the difference between '{method1}' and '{method2}' methods?",
      "What is the purpose of the '{object}' object in JavaScript?",
      "What does the '{directive}' directive do in JavaScript?"
    ]
  },
  'java': {
    easy: [
      "Which keyword is used to {action} in Java?",
      "What is the correct way to {action} in Java?",
      "How do you {action} in Java?",
      "Which method {action} in Java?",
      "What is the output of {concept} in Java?",
      "How do you declare {concept} in Java?",
      "Which access modifier is used for {purpose}?",
      "What is the correct syntax for {concept} in Java?",
      "Which statement is true about {concept} in Java?",
      "What is the purpose of {concept} in Java?"
    ],
    medium: [
      "What is the purpose of the {method} method in a Java class?",
      "Which of the following is NOT a valid way to {action} in Java?",
      "What does the {concept} keyword do in Java?",
      "What is the difference between {concept1} and {concept2} in Java?",
      "Which Java {concept} would be most appropriate for {scenario}?",
      "What is a potential issue with using {concept} in {scenario}?",
      "How would you optimize {concept} for {purpose}?",
      "What is the time complexity of {concept} operation in Java?",
      "Which design pattern is implemented by Java's {concept}?",
      "What are the advantages of using {concept} over {alternative}?"
    ],
    advanced: [
      "What is the Java Virtual Machine (JVM) and how does it affect {concept}?",
      "Which of the following is NOT a valid Java {concept}?",
      "What is the purpose of the {method} method in Java concurrency?",
      "What does the {keyword} keyword indicate in Java {context}?",
      "What is the primary benefit of using {concept} in Java?",
      "How does Java's {concept} handle {scenario}?",
      "What is the purpose of the {class} class in Java {context}?",
      "Which Java feature allows {action}?",
      "What is the difference between {concept1} and {concept2} in advanced Java?",
      "What are the performance implications of using {concept} in {scenario}?"
    ]
  },
  // Web technologies
  'html': {
    easy: [
      "Which HTML tag is used to {action}?",
      "What is the correct way to {action} in HTML?",
      "How do you {action} in HTML?",
      "Which attribute {action} in HTML?",
      "What is the purpose of the {tag} tag in HTML?",
      "How do you {action} using HTML {element}?",
      "Which HTML element is used for {purpose}?",
      "What is the correct syntax for {concept} in HTML?",
      "Which statement is true about {concept} in HTML?",
      "What is the purpose of {attribute} attribute in HTML?"
    ],
    medium: [
      "What is the purpose of the {element} element in HTML5?",
      "Which of the following is NOT a valid way to {action} in HTML?",
      "What does the {attribute} attribute do in HTML {element}?",
      "What is the difference between {element1} and {element2} in HTML?",
      "Which HTML {element} would be most appropriate for {scenario}?",
      "What is a potential accessibility issue with {element}?",
      "How would you optimize {element} for {purpose}?",
      "What is the semantic meaning of {element} in HTML5?",
      "Which HTML5 feature allows {action}?",
      "What are the advantages of using {element} over {alternative}?"
    ],
    advanced: [
      "What is the Document Object Model (DOM) and how does it relate to {element}?",
      "Which of the following is NOT a valid HTML {element}?",
      "What is the purpose of the {attribute} attribute in HTML forms?",
      "What does the {concept} specification define for {element}?",
      "What is the primary benefit of using {element} in modern HTML?",
      "How does HTML {element} handle {scenario}?",
      "What is the purpose of the {element} element in HTML {context}?",
      "Which HTML5 API allows {action}?",
      "What is the difference between {element1} and {element2} in HTML5?",
      "What are the cross-browser implications of using {element}?"
    ]
  },
  'css': {
    easy: [
      "Which CSS property is used to {action}?",
      "What is the correct way to {action} in CSS?",
      "How do you {action} in CSS?",
      "Which selector {action} in CSS?",
      "What is the purpose of the {property} property in CSS?",
      "How do you {action} using CSS {concept}?",
      "Which CSS value is used for {purpose}?",
      "What is the correct syntax for {concept} in CSS?",
      "Which statement is true about {concept} in CSS?",
      "What is the purpose of {selector} selector in CSS?"
    ],
    medium: [
      "What is the purpose of {property} in CSS3?",
      "Which of the following is NOT a valid way to {action} in CSS?",
      "What does the {value} value do for {property} property?",
      "What is the difference between {value1} and {value2} for {property}?",
      "Which CSS {property} would be most appropriate for {scenario}?",
      "What is a potential issue with using {property}: {value}?",
      "How would you optimize {property} for {purpose}?",
      "What is the rendering impact of {property} in CSS?",
      "Which CSS3 feature allows {action}?",
      "What are the advantages of using {property} over {alternative}?"
    ],
    advanced: [
      "What is the CSS Box Model and how does it affect {property}?",
      "Which of the following is NOT a valid CSS {concept}?",
      "What is the purpose of the {function} function in CSS {context}?",
      "What does the {concept} specification define for {property}?",
      "What is the primary benefit of using {property} in modern CSS?",
      "How does CSS {property} handle {scenario}?",
      "What is the purpose of the {at-rule} at-rule in CSS {context}?",
      "Which CSS feature allows {action}?",
      "What is the difference between {value1} and {value2} in advanced CSS?",
      "What are the performance implications of using {property}?"
    ]
  },
  // Databases
  'sql': {
    easy: [
      "Which SQL command is used to {action}?",
      "What is the correct way to {action} in SQL?",
      "How do you {action} in SQL?",
      "Which clause {action} in SQL?",
      "What is the purpose of the {clause} clause in SQL?",
      "How do you {action} using SQL {concept}?",
      "Which SQL function is used for {purpose}?",
      "What is the correct syntax for {concept} in SQL?",
      "Which statement is true about {concept} in SQL?",
      "What is the purpose of {function} function in SQL?"
    ],
    medium: [
      "What is the purpose of {clause} in SQL queries?",
      "Which of the following is NOT a valid way to {action} in SQL?",
      "What does the {function} function do in SQL?",
      "What is the difference between {clause1} and {clause2} in SQL?",
      "Which SQL {concept} would be most appropriate for {scenario}?",
      "What is a potential issue with using {clause} in {scenario}?",
      "How would you optimize {query} for {purpose}?",
      "What is the performance impact of {clause} in SQL?",
      "Which SQL feature allows {action}?",
      "What are the advantages of using {clause} over {alternative}?"
    ],
    advanced: [
      "What is database normalization and how does it affect {concept}?",
      "Which of the following is NOT a valid SQL {concept}?",
      "What is the purpose of the {function} function in SQL transactions?",
      "What does the {concept} specification define for {clause}?",
      "What is the primary benefit of using {concept} in advanced SQL?",
      "How does SQL {clause} handle {scenario}?",
      "What is the purpose of the {clause} clause in SQL {context}?",
      "Which SQL feature allows {action}?",
      "What is the difference between {function1} and {function2} in advanced SQL?",
      "What are the concurrency implications of using {clause}?"
    ]
  },
  // Algorithms and data structures
  'algorithms': {
    easy: [
      "What is the time complexity of {algorithm}?",
      "Which data structure uses {principle} principle?",
      "What is the best-case time complexity of {algorithm}?",
      "Which algorithm is used to {action}?",
      "What is the space complexity of {algorithm}?",
      "Which sorting algorithm is {property} and has {complexity} time complexity?",
      "What is the primary advantage of using {data_structure}?",
      "In {data_structure}, where are {values} located?",
      "What does the {notation} notation represent in algorithm analysis?",
      "Which data structure is most appropriate for implementing {algorithm}?"
    ],
    medium: [
      "What is the time complexity of {algorithm}?",
      "Which of the following is NOT a {paradigm} algorithm?",
      "What is the purpose of {technique}?",
      "In {data_structure}, what is the maximum {property}?",
      "What is the amortized time complexity of {operation}?",
      "Which {algorithm_type} algorithm uses a {data_structure}?",
      "What is the time complexity of {operation}?",
      "Which algorithm paradigm is used in {algorithm}?",
      "What is the primary advantage of {data_structure} over {alternative}?",
      "In {data_structure}, what is the time complexity of {operation}?"
    ],
    advanced: [
      "What is the time complexity of the {algorithm} algorithm?",
      "Which of the following algorithms has the best {property} for {problem}?",
      "What is the primary purpose of the {algorithm} method?",
      "In {field}, what is the time complexity of {algorithm}?",
      "What is the approximation ratio of the {algorithm}?",
      "Which {type} algorithm is used for {problem}?",
      "What is the time complexity of {algorithm}?",
      "In {context}, what is the primary purpose of {technique}?",
      "What is the primary advantage of using {data_structure}?",
      "Which algorithm is used to solve the {problem} problem?"
    ]
  },
  // Default template for other skills
  'default': {
    easy: [
      "What is the primary purpose of {concept} in {skill}?",
      "Which {concept} would you use to {action}?",
      "What is the correct approach to {action} in {skill}?",
      "How do you {action} using {concept}?",
      "What is the main benefit of {concept} in {skill}?",
      "Which {concept} is best suited for {scenario}?",
      "What happens when you {action} in {skill}?",
      "In {skill}, what is the function of {concept}?",
      "Which of the following is a valid {concept}?",
      "What is the difference between {concept1} and {concept2}?"
    ],
    medium: [
      "What is the purpose of {concept} in {skill}?",
      "Which of the following is NOT a valid approach to {action}?",
      "What are the advantages of {concept} over {alternative}?",
      "What is the difference between {concept1} and {concept2}?",
      "Which {concept} would be most appropriate for {scenario}?",
      "What is a potential issue with {concept} in {scenario}?",
      "How would you optimize {concept} for {purpose}?",
      "What is the impact of {concept} on {factor}?",
      "Which {concept} implements {pattern}?",
      "What are the best practices for {concept}?"
    ],
    advanced: [
      "What is the underlying principle of {concept}?",
      "Which of the following is NOT a valid {concept}?",
      "What is the purpose of {concept} in {context}?",
      "What does {concept} indicate in {skill}?",
      "What is the primary benefit of {concept}?",
      "How does {concept} handle {scenario}?",
      "What is the purpose of {concept} in {context}?",
      "Which feature allows {action}?",
      "What is the difference between {concept1} and {concept2}?",
      "What are the performance implications of {concept}?"
    ]
  }
};

// Generic replacements for placeholders
const replacements = {
  concept: ['data structures', 'functions', 'classes', 'objects', 'methods', 'variables', 'loops', 'conditionals', 'arrays', 'strings'],
  action: ['declare a variable', 'create a function', 'iterate through a collection', 'handle exceptions', 'manage memory', 'optimize performance', 'debug code', 'test functionality'],
  purpose: ['data encapsulation', 'code reusability', 'performance optimization', 'error handling', 'memory management', 'security'],
  scenario: ['handling large datasets', 'processing user input', 'managing concurrent operations', 'optimizing for mobile devices'],
  alternative: ['alternative approach', 'legacy method', 'manual implementation'],
  method: ['init', 'str', 'repr', 'len', 'iter', 'call', 'get', 'set'],
  function: ['map', 'filter', 'reduce', 'sort', 'find'],
  keyword: ['self', 'super', 'this', 'static', 'final', 'abstract'],
  operator: ['==', '===', '=~', '=>', '->'],
  syntax: ['async/await', 'arrow functions', 'template literals', 'destructuring'],
  object: ['Promise', 'Array', 'Object', 'Function'],
  type: ['Symbol', 'BigInt', 'Map', 'Set'],
  directive: ['use strict', 'use asm'],
  element: ['div', 'span', 'section', 'article', 'header', 'footer'],
  tag: ['script', 'style', 'link', 'meta'],
  attribute: ['class', 'id', 'data-*', 'aria-*'],
  property: ['display', 'position', 'flex', 'grid', 'transform', 'transition'],
  value: ['block', 'inline', 'flex', 'grid', 'relative', 'absolute'],
  selector: ['class', 'id', 'attribute', 'pseudo-class'],
  clause: ['SELECT', 'FROM', 'WHERE', 'GROUP BY', 'ORDER BY', 'HAVING'],
  // Add more replacements as needed
};

// Function to get a random item from an array
function getRandomItem(array) {
  return array[Math.floor(Math.random() * array.length)];
}

// Function to replace placeholders in a template
function fillTemplate(template, skill) {
  // Get the subject template for this skill, or use default
  const subjectTemplate = subjectTemplates[skill.toLowerCase()] || subjectTemplates['default'];

  // Replace placeholders with specific terms for this skill
  let filledTemplate = template;

  // Replace skill-specific placeholders
  filledTemplate = filledTemplate.replace(/{skill}/g, skill);

  // Replace generic placeholders with random values
  Object.keys(replacements).forEach(key => {
    const regex = new RegExp(`{${key}}`, 'g');
    if (replacements[key].length > 0) {
      filledTemplate = filledTemplate.replace(regex, getRandomItem(replacements[key]));
    }
  });

  // Handle special cases for specific placeholders
  filledTemplate = filledTemplate.replace(/{concept1}/g, getRandomItem(replacements.concept || ['concept A']));
  filledTemplate = filledTemplate.replace(/{concept2}/g, getRandomItem(replacements.concept || ['concept B']));
  filledTemplate = filledTemplate.replace(/{method1}/g, getRandomItem(replacements.method || ['method A']));
  filledTemplate = filledTemplate.replace(/{method2}/g, getRandomItem(replacements.method || ['method B']));
  filledTemplate = filledTemplate.replace(/{value1}/g, getRandomItem(replacements.value || ['value A']));
  filledTemplate = filledTemplate.replace(/{value2}/g, getRandomItem(replacements.value || ['value B']));
  filledTemplate = filledTemplate.replace(/{element1}/g, getRandomItem(replacements.element || ['element A']));
  filledTemplate = filledTemplate.replace(/{element2}/g, getRandomItem(replacements.element || ['element B']));
  filledTemplate = filledTemplate.replace(/{clause1}/g, getRandomItem(replacements.clause || ['clause A']));
  filledTemplate = filledTemplate.replace(/{clause2}/g, getRandomItem(replacements.clause || ['clause B']));
  filledTemplate = filledTemplate.replace(/{function1}/g, getRandomItem(replacements.function || ['function A']));
  filledTemplate = filledTemplate.replace(/{function2}/g, getRandomItem(replacements.function || ['function B']));

  return filledTemplate;
}

// Function to generate subject-specific questions for a skill
function generateSubjectQuestions(skill, difficulty) {
  // Get the subject template for this skill, or use default
  const subjectTemplate = subjectTemplates[skill.toLowerCase()] || subjectTemplates['default'];

  // Get templates for the specified difficulty level
  const templates = subjectTemplate[difficulty] || subjectTemplates['default'][difficulty];

  if (!templates) {
    console.log(`No templates found for ${skill} at ${difficulty} level`);
    return [];
  }

  // Generate questions by filling templates
  return templates.map(template => fillTemplate(template, skill));
}

// Function to fix coding task titles
function fixCodingTaskTitles(codingTasks, skill) {
  if (!codingTasks || !Array.isArray(codingTasks)) {
    return codingTasks;
  }

  return codingTasks.map((task, index) => {
    // Only fix tasks with generic titles
    if (task.title && task.title.includes('X problem')) {
      const difficulty = task.difficulty || 'medium';
      const subjectQuestions = generateSubjectQuestions(skill, difficulty);

      if (subjectQuestions.length > 0) {
        // Get a question appropriate for the difficulty level
        const questionIndex = index % subjectQuestions.length;
        const specificQuestion = subjectQuestions[questionIndex];

        // Create a more specific title
        let newTitle;
        switch (difficulty) {
          case 'easy':
            newTitle = `Implement a solution for: ${specificQuestion}`;
            break;
          case 'medium':
            newTitle = `Optimize implementation for: ${specificQuestion}`;
            break;
          case 'advanced':
            newTitle = `Design architecture for: ${specificQuestion}`;
            break;
          default:
            newTitle = `Solve: ${specificQuestion}`;
        }

        return {
          ...task,
          title: newTitle
        };
      }
    }

    // Return unchanged if not generic or if we couldn't generate a replacement
    return task;
  });
}

// Function to process a single file
function processFile(filePath) {
  try {
    // Read the file
    const fileContent = fs.readFileSync(filePath, 'utf8');
    const jsonData = JSON.parse(fileContent);

    // Check if this file has generic content that needs fixing
    const jsonString = JSON.stringify(jsonData);
    if (!jsonString.includes('X problem')) {
      // No generic content found, skip this file
      return false;
    }

    // Get the skill name
    const skill = jsonData.skill || path.basename(filePath, '.json');

    // Fix coding task titles if they exist and contain generic content
    if (jsonData.coding_tasks) {
      jsonData.coding_tasks = fixCodingTaskTitles(jsonData.coding_tasks, skill);
    }

    // Write the updated file
    fs.writeFileSync(filePath, JSON.stringify(jsonData, null, 2));

    console.log(`✓ Fixed generic content in ${filePath}`);
    return true;
  } catch (error) {
    console.error(`✗ Error processing ${filePath}: ${error.message}`);
    return false;
  }
}

// Main function to process all files
function processAllFiles() {
  console.log('Starting to fix remaining files with generic content...');

  // Get all JSON files in the skills directory
  const files = fs.readdirSync(skillsDir).filter(file => file.endsWith('.json'));

  let processedCount = 0;
  let errorCount = 0;

  // Process each file
  files.forEach(file => {
    const filePath = path.join(skillsDir, file);
    try {
      if (processFile(filePath)) {
        processedCount++;
      }
    } catch (error) {
      console.error(`✗ Error processing ${file}: ${error.message}`);
      errorCount++;
    }
  });

  console.log(`\nFinished processing files:`);
  console.log(`✓ Successfully processed: ${processedCount}`);
  console.log(`✗ Errors encountered: ${errorCount}`);
  console.log(`Total files checked: ${files.length}`);
}

// Run the script
processAllFiles();