import json
import os
import random
import uuid

# Define comprehensive question banks for common technical skills
SKILL_QUESTION_BANKS = {
    "python": {
        "easy": [
            {
                "question": "What is the correct way to create a function in Python?",
                "options": [
                    "A. function myFunction():",
                    "B. def myFunction():",
                    "C. create myFunction():",
                    "D. func myFunction():"
                ],
                "correct_answer": "B. def myFunction():"
            },
            {
                "question": "Which data type is immutable in Python?",
                "options": [
                    "A. List",
                    "B. Dictionary",
                    "C. Tuple",
                    "D. Set"
                ],
                "correct_answer": "C. Tuple"
            },
            {
                "question": "What does the 'len()' function do in Python?",
                "options": [
                    "A. Returns the length of an object",
                    "B. Creates a new variable",
                    "C. Deletes an object",
                    "D. Converts data types"
                ],
                "correct_answer": "A. Returns the length of an object"
            },
            {
                "question": "Which keyword is used to define a class in Python?",
                "options": [
                    "A. class",
                    "B. def",
                    "C. object",
                    "D. struct"
                ],
                "correct_answer": "A. class"
            },
            {
                "question": "What is the output of print(2 ** 3) in Python?",
                "options": [
                    "A. 6",
                    "B. 8",
                    "C. 9",
                    "D. 5"
                ],
                "correct_answer": "B. 8"
            },
            {
                "question": "Which of the following is a valid variable name in Python?",
                "options": [
                    "A. 2var",
                    "B. var-name",
                    "C. var_name",
                    "D. var name"
                ],
                "correct_answer": "C. var_name"
            },
            {
                "question": "What is the correct file extension for Python files?",
                "options": [
                    "A. .pyt",
                    "B. .python",
                    "C. .py",
                    "D. .pt"
                ],
                "correct_answer": "C. .py"
            },
            {
                "question": "Which method can be used to remove whitespace from the beginning and end of a string?",
                "options": [
                    "A. strip()",
                    "B. trim()",
                    "C. remove()",
                    "D. cut()"
                ],
                "correct_answer": "A. strip()"
            },
            {
                "question": "What is the output of print(type(1J))?",
                "options": [
                    "A. <class 'int'>",
                    "B. <class 'complex'>",
                    "C. <class 'float'>",
                    "D. <class 'str'>"
                ],
                "correct_answer": "B. <class 'complex'>"
            },
            {
                "question": "Which statement is used to exit a loop in Python?",
                "options": [
                    "A. exit",
                    "B. return",
                    "C. stop",
                    "D. break"
                ],
                "correct_answer": "D. break"
            }
        ],
        "medium": [
            {
                "question": "Explain the difference between deep copy and shallow copy in Python.",
                "type": "text",
                "expected_keywords": ["deep copy", "shallow copy", "import copy", "copy.deepcopy"]
            },
            {
                "question": "Describe how Python's garbage collection works.",
                "type": "voice",
                "expected_keywords": ["reference counting", "garbage collector", "memory management"]
            },
            {
                "question": "What is the purpose of the __init__ method in Python classes?",
                "options": [
                    "A. To initialize class variables",
                    "B. To destroy class instances",
                    "C. To import modules",
                    "D. To define static methods"
                ],
                "correct_answer": "A. To initialize class variables"
            },
            {
                "question": "How do you handle exceptions in Python?",
                "type": "text",
                "expected_keywords": ["try", "except", "finally", "raise"]
            },
            {
                "question": "What are Python decorators and how are they used?",
                "type": "voice",
                "expected_keywords": ["@ symbol", "wrapper function", "modify behavior"]
            },
            {
                "question": "What is the difference between list and tuple in Python?",
                "options": [
                    "A. Lists are mutable, tuples are immutable",
                    "B. Lists are immutable, tuples are mutable",
                    "C. Both are mutable",
                    "D. Both are immutable"
                ],
                "correct_answer": "A. Lists are mutable, tuples are immutable"
            },
            {
                "question": "Explain the concept of Python's Global Interpreter Lock (GIL).",
                "type": "text",
                "expected_keywords": ["GIL", "threading", "parallel execution", "performance"]
            },
            {
                "question": "How does Python's dictionary implementation work internally?",
                "type": "voice",
                "expected_keywords": ["hash table", "key-value pairs", "collision resolution", "performance"]
            },
            {
                "question": "What is the purpose of the 'with' statement in Python?",
                "options": [
                    "A. To create loops",
                    "B. To handle exceptions",
                    "C. To ensure proper acquisition and release of resources",
                    "D. To define functions"
                ],
                "correct_answer": "C. To ensure proper acquisition and release of resources"
            },
            {
                "question": "Describe the differences between Python 2 and Python 3.",
                "type": "text",
                "expected_keywords": ["print function", "unicode", "integer division", "xrange"]
            }
        ],
        "advanced": [
            {
                "question": "Implement a custom context manager in Python.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Design a Python class hierarchy for a banking system with inheritance and polymorphism.",
                "type": "text",
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "How would you optimize memory usage in a Python application with large datasets?",
                "type": "text",
                "expected_keywords": ["generators", "memory profiling", "efficient data structures"],
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "Implement a thread-safe singleton pattern in Python.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Explain how you would use Python's multiprocessing module for parallel processing.",
                "type": "voice",
                "expected_keywords": ["Process", "Pool", "inter-process communication"],
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "Design a RESTful API using Flask with proper error handling and validation.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Implement a custom decorator that measures function execution time.",
                "type": "text",
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "How would you implement a publish-subscribe pattern in Python?",
                "type": "voice",
                "expected_keywords": ["observer pattern", "event handling", "callback functions"],
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "Optimize a Python application experiencing performance bottlenecks.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Explain how you would implement a machine learning model in Python from scratch.",
                "type": "text",
                "expected_keywords": ["numpy", "gradient descent", "feature engineering", "model evaluation"],
                "evaluation_type": "NLP+logic"
            }
        ]
    },
    "java": {
        "easy": [
            {
                "question": "Which keyword is used to inherit a class in Java?",
                "options": [
                    "A. inherits",
                    "B. extends",
                    "C. implements",
                    "D. super"
                ],
                "correct_answer": "B. extends"
            },
            {
                "question": "What is the size of an int variable in Java?",
                "options": [
                    "A. 16 bit",
                    "B. 32 bit",
                    "C. 64 bit",
                    "D. 8 bit"
                ],
                "correct_answer": "B. 32 bit"
            },
            {
                "question": "Which of these is not a access modifier in Java?",
                "options": [
                    "A. public",
                    "B. private",
                    "C. protected",
                    "D. friendly"
                ],
                "correct_answer": "D. friendly"
            },
            {
                "question": "What is the default value of byte datatype in Java?",
                "options": [
                    "A. 0",
                    "B. 0.0",
                    "C. false",
                    "D. null"
                ],
                "correct_answer": "A. 0"
            },
            {
                "question": "Which method must be implemented by all threads?",
                "options": [
                    "A. start()",
                    "B. stop()",
                    "C. run()",
                    "D. resume()"
                ],
                "correct_answer": "C. run()"
            },
            {
                "question": "Which of the following is not a primitive data type in Java?",
                "options": [
                    "A. int",
                    "B. float",
                    "C. String",
                    "D. boolean"
                ],
                "correct_answer": "C. String"
            },
            {
                "question": "What is the correct way to declare an array in Java?",
                "options": [
                    "A. int[] array = new int[5];",
                    "B. int array[] = new int[5];",
                    "C. int array[5];",
                    "D. Both A and B"
                ],
                "correct_answer": "D. Both A and B"
            },
            {
                "question": "Which keyword is used to prevent inheritance in Java?",
                "options": [
                    "A. final",
                    "B. static",
                    "C. private",
                    "D. protected"
                ],
                "correct_answer": "A. final"
            },
            {
                "question": "What is the parent class of all classes in Java?",
                "options": [
                    "A. Object",
                    "B. Class",
                    "C. Main",
                    "D. Super"
                ],
                "correct_answer": "A. Object"
            },
            {
                "question": "Which of these is used to handle exceptions in Java?",
                "options": [
                    "A. try-catch",
                    "B. throw-throws",
                    "C. finally",
                    "D. All of the above"
                ],
                "correct_answer": "D. All of the above"
            }
        ],
        "medium": [
            {
                "question": "Explain the difference between interface and abstract class in Java.",
                "type": "text",
                "expected_keywords": ["interface", "abstract class", "multiple inheritance", "implementation"]
            },
            {
                "question": "Describe how Java's garbage collection works.",
                "type": "voice",
                "expected_keywords": ["heap memory", "garbage collector", "finalize method"]
            },
            {
                "question": "What is the purpose of the finally block in Java exception handling?",
                "options": [
                    "A. To catch exceptions",
                    "B. To throw exceptions",
                    "C. To execute code regardless of exception occurrence",
                    "D. To declare exceptions"
                ],
                "correct_answer": "C. To execute code regardless of exception occurrence"
            },
            {
                "question": "How do you achieve thread safety in Java?",
                "type": "text",
                "expected_keywords": ["synchronized", "lock", "volatile", "atomic"]
            },
            {
                "question": "What are the differences between ArrayList and LinkedList in Java?",
                "type": "voice",
                "expected_keywords": ["data structure", "performance", "memory usage", "access time"]
            },
            {
                "question": "Explain the concept of method overloading and method overriding in Java.",
                "options": [
                    "A. Overloading is runtime polymorphism, overriding is compile-time polymorphism",
                    "B. Overloading is compile-time polymorphism, overriding is runtime polymorphism",
                    "C. Both are compile-time polymorphism",
                    "D. Both are runtime polymorphism"
                ],
                "correct_answer": "B. Overloading is compile-time polymorphism, overriding is runtime polymorphism"
            },
            {
                "question": "Describe the Java Memory Model and its components.",
                "type": "text",
                "expected_keywords": ["heap", "stack", "method area", "PC registers", "native method stacks"]
            },
            {
                "question": "What is the difference between Comparator and Comparable in Java?",
                "type": "voice",
                "expected_keywords": ["natural ordering", "custom sorting", "compareTo", "compare"]
            },
            {
                "question": "Explain the purpose of the transient keyword in Java.",
                "options": [
                    "A. To make a variable non-serializable",
                    "B. To make a variable final",
                    "C. To make a variable static",
                    "D. To make a variable private"
                ],
                "correct_answer": "A. To make a variable non-serializable"
            },
            {
                "question": "How does the Java Collections Framework organize its interfaces and classes?",
                "type": "text",
                "expected_keywords": ["Collection", "List", "Set", "Map", "Queue", "implementation classes"]
            }
        ],
        "advanced": [
            {
                "question": "Design a RESTful API using Spring Boot with proper error handling and validation.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Implement a custom concurrent data structure in Java that supports multiple readers and writers.",
                "type": "text",
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "How would you optimize the performance of a Java application experiencing memory leaks?",
                "type": "text",
                "expected_keywords": ["memory profiling", "heap dump analysis", "garbage collection tuning"],
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "Design a distributed caching solution using Java and Redis.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Explain how you would implement a microservices architecture with proper service discovery and load balancing.",
                "type": "voice",
                "expected_keywords": ["service registry", "load balancer", "API gateway", "circuit breaker"],
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "Implement a custom JVM-based language interpreter.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Design a high-performance concurrent web server in Java.",
                "type": "text",
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "How would you implement a distributed transaction system in Java?",
                "type": "voice",
                "expected_keywords": ["two-phase commit", "saga pattern", "compensating transactions", "distributed locks"],
                "evaluation_type": "NLP+logic"
            },
            {
                "question": "Optimize a Java application for low-latency requirements.",
                "type": "coding",
                "evaluation_type": "code_test"
            },
            {
                "question": "Explain how you would implement a reactive programming model in Java.",
                "type": "text",
                "expected_keywords": ["Reactive Streams", "backpressure", "asynchronous processing", "non-blocking I/O"],
                "evaluation_type": "NLP+logic"
            }
        ]
    }
}

