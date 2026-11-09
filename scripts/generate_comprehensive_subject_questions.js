const fs = require('fs');
const path = require('path');

// Function to generate comprehensive subject-specific questions
function generateComprehensiveSubjectQuestions(subject) {
  // Normalize the subject name
  const normalizedSubject = subject.toLowerCase().replace(/[^a-z0-9]/g, '');

  // Define comprehensive subject-specific question templates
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
    python: {
      easy: [
        {
          question: "What is the primary use of Python's 'with' statement?",
          options: [
            "To create loops in Python programs",
            "To handle exceptions in Python code",
            "To automatically manage resource allocation and deallocation",
            "To define class constructors in Python"
          ],
          correct_answer: "To automatically manage resource allocation and deallocation"
        },
        {
          question: "Which data structure in Python is immutable?",
          options: [
            "List",
            "Dictionary",
            "Tuple",
            "Set"
          ],
          correct_answer: "Tuple"
        },
        {
          question: "What does the 'len()' function do in Python?",
          options: [
            "Calculates the mathematical length of a number",
            "Returns the number of items in an object",
            "Converts a string to lowercase",
            "Sorts elements in ascending order"
          ],
          correct_answer: "Returns the number of items in an object"
        },
        {
          question: "Which keyword is used to define a function in Python?",
          options: [
            "func",
            "function",
            "def",
            "define"
          ],
          correct_answer: "def"
        },
        {
          question: "What is the output of print(type([])) in Python?",
          options: [
            "<class 'list'>",
            "<class 'array'>",
            "<class 'tuple'>",
            "<class 'dict'>"
          ],
          correct_answer: "<class 'list'>"
        },
        {
          question: "How do you create a comment in Python?",
          options: [
            "// This is a comment",
            "# This is a comment",
            "/* This is a comment */",
            "<!-- This is a comment -->"
          ],
          correct_answer: "# This is a comment"
        },
        {
          question: "Which method adds an element to the end of a list in Python?",
          options: [
            "append()",
            "push()",
            "add()",
            "insert()"
          ],
          correct_answer: "append()"
        },
        {
          question: "What is the correct file extension for Python files?",
          options: [
            ".pyt",
            ".python",
            ".py",
            ".pt"
          ],
          correct_answer: ".py"
        },
        {
          question: "Which operator is used for exponentiation in Python?",
          options: [
            "^",
            "**",
            "^^",
            "exp"
          ],
          correct_answer: "**"
        },
        {
          question: "How do you start a loop that iterates through a range of numbers in Python?",
          options: [
            "for i in range(10):",
            "for i to 10:",
            "for i = 0; i < 10; i++",
            "loop i in 10:"
          ],
          correct_answer: "for i in range(10):"
        }
      ],
      medium: [
        {
          question: "What is the purpose of the __init__ method in a Python class?",
          options: [
            "To initialize static variables only",
            "To destroy class instances",
            "To initialize new instances of the class",
            "To define class methods"
          ],
          correct_answer: "To initialize new instances of the class"
        },
        {
          question: "Which of the following is NOT a valid way to handle exceptions in Python?",
          options: [
            "try-except block",
            "try-finally block",
            "try-except-finally block",
            "catch-throw block"
          ],
          correct_answer: "catch-throw block"
        },
        {
          question: "What does the 'self' parameter represent in Python class methods?",
          options: [
            "A reference to the class itself",
            "A reference to the current instance of the class",
            "A global variable",
            "A static method reference"
          ],
          correct_answer: "A reference to the current instance of the class"
        },
        {
          question: "Which data structure would you use for implementing a queue in Python?",
          options: [
            "Dictionary",
            "List",
            "collections.deque",
            "Set"
          ],
          correct_answer: "collections.deque"
        },
        {
          question: "What is the difference between '==' and 'is' operators in Python?",
          options: [
            "No difference, they are interchangeable",
            "'==' compares values, 'is' compares object identity",
            "'is' compares values, '==' compares object identity",
            "Both compare memory addresses"
          ],
          correct_answer: "'==' compares values, 'is' compares object identity"
        },
        {
          question: "What is a Python decorator?",
          options: [
            "A design pattern that adds behavior to objects",
            "A function that modifies the behavior of another function",
            "A method for organizing code in modules",
            "A way to create class hierarchies"
          ],
          correct_answer: "A function that modifies the behavior of another function"
        },
        {
          question: "Which method is called when an object is deleted in Python?",
          options: [
            "__delete__",
            "__del__",
            "__destroy__",
            "__remove__"
          ],
          correct_answer: "__del__"
        },
        {
          question: "What is the purpose of the 'global' keyword in Python?",
          options: [
            "To declare global variables",
            "To import global modules",
            "To access global variables inside a function",
            "To define global constants"
          ],
          correct_answer: "To access global variables inside a function"
        },
        {
          question: "Which of the following is a correct way to import a module in Python?",
          options: [
            "import module_name",
            "include module_name",
            "using module_name",
            "require module_name"
          ],
          correct_answer: "import module_name"
        },
        {
          question: "What does the 'yield' keyword do in Python?",
          options: [
            "Terminates a function",
            "Returns a value from a function",
            "Creates a generator function",
            "Pauses execution of a program"
          ],
          correct_answer: "Creates a generator function"
        }
      ],
      advanced: [
        {
          question: "What is the Global Interpreter Lock (GIL) in Python?",
          options: [
            "A security feature that prevents code injection",
            "A mechanism that allows multiple threads to run simultaneously",
            "A mutex that protects access to Python objects",
            "A compiler optimization technique"
          ],
          correct_answer: "A mutex that protects access to Python objects"
        },
        {
          question: "Which of the following is true about Python's garbage collection?",
          options: [
            "Python uses only reference counting for garbage collection",
            "Python uses mark-and-sweep algorithm exclusively",
            "Python uses reference counting with cycle detection",
            "Python requires manual memory management"
          ],
          correct_answer: "Python uses reference counting with cycle detection"
        },
        {
          question: "What is the purpose of the __slots__ attribute in Python classes?",
          options: [
            "To define private class members",
            "To restrict the attributes that can be added to instances",
            "To create static class variables",
            "To define class methods"
          ],
          correct_answer: "To restrict the attributes that can be added to instances"
        },
        {
          question: "What does the 'async' keyword indicate in Python?",
          options: [
            "A function that runs in a separate thread",
            "A function that can be paused and resumed",
            "A function that handles exceptions asynchronously",
            "A function that performs I/O operations"
          ],
          correct_answer: "A function that can be paused and resumed"
        },
        {
          question: "Which of the following is NOT a valid Python descriptor?",
          options: [
            "__get__",
            "__set__",
            "__delete__",
            "__call__"
          ],
          correct_answer: "__call__"
        },
        {
          question: "What is the purpose of the 'metaclass' in Python?",
          options: [
            "To define abstract base classes",
            "To create classes dynamically",
            "To control class creation process",
            "To implement inheritance"
          ],
          correct_answer: "To control class creation process"
        },
        {
          question: "What does the 'MRO' stand for in Python's method resolution order?",
          options: [
            "Method Resolution Order",
            "Module Resolution Order",
            "Memory Reference Optimization",
            "Multiple Return Objects"
          ],
          correct_answer: "Method Resolution Order"
        },
        {
          question: "Which Python feature allows customization of attribute access?",
          options: [
            "__getattr__ and __setattr__",
            "__get__ and __set__",
            "__access__ and __modify__",
            "__read__ and __write__"
          ],
          correct_answer: "__getattr__ and __setattr__"
        },
        {
          question: "What is the primary benefit of using context managers in Python?",
          options: [
            "Improved code readability",
            "Automatic resource management",
            "Enhanced security",
            "Faster execution"
          ],
          correct_answer: "Automatic resource management"
        },
        {
          question: "What is the purpose of the 'super()' function in Python?",
          options: [
            "To call parent class methods",
            "To access global variables",
            "To create inheritance hierarchies",
            "To optimize function calls"
          ],
          correct_answer: "To call parent class methods"
        }
      ]
    },
    javascript: {
      easy: [
        {
          question: "Which keyword is used to declare a variable that cannot be reassigned in JavaScript?",
          options: [
            "var",
            "let",
            "const",
            "static"
          ],
          correct_answer: "const"
        },
        {
          question: "What is the correct way to write an 'if' statement in JavaScript?",
          options: [
            "if i = 5 then",
            "if (i == 5)",
            "if i == 5",
            "if i = 5"
          ],
          correct_answer: "if (i == 5)"
        },
        {
          question: "How do you create a function in JavaScript?",
          options: [
            "function: myFunction()",
            "function myFunction()",
            "function = myFunction()",
            "create myFunction()"
          ],
          correct_answer: "function myFunction()"
        },
        {
          question: "Which method adds an element to the end of an array in JavaScript?",
          options: [
            "append()",
            "push()",
            "addToEnd()",
            "insert()"
          ],
          correct_answer: "push()"
        },
        {
          question: "What is the output of typeof null in JavaScript?",
          options: [
            "null",
            "undefined",
            "object",
            "boolean"
          ],
          correct_answer: "object"
        },
        {
          question: "How do you write a comment in JavaScript?",
          options: [
            "<!-- This is a comment -->",
            "// This is a comment",
            "# This is a comment",
            "/* This is a comment */"
          ],
          correct_answer: "// This is a comment"
        },
        {
          question: "Which operator is used for strict equality comparison in JavaScript?",
          options: [
            "=",
            "==",
            "===",
            "!=="
          ],
          correct_answer: "==="
        },
        {
          question: "What is the correct way to declare an array in JavaScript?",
          options: [
            "var colors = []",
            "var colors = {}",
            "var colors = array()",
            "var colors = new Array[]"
          ],
          correct_answer: "var colors = []"
        },
        {
          question: "Which event occurs when the user clicks on an HTML element?",
          options: [
            "onchange",
            "onmouseclick",
            "onclick",
            "onmouseover"
          ],
          correct_answer: "onclick"
        },
        {
          question: "How do you find the number of elements in an array?",
          options: [
            "array.size",
            "array.length",
            "array.count",
            "array.size()"
          ],
          correct_answer: "array.length"
        }
      ],
      medium: [
        {
          question: "What is the purpose of the 'this' keyword in JavaScript?",
          options: [
            "Refers to the global object always",
            "Refers to the function that is being executed",
            "Refers to the object that owns the function",
            "Refers to the parent scope"
          ],
          correct_answer: "Refers to the object that owns the function"
        },
        {
          question: "Which of the following is NOT a valid way to define a JavaScript class?",
          options: [
            "class MyClass {}",
            "function MyClass() {}",
            "var MyClass = class {}",
            "MyClass: class {}"
          ],
          correct_answer: "MyClass: class {}"
        },
        {
          question: "What does the '===' operator do in JavaScript?",
          options: [
            "Assigns a value to a variable",
            "Compares values only",
            "Compares both value and type",
            "Compares object references"
          ],
          correct_answer: "Compares both value and type"
        },
        {
          question: "What is a closure in JavaScript?",
          options: [
            "A function with no parameters",
            "A function that returns another function",
            "A function bundled with its lexical environment",
            "A function that closes the browser window"
          ],
          correct_answer: "A function bundled with its lexical environment"
        },
        {
          question: "Which method is used to convert a JSON string to a JavaScript object?",
          options: [
            "JSON.parse()",
            "JSON.stringify()",
            "JSON.toObject()",
            "JSON.convert()"
          ],
          correct_answer: "JSON.parse()"
        },
        {
          question: "What is the difference between 'let' and 'var' in JavaScript?",
          options: [
            "No difference, they are interchangeable",
            "'let' has block scope, 'var' has function scope",
            "'var' has block scope, 'let' has function scope",
            "'let' is for constants, 'var' is for variables"
          ],
          correct_answer: "'let' has block scope, 'var' has function scope"
        },
        {
          question: "What does the 'async/await' syntax provide in JavaScript?",
          options: [
            "Better error handling",
            "Synchronous execution of asynchronous code",
            "Faster code execution",
            "Automatic memory management"
          ],
          correct_answer: "Synchronous execution of asynchronous code"
        },
        {
          question: "Which of the following is true about JavaScript prototypes?",
          options: [
            "They are used for data encapsulation",
            "They enable inheritance between objects",
            "They are used for error handling",
            "They are used for module imports"
          ],
          correct_answer: "They enable inheritance between objects"
        },
        {
          question: "What is the purpose of the 'map()' method in JavaScript arrays?",
          options: [
            "To filter array elements",
            "To transform each element and return a new array",
            "To reduce array to a single value",
            "To sort array elements"
          ],
          correct_answer: "To transform each element and return a new array"
        },
        {
          question: "How do you handle errors in JavaScript?",
          options: [
            "try-catch block",
            "if-else statements",
            "error-checking functions",
            "debugger statements"
          ],
          correct_answer: "try-catch block"
        }
      ],
      advanced: [
        {
          question: "What is the Event Loop in JavaScript?",
          options: [
            "A loop that handles DOM events",
            "A mechanism that handles asynchronous callbacks",
            "A loop that iterates through arrays",
            "A function that creates event listeners"
          ],
          correct_answer: "A mechanism that handles asynchronous callbacks"
        },
        {
          question: "Which of the following is true about JavaScript's 'this' binding?",
          options: [
            "It's always bound to the global object",
            "It's determined by how a function is called",
            "It's determined when a function is defined",
            "It cannot be changed once set"
          ],
          correct_answer: "It's determined by how a function is called"
        },
        {
          question: "What is the purpose of the 'bind()' method in JavaScript?",
          options: [
            "To bind HTML elements to events",
            "To permanently bind 'this' to a specific object",
            "To create a copy of an object",
            "To bind CSS classes to elements"
          ],
          correct_answer: "To permanently bind 'this' to a specific object"
        },
        {
          question: "What does the 'Promise' object represent in JavaScript?",
          options: [
            "A guarantee that code will execute",
            "A value that may be available now, or in the future, or never",
            "A function that executes immediately",
            "An error handling mechanism"
          ],
          correct_answer: "A value that may be available now, or in the future, or never"
        },
        {
          question: "Which of the following is NOT a valid JavaScript module export?",
          options: [
            "export default function myFunc() {}",
            "export const myVar = 42;",
            "export { myFunc, myVar };",
            "exports myFunc = function() {};"
          ],
          correct_answer: "exports myFunc = function() {};"
        },
        {
          question: "What is the purpose of the 'Symbol' data type in JavaScript?",
          options: [
            "To represent mathematical symbols",
            "To create unique identifiers for object properties",
            "To define special characters",
            "To represent currency symbols"
          ],
          correct_answer: "To create unique identifiers for object properties"
        },
        {
          question: "What does the 'Object.freeze()' method do?",
          options: [
            "Deletes an object permanently",
            "Prevents new properties from being added and existing properties from being modified",
            "Locks an object so it can't be referenced",
            "Converts an object to a frozen string"
          ],
          correct_answer: "Prevents new properties from being added and existing properties from being modified"
        },
        {
          question: "What is the difference between 'call' and 'apply' methods?",
          options: [
            "No difference, they are identical",
            "'call' accepts arguments as array, 'apply' as individual parameters",
            "'apply' accepts arguments as array, 'call' as individual parameters",
            "'call' is for functions, 'apply' is for objects"
          ],
          correct_answer: "'apply' accepts arguments as array, 'call' as individual parameters"
        },
        {
          question: "What is the purpose of the 'Proxy' object in JavaScript?",
          options: [
            "To handle HTTP requests",
            "To create a virtualized wrapper for another object",
            "To manage memory allocation",
            "To optimize function execution"
          ],
          correct_answer: "To create a virtualized wrapper for another object"
        },
        {
          question: "What does the 'use strict' directive do in JavaScript?",
          options: [
            "Enables strict mode for stricter error checking",
            "Forces the browser to use strict CSS",
            "Makes JavaScript execute faster",
            "Restricts access to global variables"
          ],
          correct_answer: "Enables strict mode for stricter error checking"
        }
      ]
    },
    java: {
      easy: [
        {
          question: "Which keyword is used to define a class in Java?",
          options: [
            "class",
            "Class",
            "struct",
            "object"
          ],
          correct_answer: "class"
        },
        {
          question: "What is the entry point of a Java application?",
          options: [
            "main()",
            "start()",
            "init()",
            "run()"
          ],
          correct_answer: "main()"
        },
        {
          question: "Which data type is used to store text in Java?",
          options: [
            "String",
            "Char",
            "Text",
            "str"
          ],
          correct_answer: "String"
        },
        {
          question: "How do you create a single-line comment in Java?",
          options: [
            "// This is a comment",
            "# This is a comment",
            "/* This is a comment */",
            "<!-- This is a comment -->"
          ],
          correct_answer: "// This is a comment"
        },
        {
          question: "Which keyword is used to inherit a class in Java?",
          options: [
            "inherits",
            "extends",
            "implements",
            "derives"
          ],
          correct_answer: "extends"
        },
        {
          question: "What is the size of an int data type in Java?",
          options: [
            "16 bits",
            "32 bits",
            "64 bits",
            "8 bits"
          ],
          correct_answer: "32 bits"
        },
        {
          question: "Which method is used to get the length of an array in Java?",
          options: [
            "length()",
            "size()",
            "length",
            "getSize()"
          ],
          correct_answer: "length"
        },
        {
          question: "Which access modifier makes a method accessible only within the same class?",
          options: [
            "public",
            "protected",
            "private",
            "default"
          ],
          correct_answer: "private"
        },
        {
          question: "What is the correct way to create an object in Java?",
          options: [
            "ClassName obj = new ClassName();",
            "ClassName obj = ClassName();",
            "obj = new ClassName;",
            "ClassName obj();"
          ],
          correct_answer: "ClassName obj = new ClassName();"
        },
        {
          question: "Which keyword is used to prevent a class from being inherited?",
          options: [
            "private",
            "protected",
            "final",
            "static"
          ],
          correct_answer: "final"
        }
      ],
      medium: [
        {
          question: "What is the purpose of the 'finally' block in Java exception handling?",
          options: [
            "To catch exceptions",
            "To throw exceptions",
            "To execute code regardless of whether an exception occurs",
            "To terminate the program"
          ],
          correct_answer: "To execute code regardless of whether an exception occurs"
        },
        {
          question: "Which collection class in Java allows duplicate elements and maintains insertion order?",
          options: [
            "HashSet",
            "TreeSet",
            "ArrayList",
            "HashMap"
          ],
          correct_answer: "ArrayList"
        },
        {
          question: "What is the difference between 'equals()' and '==' in Java?",
          options: [
            "No difference, they are interchangeable",
            "'equals()' compares object references, '==' compares values",
            "'==' compares object references, 'equals()' compares values",
            "Both compare memory addresses"
          ],
          correct_answer: "'==' compares object references, 'equals()' compares values"
        },
        {
          question: "Which keyword is used to implement an interface in Java?",
          options: [
            "extends",
            "implements",
            "inherits",
            "interface"
          ],
          correct_answer: "implements"
        },
        {
          question: "What is the purpose of the 'static' keyword in Java?",
          options: [
            "To make variables and methods belong to the class rather than instances",
            "To prevent inheritance",
            "To make methods private",
            "To optimize performance"
          ],
          correct_answer: "To make variables and methods belong to the class rather than instances"
        },
        {
          question: "Which of the following is true about Java constructors?",
          options: [
            "They have a return type",
            "They cannot be overloaded",
            "They have the same name as the class",
            "They are called automatically when an object is destroyed"
          ],
          correct_answer: "They have the same name as the class"
        },
        {
          question: "What is method overloading in Java?",
          options: [
            "Defining multiple methods with the same name but different return types",
            "Defining multiple methods with the same name but different parameters",
            "Redefining a method in a subclass",
            "Creating multiple classes with the same name"
          ],
          correct_answer: "Defining multiple methods with the same name but different parameters"
        },
        {
          question: "Which Java keyword is used to explicitly call a garbage collector?",
          options: [
            "collect()",
            "gc()",
            "System.gc()",
            "garbage.collect()"
          ],
          correct_answer: "System.gc()"
        },
        {
          question: "What is the purpose of the 'super' keyword in Java?",
          options: [
            "To refer to the current class instance",
            "To call the parent class constructor",
            "To access static methods",
            "To define superclass methods"
          ],
          correct_answer: "To call the parent class constructor"
        },
        {
          question: "Which of the following is NOT a valid access modifier in Java?",
          options: [
            "public",
            "private",
            "protected",
            "internal"
          ],
          correct_answer: "internal"
        }
      ],
      advanced: [
        {
          question: "What is the Java Virtual Machine (JVM)?",
          options: [
            "A physical machine that runs Java code",
            "An interpreter for JavaScript code",
            "A virtual machine that executes Java bytecode",
            "A compiler that converts Java to machine code"
          ],
          correct_answer: "A virtual machine that executes Java bytecode"
        },
        {
          question: "Which of the following is true about Java's garbage collection?",
          options: [
            "Java requires manual memory management",
            "Java uses reference counting exclusively",
            "Java automatically reclaims unused memory",
            "Java has no garbage collection mechanism"
          ],
          correct_answer: "Java automatically reclaims unused memory"
        },
        {
          question: "What is the purpose of the 'volatile' keyword in Java?",
          options: [
            "To make variables immutable",
            "To ensure visibility of changes across threads",
            "To optimize variable access",
            "To prevent variable modification"
          ],
          correct_answer: "To ensure visibility of changes across threads"
        },
        {
          question: "What does the 'synchronized' keyword do in Java?",
          options: [
            "Speeds up method execution",
            "Ensures only one thread can execute a method or block at a time",
            "Encrypts data for security",
            "Compresses data for storage"
          ],
          correct_answer: "Ensures only one thread can execute a method or block at a time"
        },
        {
          question: "Which Java feature allows a class to inherit from multiple sources?",
          options: [
            "Multiple inheritance of classes",
            "Interfaces",
            "Abstract classes",
            "Packages"
          ],
          correct_answer: "Interfaces"
        },
        {
          question: "What is the purpose of Java generics?",
          options: [
            "To enable multiple inheritance",
            "To provide type safety and eliminate casting",
            "To improve runtime performance",
            "To create dynamic classes"
          ],
          correct_answer: "To provide type safety and eliminate casting"
        },
        {
          question: "What is the Java Memory Model (JMM)?",
          options: [
            "A model that describes computer memory architecture",
            "A specification that defines how threads interact through memory",
            "A diagram showing Java heap structure",
            "A model for database connections"
          ],
          correct_answer: "A specification that defines how threads interact through memory"
        },
        {
          question: "Which of the following is true about Java annotations?",
          options: [
            "They are comments that are ignored by the compiler",
            "They provide metadata about code but don't affect execution",
            "They are used to define new keywords in Java",
            "They replace the need for interfaces"
          ],
          correct_answer: "They provide metadata about code but don't affect execution"
        },
        {
          question: "What is the purpose of the 'transient' keyword in Java?",
          options: [
            "To make variables temporary",
            "To prevent variables from being serialized",
            "To optimize variable access",
            "To indicate variables that change frequently"
          ],
          correct_answer: "To prevent variables from being serialized"
        },
        {
          question: "What does the 'final' keyword do when applied to a method in Java?",
          options: [
            "Makes the method private",
            "Prevents the method from being overridden",
            "Makes the method static",
            "Marks the method for final execution"
          ],
          correct_answer: "Prevents the method from being overridden"
        }
      ]
    },
    // Default template for other subjects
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
        },
        {
          question: `What is the primary purpose of ${subject} in software development?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Fundamental approach to ${subject} design`
        },
        {
          question: `What is the main advantage of using ${subject} for development?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Core technique for ${subject} optimization`
        },
        {
          question: `Which of the following is a fundamental concept in ${subject}?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Fundamental approach to ${subject} design`
        },
        {
          question: `In ${subject}, what does the term X refer to in this context?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Key concept in ${subject} implementation`
        },
        {
          question: `How does ${subject} address performance optimization?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Fundamental approach to ${subject} design`
        },
        {
          question: `What is the best practice for error handling in ${subject}?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Key concept in ${subject} implementation`
        },
        {
          question: `What is the correct syntax for implementing ${subject} features?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Core technique for ${subject} optimization`
        },
        {
          question: `Which ${subject} component is responsible for specific functionality?`,
          options: [
            `Key concept in ${subject} implementation`,
            `Core technique for ${subject} optimization`,
            `Fundamental approach to ${subject} design`,
            `Critical aspect of ${subject} architecture`
          ],
          correct_answer: `Critical aspect of ${subject} architecture`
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
        },
        {
          question: `What are the trade-offs between different approaches in ${subject}?`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `Explain the challenges you might face when scaling a ${subject} application.`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        },
        {
          question: `How does ${subject} address security challenges?`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `Discuss the future trends and evolution of ${subject}.`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        },
        {
          question: `Describe the implementation of design patterns in ${subject}.`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `Discuss how you would mentor a junior developer in ${subject}.`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        },
        {
          question: `Explain how ${subject} handles memory management in real-world applications.`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `Describe a scenario where ${subject} would be the preferred solution.`,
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
        },
        {
          question: `Create a function that solves a common algorithmic problem in ${subject}.`,
          type: "coding",
          evaluation_type: "code_test"
        },
        {
          question: `What are the debugging techniques for ${subject} applications?`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `How would you optimize a ${subject} application for better user experience?`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        },
        {
          question: `Refactor a legacy component to improve maintainability in ${subject}.`,
          type: "coding",
          evaluation_type: "code_test"
        },
        {
          question: `Explain the architecture of a large-scale ${subject} system.`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        },
        {
          question: `How does ${subject} address security challenges?`,
          type: "text",
          expected_keywords: [
            subject.toLowerCase(),
            "implementation",
            "best practices"
          ]
        },
        {
          question: `Walk me through your approach to testing ${subject} applications.`,
          type: "voice",
          expected_keywords: [
            subject.toLowerCase(),
            "approach",
            "solution"
          ]
        },
        {
          question: `Implement a concurrency model for ${subject} systems.`,
          type: "coding",
          evaluation_type: "code_test"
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
    const newQuestions = generateComprehensiveSubjectQuestions(subject);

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

  console.log(`\nComprehensive subject-specific question generation process completed.`);
  console.log(`Processed ${processedCount} skill files.`);
  console.log(`Successfully updated ${successCount} skill files.`);
}

// Run the script
main();