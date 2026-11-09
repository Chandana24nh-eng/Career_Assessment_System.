const fs = require('fs');
const path = require('path');

// Function to generate subject-specific questions
function generateSubjectSpecificQuestions(subject) {
  // Normalize the subject name
  const normalizedSubject = subject.toLowerCase().replace(/[^a-z0-9]/g, '');

  // Define subject-specific question templates
  const subjectTemplates = {
    algorithms: {
      easy: [
        {
          question: "What is the time complexity of binary search in a sorted array?",
          options: [
            "O(n)",
            "O(log n)",
            "O(n log n)",
            "O(1)"
          ],
          correct_answer: "O(log n)"
        },
        {
          question: "Which data structure uses LIFO (Last In, First Out) principle?",
          options: [
            "Queue",
            "Array",
            "Stack",
            "Linked List"
          ],
          correct_answer: "Stack"
        },
        {
          question: "What is the best-case time complexity of bubble sort?",
          options: [
            "O(n²)",
            "O(n log n)",
            "O(n)",
            "O(1)"
          ],
          correct_answer: "O(n)"
        },
        {
          question: "Which algorithm is used to find the shortest path in a weighted graph?",
          options: [
            "Depth-First Search",
            "Breadth-First Search",
            "Dijkstra's Algorithm",
            "Binary Search"
          ],
          correct_answer: "Dijkstra's Algorithm"
        },
        {
          question: "What is the space complexity of a recursive function with n recursive calls?",
          options: [
            "O(1)",
            "O(n)",
            "O(log n)",
            "O(n²)"
          ],
          correct_answer: "O(n)"
        },
        {
          question: "Which sorting algorithm is stable and has O(n log n) time complexity?",
          options: [
            "Quick Sort",
            "Heap Sort",
            "Merge Sort",
            "Selection Sort"
          ],
          correct_answer: "Merge Sort"
        },
        {
          question: "What is the primary advantage of using a hash table?",
          options: [
            "Ordered storage",
            "Fast insertion and retrieval",
            "Memory efficiency",
            "Sorted elements"
          ],
          correct_answer: "Fast insertion and retrieval"
        },
        {
          question: "In a binary search tree, where are smaller values located relative to the root?",
          options: [
            "In the right subtree",
            "In the left subtree",
            "At the root",
            "In leaf nodes"
          ],
          correct_answer: "In the left subtree"
        },
        {
          question: "What does the Big O notation represent in algorithm analysis?",
          options: [
            "Best case performance",
            "Average case performance",
            "Worst case performance",
            "Exact performance"
          ],
          correct_answer: "Worst case performance"
        },
        {
          question: "Which data structure is most appropriate for implementing BFS (Breadth-First Search)?",
          options: [
            "Stack",
            "Array",
            "Queue",
            "Tree"
          ],
          correct_answer: "Queue"
        }
      ],
      medium: [
        {
          question: "What is the time complexity of building a heap from an unordered array?",
          options: [
            "O(n)",
            "O(n log n)",
            "O(log n)",
            "O(n²)"
          ],
          correct_answer: "O(n)"
        },
        {
          question: "Which of the following is NOT a divide and conquer algorithm?",
          options: [
            "Merge Sort",
            "Quick Sort",
            "Binary Search",
            "Heap Sort"
          ],
          correct_answer: "Heap Sort"
        },
        {
          question: "What is the purpose of dynamic programming?",
          options: [
            "To reduce space complexity",
            "To solve problems with overlapping subproblems",
            "To improve code readability",
            "To parallelize algorithms"
          ],
          correct_answer: "To solve problems with overlapping subproblems"
        },
        {
          question: "In a red-black tree, what is the maximum height of a tree with n nodes?",
          options: [
            "O(log n)",
            "O(n)",
            "O(n log n)",
            "O(√n)"
          ],
          correct_answer: "O(log n)"
        },
        {
          question: "What is the amortized time complexity of insertion in a dynamic array?",
          options: [
            "O(1)",
            "O(n)",
            "O(log n)",
            "O(n²)"
          ],
          correct_answer: "O(1)"
        },
        {
          question: "Which graph traversal algorithm uses a stack?",
          options: [
            "Breadth-First Search",
            "Depth-First Search",
            "Dijkstra's Algorithm",
            "Bellman-Ford Algorithm"
          ],
          correct_answer: "Depth-First Search"
        },
        {
          question: "What is the time complexity of finding the median in a sorted array?",
          options: [
            "O(n)",
            "O(log n)",
            "O(1)",
            "O(n log n)"
          ],
          correct_answer: "O(1)"
        },
        {
          question: "Which algorithm paradigm is used in the Floyd-Warshall algorithm?",
          options: [
            "Greedy",
            "Divide and Conquer",
            "Dynamic Programming",
            "Backtracking"
          ],
          correct_answer: "Dynamic Programming"
        },
        {
          question: "What is the primary advantage of AVL trees over regular binary search trees?",
          options: [
            "Better space complexity",
            "Guaranteed balanced height",
            "Faster insertion",
            "Simpler implementation"
          ],
          correct_answer: "Guaranteed balanced height"
        },
        {
          question: "In the Union-Find data structure, what is the time complexity of the union operation with path compression?",
          options: [
            "O(1)",
            "O(log n)",
            "O(n)",
            "O(α(n)) where α is the inverse Ackermann function"
          ],
          correct_answer: "O(α(n)) where α is the inverse Ackermann function"
        }
      ],
      advanced: [
        {
          question: "What is the time complexity of the KMP string matching algorithm?",
          options: [
            "O(n + m) where n is text length and m is pattern length",
            "O(n * m)",
            "O(n log m)",
            "O(m log n)"
          ],
          correct_answer: "O(n + m) where n is text length and m is pattern length"
        },
        {
          question: "Which of the following algorithms has the best average-case performance for finding the kth smallest element?",
          options: [
            "Sorting the array first",
            "Using a min-heap",
            "Using Quickselect",
            "Using a balanced BST"
          ],
          correct_answer: "Using Quickselect"
        },
        {
          question: "What is the primary purpose of the Ford-Fulkerson method?",
          options: [
            "Finding shortest paths",
            "Solving maximum flow problems",
            "Detecting cycles in graphs",
            "Sorting networks"
          ],
          correct_answer: "Solving maximum flow problems"
        },
        {
          question: "In computational geometry, what is the time complexity of finding the convex hull using Graham's scan?",
          options: [
            "O(n)",
            "O(n log n)",
            "O(n²)",
            "O(n³)"
          ],
          correct_answer: "O(n log n)"
        },
        {
          question: "What is the approximation ratio of the greedy algorithm for the set cover problem?",
          options: [
            "2-approximation",
            "ln(n)-approximation",
            "3-approximation",
            "No approximation guarantee"
          ],
          correct_answer: "ln(n)-approximation"
        },
        {
          question: "Which randomized algorithm is used for primality testing?",
          options: [
            "Miller-Rabin test",
            "Sieve of Eratosthenes",
            "Euclidean algorithm",
            "Fermat's little theorem"
          ],
          correct_answer: "Miller-Rabin test"
        },
        {
          question: "What is the time complexity of matrix multiplication using Strassen's algorithm?",
          options: [
            "O(n²)",
            "O(n².81)",
            "O(n³)",
            "O(n².38)"
          ],
          correct_answer: "O(n².81)"
        },
        {
          question: "In external sorting, what is the primary purpose of replacement selection?",
          options: [
            "To reduce memory usage",
            "To create longer sorted runs",
            "To improve CPU utilization",
            "To reduce disk I/O operations"
          ],
          correct_answer: "To create longer sorted runs"
        },
        {
          question: "What is the primary advantage of using a Bloom filter?",
          options: [
            "Exact membership testing",
            "Space-efficient probabilistic membership testing",
            "Ordered data storage",
            "Fast deletion operations"
          ],
          correct_answer: "Space-efficient probabilistic membership testing"
        },
        {
          question: "Which algorithm is used to solve the maximum bipartite matching problem?",
          options: [
            "Hungarian algorithm",
            "Hopcroft-Karp algorithm",
            "Edmonds-Karp algorithm",
            "Kuhn-Munkres algorithm"
          ],
          correct_answer: "Hopcroft-Karp algorithm"
        }
      ]
    },
    // Add more subjects as needed
    default: {
      easy: [
        {
          question: `What is a fundamental concept in ${subject}?`,
          options: [
            `Essential principle for effective ${subject} development`,
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`
          ],
          correct_answer: `Core technique for ${subject} optimization`
        },
        {
          question: `Which principle promotes better organization in ${subject}?`,
          options: [
            `Critical aspect of ${subject} architecture`,
            `Important consideration in ${subject} projects`,
            `Common pattern in ${subject} applications`,
            `Standard practice for ${subject} maintenance`
          ],
          correct_answer: `Common pattern in ${subject} applications`
        }
      ],
      medium: [
        {
          question: `Explain the role of frameworks in ${subject} development.`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `How would you troubleshoot performance issues in a ${subject} system?`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        }
      ],
      advanced: [
        {
          question: `Design an API for a service using ${subject}.`,
          type: "coding",
          evaluation_type: "code_test"
        },
        {
          question: `Explain how you would integrate ${subject} with other technologies.`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        }
      ]
    }
  };

  // Return subject-specific questions if available, otherwise return default
  return subjectTemplates[normalizedSubject] || subjectTemplates.default;
}

// Function to improve question quality in a skill file
function improveSkillQuestions(skillFilePath) {
  try {
    // Read the existing skill file
    const skillData = JSON.parse(fs.readFileSync(skillFilePath, 'utf8'));

    // Get the subject name
    const subject = skillData.skill;

    // Generate subject-specific questions
    const newQuestions = generateSubjectSpecificQuestions(subject);

    // Replace questions with new, higher quality ones
    skillData.questions = newQuestions;

    // Write the updated skill file
    fs.writeFileSync(skillFilePath, JSON.stringify(skillData, null, 2));

    console.log(`Successfully improved questions in ${skillFilePath}`);
    return true;
  } catch (error) {
    console.error(`Error improving questions in ${skillFilePath}:`, error.message);
    return false;
  }
}

// Main function to process all skill files
function main() {
  const skillsDir = path.join(__dirname, '..', 'data', 'skills');

  // Check if the directory exists
  if (!fs.existsSync(skillsDir)) {
    console.error(`Skills directory not found: ${skillsDir}`);
    return;
  }

  // Read all files in the skills directory
  const skillFiles = fs.readdirSync(skillsDir);

  // Counter for processed files
  let processedCount = 0;
  let successCount = 0;

  // Process each skill file
  skillFiles.forEach(file => {
    if (path.extname(file) === '.json') {
      processedCount++;
      const filePath = path.join(skillsDir, file);
      if (improveSkillQuestions(filePath)) {
        successCount++;
      }
    }
  });

  console.log(`\nSubject-specific question generation process completed.`);
  console.log(`Processed ${processedCount} skill files.`);
  console.log(`Successfully updated ${successCount} skill files.`);
}

// Run the script
main();