# Generic question templates to ensure uniqueness
GENERIC_QUESTION_TEMPLATES = {
    "easy": [
        "What is the primary purpose of {skill} in software development?",
        "Which of the following is a fundamental concept in {skill}?",
        "What is the correct syntax for {skill_feature} in {skill}?",
        "Which {skill} feature is used for {purpose}?",
        "What is the main advantage of using {skill} for {application}?",
        "In {skill}, what does {term} refer to?",
        "Which {skill} component is responsible for {function}?",
        "What is the difference between {concept1} and {concept2} in {skill}?",
        "Which {skill} principle promotes {benefit}?",
        "What is the best practice for {task} in {skill}?"
    ],
    "medium": [
        "Explain how {skill} handles {concept} in real-world applications.",
        "Describe the implementation of {pattern} in {skill}.",
        "What are the trade-offs between {approach1} and {approach2} in {skill}?",
        "How would you optimize {skill} code for {requirement}?",
        "Discuss the impact of {factor} on {skill} performance.",
        "Compare and contrast {concept1} and {concept2} in {skill}.",
        "Explain the role of {component} in {skill} architecture.",
        "How does {skill} address {challenge} in modern development?",
        "What are the security considerations when using {skill} for {application}?",
        "Describe a scenario where {skill} would be preferred over alternative approaches."
    ],
    "advanced": [
        "Design a {system} using {skill} that meets {requirements}.",
        "Implement a solution for {complex_problem} using {skill}.",
        "How would you refactor a legacy {skill} application to improve {metric}?",
        "Create a framework for {purpose} using {skill} and {technology}.",
        "Analyze the scalability challenges of {skill} in {context}.",
        "Propose an architecture for {system} using {skill} and microservices.",
        "Optimize {skill} application performance for {constraint}.",
        "Implement a custom {pattern} in {skill} for {use_case}.",
        "Design a distributed system using {skill} that ensures {guarantee}.",
        "Evaluate the impact of {trend} on {skill} development practices."
    ]
}

