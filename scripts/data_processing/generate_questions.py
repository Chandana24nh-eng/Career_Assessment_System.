import json
import os
import random

# Define templates for different types of questions
def get_technical_question_templates():
    return {
        "easy": [
            {
                "question": "What is the output of System.out.println({} {} {})?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "Which of the following is a valid {} in Java?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "What does the {} keyword do in Java?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            }
        ],
        "medium": [
            {
                "question": "What is the difference between {} and {} in Java?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "How does {} work in Java?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            }
        ],
        "advanced": [
            {
                "question": "What is the purpose of {} in Java?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "Explain the concept of {} in Java.",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            }
        ]
    }

def get_non_technical_question_templates():
    return {
        "easy": [
            {
                "question": "What is the primary purpose of {} in a professional setting?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "Which of the following best describes {}?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            }
        ],
        "medium": [
            {
                "question": "How would you apply {} in a workplace scenario?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "What are the key components of effective {}?",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            }
        ],
        "advanced": [
            {
                "question": "Analyze the impact of {} on organizational success.",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            },
            {
                "question": "Evaluate the relationship between {} and {} in professional contexts.",
                "options": ["{}", "{}", "{}", "{}"],
                "correct_answer": 0
            }
        ]
    }

# Technical concepts for question generation
technical_concepts = {
    "Java": {
        "easy": [
            "variable", "string", "integer", "float", "boolean", "array", "class",
            "object", "method", "constructor", "interface", "package", "import",
            "public", "private", "protected", "static", "final", "void", "main"
        ],
        "medium": [
            "inheritance", "polymorphism", "encapsulation", "abstraction",
            "exception handling", "collection framework", "ArrayList", "HashMap",
            "LinkedList", "TreeMap", "HashSet", "TreeSet", "Iterator",
            "generics", "enum", "annotation", "reflection", "file handling"
        ],
        "advanced": [
            "JVM", "garbage collection", "multithreading", "synchronization",
            "thread pool", "concurrent collections", "volatile", "synchronized",
            "lock", "semaphore", "executor service", "stream API",
            "lambda expressions", "functional interface", "optional class",
            "nio", "nio.2", "serialization", "deserialization"
        ]
    },
    "Python": {
        "easy": [
            "variable", "string", "integer", "float", "boolean", "list", "tuple",
            "dictionary", "set", "function", "loop", "conditional", "comment",
            "module", "package", "import", "print", "input", "len", "range"
        ],
        "medium": [
            "list comprehension", "dictionary comprehension", "generator",
            "decorator", "lambda function", "exception handling", "file handling",
            "regular expression", "class", "object", "inheritance", "polymorphism",
            "encapsulation", "abstraction", "iterator", "context manager"
        ],
        "advanced": [
            "metaclass", "descriptor", "coroutine", "async/await", "threading",
            "multiprocessing", "memory management", "garbage collection",
            "magic methods", "property", "classmethod", "staticmethod",
            "super()", "mro", "namespace", "scope", "closure", "decorator pattern"
        ]
    }
}

# Non-technical concepts for question generation
non_technical_concepts = {
    "Communication": {
        "easy": [
            "active listening", "verbal communication", "non-verbal communication",
            "written communication", "feedback", "clarity", "conciseness",
            "professionalism", "tone", "body language"
        ],
        "medium": [
            "conflict resolution", "presentation skills", "negotiation",
            "persuasion", "interpersonal skills", "empathy", "assertiveness",
            "cross-cultural communication", "email etiquette", "meeting facilitation"
        ],
        "advanced": [
            "strategic communication", "crisis communication", "executive communication",
            "change management communication", "stakeholder management",
            "influence without authority", "difficult conversation management",
            "media relations", "public speaking", "thought leadership"
        ]
    },
    "Problem Solving": {
        "easy": [
            "problem identification", "root cause analysis", "brainstorming",
            "decision making", "critical thinking", "logical reasoning",
            "pattern recognition", "data gathering", "hypothesis formation", "evaluation"
        ],
        "medium": [
            "SWOT analysis", "cost-benefit analysis", "risk assessment",
            "process mapping", "benchmarking", "trend analysis", "scenario planning",
            "gap analysis", "fishbone diagram", "pareto analysis"
        ],
        "advanced": [
            "systems thinking", "design thinking", "game theory", "optimization",
            "forecasting", "simulation modeling", "decision tree analysis",
            "monte carlo simulation", "six sigma", "lean methodology"
        ]
    }
}

# Generate questions for each difficulty level
def generate_questions(skill_type, skill_name, level, count):
    if skill_type == "technical":
        templates = get_technical_question_templates()
        concepts = technical_concepts
    else:  # non-technical
        templates = get_non_technical_question_templates()
        concepts = non_technical_concepts

    questions = []
    level_templates = templates[level]

    # Get concepts for this skill
    if skill_type == "technical":
        skill_concepts = concepts.get(skill_name, {})
    else:
        skill_concepts = concepts.get(skill_name, {})

    if level not in skill_concepts:
        return []

    level_concepts = skill_concepts[level]

    for i in range(count):
        # Select a random template
        template = random.choice(level_templates)

        # Fill in the template with random concepts
        if "{}" in template["question"]:
            if template["question"].count("{}") == 3:
                question = template["question"].format(
                    random.choice(level_concepts),
                    random.choice(level_concepts),
                    random.choice(level_concepts)
                )
            elif template["question"].count("{}") == 2:
                question = template["question"].format(
                    random.choice(level_concepts),
                    random.choice(level_concepts)
                )
            else:
                question = template["question"].format(random.choice(level_concepts))
        else:
            question = template["question"]

        options = [
            template["options"][0].format(random.choice(level_concepts)),
            template["options"][1].format(random.choice(level_concepts)),
            template["options"][2].format(random.choice(level_concepts)),
            template["options"][3].format(random.choice(level_concepts))
        ]

        questions.append({
            "id": f"{skill_name.lower()[:3]}-{level}-{i+1}",
            "question": question,
            "options": options,
            "correct_answer": template["correct_answer"]
        })

    return questions

# Generate questions for a specific skill
def generate_skill_questions(skill_type, skill_name, job_roles, description, easy_count=200, medium_count=200, advanced_count=100):
    easy_questions = generate_questions(skill_type, skill_name, "easy", easy_count)
    medium_questions = generate_questions(skill_type, skill_name, "medium", medium_count)
    advanced_questions = generate_questions(skill_type, skill_name, "advanced", advanced_count)

    # Create the complete skill data structure
    skill_data = {
        "skill": skill_name,
        "description": description,
        "job_roles": job_roles,
        "questions": {
            "easy": easy_questions,
            "medium": medium_questions,
            "advanced": advanced_questions
        }
    }

    # Save to file
    filename = f"{skill_name.lower().replace(' ', '_')}_questions_500.json"
    with open(filename, "w") as f:
        json.dump(skill_data, f, indent=2)

    print(f"Generated 500+ {skill_name} questions across all difficulty levels")
    print(f"Easy: {len(easy_questions)} questions")
    print(f"Medium: {len(medium_questions)} questions")
    print(f"Advanced: {len(advanced_questions)} questions")
    print(f"Total: {len(easy_questions) + len(medium_questions) + len(advanced_questions)} questions")

    return filename

# Generate questions for all skills
if __name__ == "__main__":
    # Generate technical skill questions
    python_file = generate_skill_questions(
        "technical",
        "Python",
        [
            "Software Engineer",
            "Data Scientist",
            "Machine Learning Engineer",
            "AI Engineer",
            "Backend Developer",
            "Full Stack Developer",
            "Python Developer",
            "Data Engineer",
            "DevOps Engineer"
        ],
        "High-level programming language known for its simplicity and versatility"
    )

    java_file = generate_skill_questions(
        "technical",
        "Java",
        [
            "Software Engineer",
            "Java Developer",
            "Backend Developer",
            "Full Stack Developer",
            "Android Developer",
            "Software Architect"
        ],
        "Object-oriented programming language widely used for enterprise applications"
    )

    # Generate non-technical skill questions
    communication_file = generate_skill_questions(
        "non-technical",
        "Communication",
        [
            "HR Manager",
            "Marketing Specialist",
            "Sales Manager",
            "Project Manager",
            "Business Analyst",
            "Customer Service Representative",
            "Public Relations Specialist",
            "Training Coordinator"
        ],
        "Ability to convey information effectively through speaking, writing, or other mediums"
    )

    problem_solving_file = generate_skill_questions(
        "non-technical",
        "Problem Solving",
        [
            "Software Engineer",
            "Data Scientist",
            "Project Manager",
            "Business Analyst",
            "Product Manager",
            "Consultant"
        ],
        "Cognitive process of finding solutions to difficult or complex issues"
    )

    print(f"\nGenerated files:")
    print(f"- {python_file}")
    print(f"- {java_file}")
    print(f"- {communication_file}")
    print(f"- {problem_solving_file}")