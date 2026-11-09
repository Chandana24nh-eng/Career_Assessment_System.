import json
import random
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime
import os


class AssessmentGenerator:
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            import os
            data_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data'))

        self.data_dir = data_dir
        self.job_roles = self._load_job_roles()
        self.skills = self._load_skills()
        self.questions = self._load_questions()
        self.coding_tasks = self._load_coding_tasks()
        self.soft_skills_questions = self._load_soft_skills_questions()
        self.hr_questions = self._load_hr_questions()
        self.user_history = {}  # In-memory storage; in production, use Redis/DB

    def _load_job_roles(self) -> Dict:
        """Load job roles from data files"""
        job_roles = {}
        try:
            # Load technical job roles
            with open(f"{self.data_dir}/job_roles/technical.json", 'r') as f:
                tech_data = json.load(f)
                for role in tech_data.get('roles', []):
                    job_roles[role['job_role_id']] = role

            # Load non-technical job roles
            with open(f"{self.data_dir}/job_roles/non_technical.json", 'r') as f:
                nontech_data = json.load(f)
                for role in nontech_data.get('roles', []):
                    job_roles[role['job_role_id']] = role

        except FileNotFoundError as e:
            print(f"Job role files not found: {e}")
            # Fallback to datasets if main data files don't exist
            try:
                with open("datasets/job_role_skill_mappings.json", 'r') as f:
                    dataset_roles = json.load(f)
                    for role in dataset_roles:
                        job_roles[role['job_role_id']] = role
            except FileNotFoundError:
                print("Datasets not found either")
                # Create minimal fallback job roles for testing
                job_roles = {
                    "JR001": {
                        "job_role_name": "Software Engineer",
                        "category": "technical",
                        "required_skills": ["python", "javascript", "data_structures", "algorithms"],
                        "skill_weight": {"python": 0.25, "javascript": 0.2, "data_structures": 0.3, "algorithms": 0.25},
                        "experience_level": "junior"
                    },
                    "JR002": {
                        "job_role_name": "Project Manager",
                        "category": "non-technical",
                        "required_skills": ["leadership", "communication", "project_management"],
                        "skill_weight": {"leadership": 0.3, "communication": 0.4, "project_management": 0.3},
                        "experience_level": "intermediate"
                    }
                }

        return job_roles

    def _load_skills(self) -> Dict:
        """Load skills from data files"""
        skills = {}
        try:
            with open("datasets/skills.json", 'r') as f:
                skill_list = json.load(f)
                for skill in skill_list:
                    skills[skill['skill_id']] = skill
        except FileNotFoundError:
            print("Skills file not found")
            # Create minimal fallback skills for testing
            skills = {
                "python": {"skill_id": "python", "skill_name": "python", "skill_type": "technical", "difficulty_level": "intermediate"},
                "javascript": {"skill_id": "javascript", "skill_name": "javascript", "skill_type": "technical", "difficulty_level": "intermediate"},
                "data_structures": {"skill_id": "data_structures", "skill_name": "data_structures", "skill_type": "technical", "difficulty_level": "intermediate"},
                "algorithms": {"skill_id": "algorithms", "skill_name": "algorithms", "skill_type": "technical", "difficulty_level": "intermediate"},
                "leadership": {"skill_id": "leadership", "skill_name": "leadership", "skill_type": "soft", "difficulty_level": "intermediate"},
                "communication": {"skill_id": "communication", "skill_name": "communication", "skill_type": "soft", "difficulty_level": "intermediate"},
                "project_management": {"skill_id": "project_management", "skill_name": "project_management", "skill_type": "soft", "difficulty_level": "intermediate"}
            }
        return skills

    def _load_questions(self) -> Dict:
        """Load questions from data files"""
        questions = {}
        try:
            with open(f"{self.data_dir}/general_questions.json", 'r') as f:
                questions = json.load(f)
        except FileNotFoundError:
            print("General questions file not found")
            # Create minimal fallback questions for testing
            questions = {
                "mcq": [
                    {
                        "id": "MCQ_GEN_001",
                        "type": "mcq",
                        "difficulty": "easy",
                        "question": "What is the primary purpose of an algorithm?",
                        "options": [
                            "To store data",
                            "To solve a problem in a finite number of steps",
                            "To create user interfaces",
                            "To manage databases"
                        ],
                        "answer": "To solve a problem in a finite number of steps",
                        "explanation": "An algorithm is a step-by-step procedure for solving a problem or completing a task."
                    },
                    {
                        "id": "MCQ_GEN_002",
                        "type": "mcq",
                        "difficulty": "medium",
                        "question": "Which data structure uses LIFO (Last In, First Out) principle?",
                        "options": [
                            "Queue",
                            "Array",
                            "Stack",
                            "Linked List"
                        ],
                        "answer": "Stack",
                        "explanation": "A stack follows the LIFO principle where the last element added is the first one to be removed."
                    },
                    {
                        "id": "MCQ_GEN_003",
                        "type": "mcq",
                        "difficulty": "hard",
                        "question": "What is the time complexity of binary search in a sorted array?",
                        "options": [
                            "O(n)",
                            "O(n^2)",
                            "O(log n)",
                            "O(1)"
                        ],
                        "answer": "O(log n)",
                        "explanation": "Binary search divides the search space in half at each step, resulting in logarithmic time complexity."
                    }
                ]
            }
        return questions

    def _load_coding_tasks(self) -> Dict:
        """Load coding tasks from data files"""
        coding_tasks = {}
        for lang in ['python', 'javascript', 'java']:
            try:
                with open(f"{self.data_dir}/coding_tasks/{lang}.json", 'r') as f:
                    coding_tasks[lang] = json.load(f)
            except FileNotFoundError:
                print(f"Coding tasks for {lang} not found")
                # Create minimal fallback for testing
                if lang == 'python':
                    coding_tasks[lang] = [
                        {
                            "id": "COD_PY_EASY_001",
                            "type": "coding",
                            "difficulty": "easy",
                            "question": "Write a function that takes two numbers and returns their sum.",
                            "template": "def add_numbers(a, b):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the sum of a and b",
                            "constraints": "Input: two integers a and b. Output: integer sum"
                        },
                        {
                            "id": "COD_PY_EASY_002",
                            "type": "coding",
                            "difficulty": "easy",
                            "question": "Write a function that checks if a number is even.",
                            "template": "def is_even(n):\n    # Your code here\n    pass",
                            "expected_output": "The function should return True if n is even, False otherwise",
                            "constraints": "Input: integer n. Output: boolean"
                        },
                        {
                            "id": "COD_PY_MEDIUM_001",
                            "type": "coding",
                            "difficulty": "medium",
                            "question": "Write a function that reverses a string.",
                            "template": "def reverse_string(s):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the reversed string",
                            "constraints": "Input: string s. Output: reversed string"
                        },
                        {
                            "id": "COD_PY_MEDIUM_002",
                            "type": "coding",
                            "difficulty": "medium",
                            "question": "Write a function that finds the maximum number in a list.",
                            "template": "def find_max(numbers):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the maximum number in the list",
                            "constraints": "Input: list of numbers. Output: single number"
                        },
                        {
                            "id": "COD_PY_HARD_001",
                            "type": "coding",
                            "difficulty": "hard",
                            "question": "Write a function that implements binary search on a sorted array.",
                            "template": "def binary_search(arr, target):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the index of target in arr, or -1 if not found",
                            "constraints": "Input: sorted list arr, target number. Output: index or -1. Time complexity O(log n)"
                        }
                    ]
                else:
                    coding_tasks[lang] = []
        return coding_tasks

    def _load_soft_skills_questions(self) -> Dict:
        """Load soft skills questions"""
        soft_skills_questions = {}
        try:
            with open(f"{self.data_dir}/soft_skills/general.json", 'r') as f:
                soft_skills_questions = json.load(f)
        except FileNotFoundError:
            print("Soft skills questions file not found")
            # Create minimal fallback for testing
            soft_skills_questions = {
                "scenarios": [
                    {
                        "id": "SCN_SOFT_001",
                        "type": "scenario",
                        "difficulty": "medium",
                        "question": "You are working on a project with a tight deadline, and a team member is not contributing effectively. How would you handle this situation?",
                        "evaluation_points": [
                            "Communication skills",
                            "Leadership ability",
                            "Problem-solving approach",
                            "Conflict resolution"
                        ],
                        "sample_response": "I would have a private conversation with the team member to understand any challenges they're facing and offer support or resources. I'd also clarify expectations and deadlines, while being empathetic to their situation."
                    },
                    {
                        "id": "SCN_SOFT_002",
                        "type": "scenario",
                        "difficulty": "medium",
                        "question": "Describe a time when you had to adapt to a significant change at work. How did you handle it?",
                        "evaluation_points": [
                            "Adaptability",
                            "Change management",
                            "Resilience",
                            "Learning agility"
                        ],
                        "sample_response": "When our company implemented a new project management system, I took the initiative to learn it early, created quick reference guides for my team, and offered to help others transition, which helped maintain productivity during the change."
                    },
                    {
                        "id": "SCN_SOFT_003",
                        "type": "scenario",
                        "difficulty": "easy",
                        "question": "How do you prioritize tasks when you have multiple deadlines approaching?",
                        "evaluation_points": [
                            "Time management",
                            "Organizational skills",
                            "Decision making",
                            "Stress management"
                        ],
                        "sample_response": "I assess the urgency and importance of each task, communicate with stakeholders about realistic timelines, break large tasks into smaller manageable chunks, and focus on high-impact items first."
                    }
                ]
            }
        return soft_skills_questions

    def _load_hr_questions(self) -> List[Dict]:
        """Load HR questions"""
        hr_questions = []
        try:
            with open(f"{self.data_dir}/questions/hr_round.json", 'r') as f:
                data = json.load(f)
                hr_questions = data.get('questions', [])
        except FileNotFoundError:
            print("HR questions file not found")
            # Create minimal fallback for testing
            hr_questions = [
                {
                    "id": "HR_INTRO_001",
                    "type": "hr",
                    "question": "Tell me about yourself and your background.",
                    "topic": "introduction"
                },
                {
                    "id": "HR_MOTIVATION_001",
                    "type": "hr",
                    "question": "Why do you want to work for our company?",
                    "topic": "motivation"
                },
                {
                    "id": "HR_SELF_ASSESSMENT_001",
                    "type": "hr",
                    "question": "What are your strengths and weaknesses?",
                    "topic": "self assessment"
                },
                {
                    "id": "HR_GOALS_001",
                    "type": "hr",
                    "question": "Where do you see yourself in 5 years?",
                    "topic": "career goals"
                },
                {
                    "id": "HR_EXPERIENCE_001",
                    "type": "hr",
                    "question": "Describe your most challenging project and what you learned from it.",
                    "topic": "experience"
                }
            ]
        return hr_questions

    def get_user_history(self, user_id: str) -> List[str]:
        """Get user's question history to avoid repetition"""
        return self.user_history.get(user_id, [])

    def add_to_user_history(self, user_id: str, question_ids: List[str]):
        """Add questions to user's history"""
        if user_id not in self.user_history:
            self.user_history[user_id] = []
        self.user_history[user_id].extend(question_ids)

    def generate_assessment(self, user_id: str, track_type: str, job_role_id: str,
                          difficulty_level: Optional[str] = None) -> Dict[str, Any]:
        """Generate a complete assessment based on user selections"""
        assessment_id = str(uuid.uuid4())
        job_role = self.job_roles.get(job_role_id)

        if not job_role:
            raise ValueError(f"Job role {job_role_id} not found")

        # Get skills for the job role
        required_skills = job_role.get('required_skills', [])
        skill_weight = job_role.get('skill_weight', {})

        # Select skills based on weightage
        selected_skills = self._select_skills_for_assessment(
            required_skills, skill_weight
        )

        assessment = {
            "assessment_id": assessment_id,
            "user_id": user_id,
            "track_type": track_type,
            "job_role_id": job_role_id,
            "job_role_name": job_role.get('job_role_name', ''),
            "timestamp": datetime.now().isoformat(),
            "rounds": {}
        }

        # Generate questions for each round based on track type
        if track_type.lower() == "technical":
            assessment["rounds"]["mcq"] = self._generate_mcq_round(
                user_id, selected_skills, difficulty_level
            )
            assessment["rounds"]["coding"] = self._generate_coding_round(
                user_id, selected_skills
            )
            assessment["rounds"]["scenario"] = self._generate_scenario_round(
                user_id, selected_skills
            )
            assessment["rounds"]["hr"] = self._generate_hr_round(user_id)
        else:  # Non-technical
            assessment["rounds"]["mcq"] = self._generate_mcq_round(
                user_id, selected_skills, difficulty_level, non_technical=True
            )
            assessment["rounds"]["scenario"] = self._generate_scenario_round(
                user_id, selected_skills
            )
            assessment["rounds"]["hr"] = self._generate_hr_round(user_id)

        return assessment

    def _select_skills_for_assessment(self, required_skills: List[str],
                                    skill_weight: Dict[str, float]) -> List[str]:
        """Select skills based on weightage"""
        # If weightage is provided, use it to select skills
        if skill_weight:
            # Sort skills by weightage and select top ones (excluding negative weights)
            positive_weights = {k: v for k, v in skill_weight.items() if v > 0}
            sorted_skills = sorted(positive_weights.items(), key=lambda x: x[1], reverse=True)
            # Select top 5 skills by weightage
            return [skill_id for skill_id, _ in sorted_skills[:5]]
        else:
            # Default: select all required skills (up to 5)
            return required_skills[:5]

    def _generate_mcq_round(self, user_id: str, selected_skills: List[str],
                          difficulty_level: Optional[str] = None,
                          non_technical: bool = False) -> Dict:
        """Generate MCQ round with 12-15 questions"""
        num_questions = random.randint(12, 15)
        user_history = self.get_user_history(user_id)

        questions = []
        skills_to_use = selected_skills[:min(5, len(selected_skills))]  # Use up to 5 skills

        if not skills_to_use:
            # If no skills available, return empty assessment
            return {
                "question_count": 0,
                "questions": [],
                "difficulty_distribution": {"easy": 0, "medium": 0, "hard": 0}
            }

        # Distribute questions across skills
        questions_per_skill = num_questions // len(skills_to_use) if skills_to_use else 0
        remaining_questions = num_questions % len(skills_to_use) if skills_to_use else 0

        for i, skill_id in enumerate(skills_to_use):
            # Get skill name to load from the appropriate file
            skill_name = self._get_skill_name(skill_id)
            skill_questions = self._get_questions_for_skill_by_name(
                skill_name, 'mcq', user_history,
                questions_per_skill + (1 if i < remaining_questions else 0),
                difficulty_level
            )
            questions.extend(skill_questions)

        # If we need more questions, get from any available skill
        if len(questions) < num_questions:
            additional_questions = self._get_additional_questions(
                num_questions - len(questions), user_history, 'mcq', difficulty_level
            )
            questions.extend(additional_questions)

        # Limit to exact number needed
        questions = questions[:num_questions]

        # Add to user history
        question_ids = [q['id'] for q in questions if 'id' in q]
        self.add_to_user_history(user_id, question_ids)

        return {
            "question_count": len(questions),
            "questions": questions,
            "difficulty_distribution": self._calculate_difficulty_distribution(questions)
        }

    def _generate_coding_round(self, user_id: str, selected_skills: List[str]) -> Dict:
        """Generate coding round with 5-6 challenges"""
        num_questions = random.randint(5, 6)
        user_history = self.get_user_history(user_id)

        # Define difficulty distribution: 2 easy, 2-3 medium, 1 hard
        difficulty_distribution = {
            'easy': 2,
            'medium': random.randint(2, 3),
            'hard': 1
        }

        questions = []

        # Try to get questions from relevant programming skills
        programming_skills = ['python', 'javascript', 'java', 'c++', 'csharp', 'go', 'rust', 'typescript']
        relevant_skills = [s for s in selected_skills if self._get_skill_name(s).lower() in programming_skills]

        if relevant_skills:
            # Get questions for each difficulty level from relevant skills
            for difficulty, count in difficulty_distribution.items():
                for _ in range(count):
                    if relevant_skills:
                        skill_name = self._get_skill_name(random.choice(relevant_skills))
                        skill_questions = self._get_questions_for_skill_by_name(
                            skill_name, 'coding', user_history, 1, difficulty
                        )
                        if skill_questions:
                            questions.extend(skill_questions)
        else:
            # If no programming skills, get from general coding tasks
            for difficulty, count in difficulty_distribution.items():
                lang = random.choice(['python', 'javascript', 'java'])
                skill_questions = self._get_questions_for_skill_by_name(
                    lang, 'coding', user_history, count, difficulty
                )
                questions.extend(skill_questions)

        # Limit to exact number needed
        questions = questions[:num_questions]

        # Add to user history
        question_ids = [q['id'] for q in questions if 'id' in q]
        self.add_to_user_history(user_id, question_ids)

        return {
            "question_count": len(questions),
            "questions": questions,
            "difficulty_distribution": {
                'easy': sum(1 for q in questions if q.get('difficulty') == 'easy'),
                'medium': sum(1 for q in questions if q.get('difficulty') == 'medium'),
                'hard': sum(1 for q in questions if q.get('difficulty') == 'hard')
            }
        }

    def _generate_scenario_round(self, user_id: str, selected_skills: List[str]) -> Dict:
        """Generate scenario round with 4-6 or 6-8 questions based on track"""
        num_questions = random.randint(4, 6) if len(selected_skills) > 0 else random.randint(6, 8)
        user_history = self.get_user_history(user_id)

        # Get soft skills for scenario questions
        soft_skills = ['communication', 'leadership', 'problem_solving', 'teamwork', 'adaptability',
                      'critical_thinking', 'creativity', 'decision_making', 'conflict_resolution']

        # Check if any selected skills are soft skills
        soft_skill_names = []
        for skill_id in selected_skills:
            skill_name = self._get_skill_name(skill_id).lower()
            if skill_name in soft_skills:
                soft_skill_names.append(skill_name)

        if soft_skill_names:
            questions = []
            for skill_name in soft_skill_names[:num_questions]:  # Use each soft skill for one question
                skill_questions = self._get_questions_for_skill_by_name(
                    skill_name, 'scenario', user_history, 1
                )
                if skill_questions:
                    questions.extend(skill_questions)

            # If we still need more questions, get from general soft skills
            if len(questions) < num_questions:
                additional = self._get_additional_questions(
                    num_questions - len(questions), user_history, 'scenario'
                )
                questions.extend(additional)
        else:
            # Get from general soft skills questions
            questions = self._get_additional_questions(
                num_questions, user_history, 'scenario'
            )

        # Limit to exact number needed
        questions = questions[:num_questions]

        # Add to user history
        question_ids = [q['id'] for q in questions if 'id' in q]
        self.add_to_user_history(user_id, question_ids)

        return {
            "question_count": len(questions),
            "questions": questions
        }

    def _generate_hr_round(self, user_id: str) -> Dict:
        """Generate HR round with 8-10 questions"""
        num_questions = random.randint(8, 10)
        user_history = self.get_user_history(user_id)

        # Select HR questions from different categories
        categories = {}
        for q in self.hr_questions:
            cat = q.get('topic', 'general')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(q)

        # Select questions from different categories
        selected_questions = []
        used_categories = set()

        # Try to get questions from different categories first
        for _ in range(min(num_questions, len(self.hr_questions))):
            available_categories = [cat for cat in categories.keys()
                                  if cat not in used_categories and
                                  any(q.get('id', '') not in user_history for q in categories[cat])]

            if available_categories:
                selected_cat = random.choice(available_categories)
                available_questions = [q for q in categories[selected_cat]
                                     if q.get('id', '') not in user_history]

                if available_questions:
                    selected_questions.append(random.choice(available_questions))
                    used_categories.add(selected_cat)
                else:
                    # If no questions available in this category, remove it
                    used_categories.add(selected_cat)
            else:
                # If we've exhausted categories, pick from any remaining questions
                all_remaining = [q for q in self.hr_questions
                               if q.get('id', '') not in user_history and q not in selected_questions]
                if all_remaining:
                    selected_questions.append(random.choice(all_remaining))

        # Limit to exact number needed
        selected_questions = selected_questions[:num_questions]

        # Add to user history
        question_ids = [q['id'] for q in selected_questions if 'id' in q]
        self.add_to_user_history(user_id, question_ids)

        return {
            "question_count": len(selected_questions),
            "questions": selected_questions,
            "voice_enabled": True
        }

    def _get_skill_name(self, skill_id: str) -> str:
        """Get skill name from skill ID"""
        skill_info = self.skills.get(skill_id, {})
        return skill_info.get('skill_name', skill_id).lower()

    def _get_questions_for_skill_by_name(self, skill_name: str, question_type: str,
                                       user_history: List[str], count: int,
                                       difficulty: Optional[str] = None) -> List[Dict]:
        """Get questions for a specific skill by name, avoiding user history"""
        all_questions = []

        # Try to load from skill-specific file in datasets
        skill_dir = "technical" if question_type in ['mcq', 'coding'] else "non_technical"
        skill_file_path = f"datasets/{skill_dir}/questions/{skill_name}.json"

        try:
            with open(skill_file_path, 'r') as f:
                skill_questions = json.load(f)
                # Filter by question type and exclude user history
                all_questions = [q for q in skill_questions
                               if q.get('type') == question_type and q.get('id', '') not in user_history]
        except FileNotFoundError:
            # If skill-specific file doesn't exist, try alternative paths
            try:
                # Try with programming languages in coding tasks
                if question_type == 'coding' and skill_name in ['python', 'javascript', 'java']:
                    with open(f"{self.data_dir}/coding_tasks/{skill_name}.json", 'r') as f:
                        skill_questions = json.load(f)
                        all_questions = [q for q in skill_questions
                                       if q.get('type') == 'coding' and q.get('id', '') not in user_history]
            except FileNotFoundError:
                # If no skill-specific file found, use general questions
                if question_type == 'mcq':
                    all_questions = [q for q in self.questions.get('mcq', [])
                                   if q.get('id', '') not in user_history]
                elif question_type == 'scenario':
                    all_questions = [q for q in self.soft_skills_questions.get('scenarios', [])
                                   if q.get('id', '') not in user_history]

        # Filter by difficulty if specified
        if difficulty:
            all_questions = [q for q in all_questions
                           if q.get('difficulty') == difficulty]

        # Shuffle and return requested count
        random.shuffle(all_questions)
        return all_questions[:count]

    def _get_additional_questions(self, count: int, user_history: List[str],
                                question_type: str, difficulty: Optional[str] = None) -> List[Dict]:
        """Get additional questions when skill-specific ones are insufficient"""
        all_questions = []

        if question_type == 'mcq':
            all_questions = [q for q in self.questions.get('mcq', [])
                           if q.get('id', '') not in user_history]
        elif question_type == 'coding':
            # Combine coding questions from all languages
            for lang_questions in self.coding_tasks.values():
                all_questions.extend([q for q in lang_questions
                                    if q.get('id', '') not in user_history])
        elif question_type == 'scenario':
            all_questions = [q for q in self.soft_skills_questions.get('scenarios', [])
                           if q.get('id', '') not in user_history]

        # Filter by difficulty if specified
        if difficulty:
            all_questions = [q for q in all_questions
                           if q.get('difficulty') == difficulty]

        # Shuffle and return requested count
        random.shuffle(all_questions)
        return all_questions[:count]

    def _calculate_difficulty_distribution(self, questions: List[Dict]) -> Dict[str, int]:
        """Calculate difficulty distribution for questions"""
        distribution = {'easy': 0, 'medium': 0, 'hard': 0}
        for q in questions:
            difficulty = q.get('difficulty', 'medium')  # default to medium
            if difficulty in distribution:
                distribution[difficulty] += 1
        return distribution


# Example usage
if __name__ == "__main__":
    generator = AssessmentGenerator()

    # Example: Generate assessment for a user
    assessment = generator.generate_assessment(
        user_id="user123",
        track_type="technical",
        job_role_id="JR001",  # Software Engineer
        difficulty_level="intermediate"
    )

    print(json.dumps(assessment, indent=2))