# Generic option templates to ensure uniqueness
GENERIC_OPTION_TEMPLATES = [
    "A. {correct_description}",
    "B. {incorrect_description_1}",
    "C. {incorrect_description_2}",
    "D. {incorrect_description_3}"
]

# Track used questions and options to prevent repetition
used_questions = set()
used_options = set()

def generate_unique_id():
    """Generate a unique ID for questions"""
    return str(uuid.uuid4())[:8]

def is_unique_question(question_text):
    """Check if a question is unique"""
    if question_text in used_questions:
        return False
    used_questions.add(question_text)
    return True

def is_unique_options(options):
    """Check if options are unique"""
    options_tuple = tuple(sorted(options))
    if options_tuple in used_options:
        return False
    used_options.add(options_tuple)
    return True

def generate_mcq_questions(skill_name, level, count=30):
    """Generate unique MCQ questions for a skill"""
    questions = []

    # Use predefined questions if available
    if skill_name.lower() in SKILL_QUESTION_BANKS and level in SKILL_QUESTION_BANKS[skill_name.lower()]:
        base_questions = SKILL_QUESTION_BANKS[skill_name.lower()][level]
        # Add predefined questions first
        for i, q in enumerate(base_questions):
            if 'options' in q and is_unique_question(q['question']) and is_unique_options(q['options']):
                question = q.copy()
                question['id'] = f"{skill_name.lower()[:2]}-{level[:1]}-{i+1}-{generate_unique_id()}"
                questions.append(question)
                if len(questions) >= count:
                    break

    # Generate additional unique questions if needed
    while len(questions) < count:
        # Use generic templates
        templates = GENERIC_QUESTION_TEMPLATES.get(level, [])
        if templates:
            template = random.choice(templates)
            question_text = template.format(
                skill=skill_name,
                skill_feature=random.choice(["functions", "classes", "methods", "variables", "loops"]),
                purpose=random.choice(["code reusability", "memory management", "error handling", "performance"]),
                term=random.choice(["abstraction", "encapsulation", "inheritance", "polymorphism"]),
                concept1=random.choice(["inheritance", "composition", "aggregation"]),
                concept2=random.choice(["interfaces", "abstract classes", "concrete classes"]),
                application=random.choice(["web development", "data processing", "mobile apps"]),
                benefit=random.choice(["code maintainability", "performance", "security"]),
                task=random.choice(["error handling", "memory management", "code organization"])
            )

            if is_unique_question(question_text):
                # Generate unique options
                correct_desc = f"Primary method for {random.choice(['implementing functionality', 'managing resources', 'organizing code'])} in {skill_name}"
                incorrect_desc_1 = f"Secondary approach that {random.choice(['reduces performance', 'increases complexity', 'limits scalability'])}"
                incorrect_desc_2 = f"Alternative technique with {random.choice(['different trade-offs', 'limited applicability', 'specific use cases'])}"
                incorrect_desc_3 = f"Deprecated method that {random.choice(['should be avoided', 'is no longer supported', 'has security issues'])}"

                options = [
                    f"A. {correct_desc}",
                    f"B. {incorrect_desc_1}",
                    f"C. {incorrect_desc_2}",
                    f"D. {incorrect_desc_3}"
                ]

                if is_unique_options(options):
                    questions.append({
                        "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                        "question": question_text,
                        "options": options,
                        "correct_answer": f"A. {correct_desc}"
                    })

    return questions[:count]

def generate_mixed_questions(skill_name, level, count=30):
    """Generate unique mixed question types for medium level"""
    questions = []

    # Use predefined questions if available
    if skill_name.lower() in SKILL_QUESTION_BANKS and level in SKILL_QUESTION_BANKS[skill_name.lower()]:
        base_questions = SKILL_QUESTION_BANKS[skill_name.lower()][level]
        # Add predefined questions first
        for i, q in enumerate(base_questions):
            if is_unique_question(q['question']):
                question = q.copy()
                question['id'] = f"{skill_name.lower()[:2]}-{level[:1]}-{i+1}-{generate_unique_id()}"
                questions.append(question)
                if len(questions) >= count // 2:  # Add half from predefined
                    break

    # Generate additional unique questions
    while len(questions) < count:
        # Alternate between MCQ and open-ended
        if len(questions) % 2 == 0 and len(questions) < count * 0.7:  # 70% MCQ, 30% open-ended
            # Generate MCQ
            templates = GENERIC_QUESTION_TEMPLATES.get(level, [])
            if templates:
                template = random.choice(templates)
                question_text = template.format(
                    skill=skill_name,
                    concept=random.choice(["design patterns", "architecture", "performance optimization"]),
                    pattern=random.choice(["singleton", "factory", "observer", "strategy"]),
                    approach1=random.choice(["procedural", "object-oriented", "functional"]),
                    approach2=random.choice(["declarative", "imperative", "reactive"]),
                    factor=random.choice(["memory usage", "processing speed", "code complexity"]),
                    component=random.choice(["framework", "library", "module", "package"]),
                    challenge=random.choice(["scalability", "maintainability", "security"]),
                    application=random.choice(["enterprise systems", "mobile apps", "web services"])
                )

                if is_unique_question(question_text):
                    # Generate unique options
                    correct_desc = f"Standard approach for {random.choice(['implementing', 'designing', 'optimizing'])} {skill_name} {random.choice(['applications', 'systems', 'components'])}"
                    incorrect_desc_1 = f"Alternative method with {random.choice(['different', 'opposite', 'similar'])} {random.choice(['characteristics', 'outcomes', 'benefits'])}"
                    incorrect_desc_2 = f"Technique that {random.choice(['simplifies', 'complicates', 'changes'])} the {random.choice(['development', 'deployment', 'maintenance'])} process"
                    incorrect_desc_3 = f"Method that {random.choice(['enhances', 'reduces', 'affects'])} {random.choice(['performance', 'security', 'usability'])}"

                    options = [
                        f"A. {correct_desc}",
                        f"B. {incorrect_desc_1}",
                        f"C. {incorrect_desc_2}",
                        f"D. {incorrect_desc_3}"
                    ]

                    if is_unique_options(options):
                        questions.append({
                            "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                            "question": question_text,
                            "options": options,
                            "correct_answer": f"A. {correct_desc}"
                        })
        else:
            # Generate open-ended question
            templates = GENERIC_QUESTION_TEMPLATES.get(level, [])
            if templates:
                template = random.choice(templates)
                question_text = template.format(
                    skill=skill_name,
                    concept=random.choice(["design patterns", "architecture", "performance optimization"]),
                    pattern=random.choice(["singleton", "factory", "observer", "strategy"]),
                    approach1=random.choice(["procedural", "object-oriented", "functional"]),
                    approach2=random.choice(["declarative", "imperative", "reactive"]),
                    factor=random.choice(["memory usage", "processing speed", "code complexity"]),
                    component=random.choice(["framework", "library", "module", "package"]),
                    challenge=random.choice(["scalability", "maintainability", "security"]),
                    application=random.choice(["enterprise systems", "mobile apps", "web services"])
                )

                if is_unique_question(question_text):
                    question_type = random.choice(["text", "voice"])
                    if question_type == "text":
                        questions.append({
                            "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                            "question": question_text,
                            "type": "text",
                            "expected_keywords": [skill_name.lower(), random.choice(["implementation", "design", "optimization"]), random.choice(["best practices", "patterns", "techniques"])]
                        })
                    else:
                        questions.append({
                            "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                            "question": question_text,
                            "type": "voice",
                            "expected_keywords": [skill_name.lower(), random.choice(["approach", "methodology", "strategy"]), random.choice(["efficiency", "effectiveness", "reliability"])]
                        })

    return questions[:count]

def generate_advanced_questions(skill_name, level, count=30):
    """Generate unique advanced question types"""
    questions = []

    # Use predefined questions if available
    if skill_name.lower() in SKILL_QUESTION_BANKS and level in SKILL_QUESTION_BANKS[skill_name.lower()]:
        base_questions = SKILL_QUESTION_BANKS[skill_name.lower()][level]
        # Add predefined questions first
        for i, q in enumerate(base_questions):
            if is_unique_question(q['question']):
                question = q.copy()
                question['id'] = f"{skill_name.lower()[:2]}-{level[:1]}-{i+1}-{generate_unique_id()}"
                questions.append(question)
                if len(questions) >= count // 2:  # Add half from predefined
                    break

    # Generate additional unique questions
    while len(questions) < count:
        # Rotate between coding, text, and voice
        question_types = ['coding', 'text', 'voice']
        q_type = question_types[len(questions) % 3]

        templates = GENERIC_QUESTION_TEMPLATES.get(level, [])
        if templates:
            template = random.choice(templates)
            question_text = template.format(
                system=random.choice(["distributed system", "web application", "data processing pipeline"]),
                skill=skill_name,
                requirements=random.choice(["high availability", "low latency", "scalability"]),
                complex_problem=random.choice(["real-time data processing", "concurrent access", "fault tolerance"]),
                technology=random.choice(["Docker", "Kubernetes", "Redis", "Kafka"]),
                purpose=random.choice(["caching", "message queuing", "load balancing"]),
                context=random.choice(["cloud environments", "microservices", "enterprise applications"]),
                use_case=random.choice(["authentication", "authorization", "data encryption"]),
                guarantee=random.choice(["data consistency", "system reliability", "performance SLA"]),
                trend=random.choice(["AI integration", "serverless architecture", "edge computing"])
            )

            if is_unique_question(question_text):
                if q_type == 'coding':
                    questions.append({
                        "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                        "question": question_text,
                        "type": "coding",
                        "evaluation_type": "code_test"
                    })
                elif q_type == 'text':
                    questions.append({
                        "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                        "question": question_text,
                        "type": "text",
                        "evaluation_type": "NLP+logic"
                    })
                else:  # voice
                    questions.append({
                        "id": f"{skill_name.lower()[:2]}-{level[:1]}-{len(questions)+1}-{generate_unique_id()}",
                        "question": question_text,
                        "type": "voice",
                        "expected_keywords": [skill_name.lower(), random.choice(["architecture", "implementation", "optimization"]), random.choice(["scalability", "performance", "reliability"])],
                        "evaluation_type": "NLP+logic"
                    })

    return questions[:count]

def fix_skill_file(file_path):
    """Fix a single skill file with unique questions and options"""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)

        skill_name = data.get('skill', 'Unknown')
        print(f"Processing {skill_name}...")

        # Fix easy level questions (MCQs only)
        if 'questions' in data and 'easy' in data['questions']:
            data['questions']['easy'] = generate_mcq_questions(skill_name, 'easy', 30)

        # Fix medium level questions (mixed types)
        if 'questions' in data and 'medium' in data['questions']:
            data['questions']['medium'] = generate_mixed_questions(skill_name, 'medium', 30)

        # Fix advanced level questions (complex types)
        if 'questions' in data and 'advanced' in data['questions']:
            data['questions']['advanced'] = generate_advanced_questions(skill_name, 'advanced', 30)

        # Save the fixed file
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)

        print(f"Successfully fixed {skill_name}")
        return True
    except Exception as e:
        print(f"Error fixing {file_path}: {str(e)}")
        return False

def main():
    """Main function to fix all skill files with unique questions and options"""
    skills_dir = os.path.join('data', 'skills')

    if not os.path.exists(skills_dir):
        print(f"Skills directory not found: {skills_dir}")
        return

    print("Starting to fix skill datasets with unique questions and options...")
    print("=" * 70)

    processed = 0
    errors = 0

    # Process all JSON files in the skills directory
    for filename in os.listdir(skills_dir):
        if filename.endswith('.json'):
            file_path = os.path.join(skills_dir, filename)
            if fix_skill_file(file_path):
                processed += 1
            else:
                errors += 1

    print("=" * 70)
    print(f"Processing complete!")
    print(f"Files processed: {processed}")
    print(f"Errors: {errors}")
    print(f"Unique questions generated: {len(used_questions)}")
    print(f"Unique option sets generated: {len(used_options)}")

if __name__ == "__main__":
    main()