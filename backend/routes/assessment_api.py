from flask import Blueprint, request, jsonify
import json
import random
import uuid
from datetime import datetime
from typing import Optional
import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Import the database models
from models.session_model import UserQuestionHistory
from models.db_config import DatabaseConfig

# Define a simple assessment generator class within this file to avoid import issues
class AssessmentGenerator:
    def __init__(self, data_dir: Optional[str] = None):
        # Resolve the project root independently of the working directory.
        project_root = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..")
        )

        if data_dir is None:
            data_dir = os.path.join(project_root, "data")

            if not os.path.isdir(data_dir):
                data_dir = os.path.join(project_root, "datasets")

        self.data_dir = os.path.abspath(data_dir)

        print(f"Using assessment data directory: {self.data_dir}")

        self.job_roles = self._load_job_roles()
        self.skills = self._load_skills()
        self.questions = self._load_questions()
        self.coding_tasks = self._load_coding_tasks()
        self.soft_skills_questions = self._load_soft_skills_questions()
        self.hr_questions = self._load_hr_questions()
        self.user_history = {}

        # Database connection for persistent history tracking
        try:
            self.db_url = DatabaseConfig.get_postgres_url()
            self.engine = create_engine(self.db_url)
            self.Session = sessionmaker(bind=self.engine)
        except Exception as e:
            print(f"Database connection failed: {e}, falling back to in-memory storage")
            self.engine = None
            self.Session = None


    def get_user_history(self, user_id: str) -> list:
        """Get unique question history from database and in-memory storage."""

        history_ids = []

        # Retrieve history from PostgreSQL.
        if self.engine and self.Session:
            db_session = None

            try:
                db_session = self.Session()

                history_records = db_session.query(
                    UserQuestionHistory.question_id
                ).filter(
                    UserQuestionHistory.user_id == user_id
                ).all()

                history_ids.extend(
                    str(record.question_id)
                    for record in history_records
                    if record.question_id is not None
                )

            except Exception as e:
                print(
                    f"Database query failed: {e}, "
                    "using available in-memory history"
                )

            finally:
                if db_session:
                    db_session.close()

        # Always include in-memory history.
        memory_history = self.user_history.get(user_id, [])

        history_ids.extend(
            str(question_id)
            for question_id in memory_history
            if question_id is not None
        )

        # Remove duplicate IDs while preserving order.
        return list(dict.fromkeys(history_ids))

    def add_to_user_history(self, user_id: str, question_ids: list, job_role_id: str, assessment_id: str):
        """Add questions to user's history in database and in-memory"""
        # Add to in-memory storage
        if user_id not in self.user_history:
            self.user_history[user_id] = []
        self.user_history[user_id].extend(question_ids)

        # Add to database
        if self.engine and self.Session:
            try:
                db_session = self.Session()
                for question_id in question_ids:
                    history_record = UserQuestionHistory(
                        user_id=user_id,
                        question_id=question_id,
                        job_role_id=job_role_id,
                        attempt_id=assessment_id
                    )
                    db_session.add(history_record)
                db_session.commit()
                db_session.close()
            except Exception as e:
                print(f"Database insert failed: {e}, but continuing with in-memory storage")
        else:
            print("Database not available, using in-memory storage only")


    def _load_job_roles(self) -> dict:
        """Load the actual job roles from the project datasets directory."""

        job_roles = {}

        # Find the project root independently of the current working directory.
        project_root = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..")
        )

        roles_path = os.path.join(
            project_root, "datasets", "job_roles.json"
        )

        try:
            with open(roles_path, "r", encoding="utf-8") as f:
                roles_data = json.load(f)

            # Support both a list and a dictionary containing a roles list.
            if isinstance(roles_data, list):
                roles_list = roles_data
            elif isinstance(roles_data, dict):
                roles_list = roles_data.get("roles", [])
            else:
                roles_list = []

            for role in roles_list:
                role_id = role.get("job_role_id")

                if role_id and role.get("job_role_name"):
                    job_roles[role_id] = role

            print(
                f"Loaded {len(job_roles)} actual job roles "
                f"from {roles_path}"
            )

        except FileNotFoundError:
            print(f"Job roles file not found: {roles_path}")

        except (json.JSONDecodeError, TypeError) as e:
            print(f"Error reading job roles file: {e}")

        # Fallback roles only if the main dataset could not be loaded.
        if not job_roles:
            print("Using fallback job roles.")

            job_roles = {
                "JR001": {
                    "job_role_id": "JR001",
                    "job_role_name": "Software Engineer",
                    "category": "technical",
                    "required_skills": [
                        "python",
                        "javascript",
                        "data_structures",
                        "algorithms"
                    ],
                    "skill_weight": {
                        "python": 0.25,
                        "javascript": 0.20,
                        "data_structures": 0.30,
                        "algorithms": 0.25
                    },
                    "experience_level": "junior"
                },
                "JR002": {
                    "job_role_id": "JR002",
                    "job_role_name": "Project Manager",
                    "category": "non-technical",
                    "required_skills": [
                        "leadership",
                        "communication",
                        "project_management"
                    ],
                    "skill_weight": {
                        "leadership": 0.30,
                        "communication": 0.40,
                        "project_management": 0.30
                    },
                    "experience_level": "intermediate"
                }
            }

        return job_roles

    def _load_skills(self) -> dict:
        """Load skills from data files"""
        skills = {}

        # Load skills from the main data file
        try:
            with open(f"{self.data_dir}/skills.json", 'r') as f:
                skill_list = json.load(f)
                # skills.json is an array of skill objects, not an object with a 'skills' key
                for skill in skill_list:
                    # Use the skill_id as the key
                    skill_id = skill.get('skill_id', skill.get('skill_name', '').replace(' ', '_').lower())
                    skills[skill_id] = skill
        except FileNotFoundError:
            print("Main skills file not found")

        # Load skills from the datasets as well
        try:
            with open("datasets/skills.json", 'r') as f:
                dataset_skills = json.load(f)
                for skill in dataset_skills:
                    skill_id = skill.get('skill_id', skill.get('skill_name', '').replace(' ', '_').lower())
                    skills[skill_id] = skill
        except FileNotFoundError:
            print("Dataset skills file not found")

        # Load skills from technical and non-technical skills directories
        for skills_dir in [f"{self.data_dir}/skills/technical", f"{self.data_dir}/skills/non_technical", "datasets/technical/questions", "datasets/non_technical/questions", "datasets/skills/technical", "datasets/skills/non_technical"]:
            if os.path.exists(skills_dir):
                for filename in os.listdir(skills_dir):
                    if filename.endswith('.json'):
                        try:
                            with open(os.path.join(skills_dir, filename), 'r') as f:
                                skill_data = json.load(f)
                                # Extract skill name from filename
                                skill_name = filename.replace('.json', '')

                                # Handle different possible structures
                                if isinstance(skill_data, dict):
                                    # Check if it's a skill object
                                    if 'skill_name' in skill_data or 'skill_id' in skill_data:
                                        skill_id = skill_data.get('skill_id', skill_data.get('skill_name', skill_name).replace(' ', '_').lower())
                                        skills[skill_id] = skill_data
                                    # Check if it contains questions with skill info
                                    elif 'questions' in skill_data:
                                        # Create a skill object based on the questions data
                                        skill_obj = {
                                            "skill_id": skill_name,
                                            "skill_name": skill_name,
                                            "skill_type": "technical" if any(tech_term in skill_name.lower() for tech_term in ['python', 'javascript', 'java', 'c++', 'sql', 'react', 'nodejs', 'angular', 'html', 'css', 'git', 'docker', 'kubernetes', 'algorithm', 'data_structure']) else "non-technical",
                                            "difficulty_level": "intermediate"
                                        }
                                        skills[skill_name] = skill_obj
                                    # Check if it has skill metadata (like in datasets/skills directory)
                                    elif 'skill_metadata' in skill_data:
                                        # Extract from skill_metadata
                                        skill_metadata = skill_data['skill_metadata']
                                        skill_id = skill_metadata.get('skill_id', skill_name)
                                        skill_name_from_meta = skill_metadata.get('skill_name', skill_name)
                                        skills[skill_id] = {
                                            "skill_id": skill_id,
                                            "skill_name": skill_name_from_meta,
                                            "skill_type": "technical" if skill_metadata.get('track', '').upper() == 'TECH' else "non-technical",
                                            "difficulty_level": "intermediate"
                                        }
                                elif isinstance(skill_data, list):
                                    # If it's a list of questions, create a skill object
                                    skill_obj = {
                                        "skill_id": skill_name,
                                        "skill_name": skill_name,
                                        "skill_type": "technical" if any(tech_term in skill_name.lower() for tech_term in ['python', 'javascript', 'java', 'c++', 'sql', 'react', 'nodejs', 'angular', 'html', 'css', 'git', 'docker', 'kubernetes', 'algorithm', 'data_structure']) else "non-technical",
                                        "difficulty_level": "intermediate"
                                    }
                                    skills[skill_name] = skill_obj
                        except Exception as e:
                            print(f"Error loading skill from {filename}: {e}")

        # Fallback to create minimal skills if no skills were loaded
        if not skills:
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


    def _load_questions(self) -> dict:
        """Load and validate curated MCQ questions from the main data directory."""

        questions = {"mcq": []}
        seen_question_texts = set()
        used_ids = set()

        def normalize_track(value, default="technical"):
            track = str(value or default).strip().lower().replace("_", "-")
            if track in ("nontechnical", "non-technical"):
                return "non-technical"
            return "technical" if track != "non-technical" else track

        def add_mcq(raw_question, source_name, index, default_difficulty=None,
                    default_track="technical", allow_missing_type=False):
            """Validate, normalize, and add one MCQ."""

            if not isinstance(raw_question, dict):
                return

            q_type = raw_question.get("type")

            if q_type is None:
                if not allow_missing_type:
                    return
            elif str(q_type).strip().lower() != "mcq":
                return

            question_text = raw_question.get("question")
            if not isinstance(question_text, str) or not question_text.strip():
                return

            options = raw_question.get("options")
            if not isinstance(options, list):
                return

            # Remove duplicate options while preserving their original order.
            clean_options = []
            seen_options = set()

            for option in options:
                if not isinstance(option, str) or not option.strip():
                    continue

                option = option.strip()
                option_key = option.casefold()

                if option_key not in seen_options:
                    seen_options.add(option_key)
                    clean_options.append(option)

            if len(clean_options) < 2:
                return

            # Support both answer field names without guessing the answer.
            correct_answer = raw_question.get("correct_answer")

            if correct_answer is None:
                correct_answer = raw_question.get("answer")

            if not isinstance(correct_answer, str) or not correct_answer.strip():
                return

            correct_answer = correct_answer.strip()

            # Match the answer to an existing option, ignoring case and spaces.
            matching_option = next(
                (
                    option for option in clean_options
                    if option.casefold() == correct_answer.casefold()
                ),
                None
            )

            if matching_option is None:
                return

            normalized_text = " ".join(question_text.casefold().split())

            if normalized_text in seen_question_texts:
                return

            question_id = raw_question.get("id") or raw_question.get("question_id")

            if not question_id or str(question_id).strip() in used_ids:
                question_id = f"Q_{source_name.upper()}_{index:04d}"

                # Ensure the generated ID is unique.
                suffix = 1
                original_id = question_id

                while question_id in used_ids:
                    question_id = f"{original_id}_{suffix}"
                    suffix += 1

            question_id = str(question_id).strip()

            difficulty = str(
                raw_question.get("difficulty") or default_difficulty or "easy"
            ).strip().lower()

            if difficulty not in ("easy", "medium", "hard"):
                difficulty = default_difficulty or "easy"

            track = normalize_track(
                raw_question.get("track"),
                default_track
            )

            normalized_question = {
                "id": question_id,
                "type": "mcq",
                "difficulty": difficulty,
                "question": question_text.strip(),
                "options": clean_options,
                "correct_answer": matching_option,
                "explanation": raw_question.get("explanation", ""),
                "keywords": raw_question.get("keywords", []),
                "track": track
            }

            questions["mcq"].append(normalized_question)
            seen_question_texts.add(normalized_text)
            used_ids.add(question_id)

        # ---------------------------------------------------------
        # SOURCE 1: General questions
        # ---------------------------------------------------------
        general_file = os.path.join(
            self.data_dir,
            "general_questions.json"
        )

        try:
            with open(general_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                general_questions = data.get("questions", {})

                if isinstance(general_questions, dict):
                    for difficulty, question_list in general_questions.items():
                        if not isinstance(question_list, list):
                            continue

                        for index, question in enumerate(question_list, start=1):
                            add_mcq(
                                question,
                                "general",
                                index,
                                default_difficulty=difficulty,
                                allow_missing_type=True
                            )

                general_mcq = data.get("mcq", [])

                if isinstance(general_mcq, list):
                    for index, question in enumerate(general_mcq, start=1):
                        add_mcq(
                            question,
                            "general_extra",
                            index,
                            allow_missing_type=True
                        )

        except FileNotFoundError:
            print(f"General questions file not found: {general_file}")

        except (json.JSONDecodeError, OSError) as error:
            print(f"Error loading general questions: {error}")

        # ---------------------------------------------------------
        # SOURCE 2: Curated technical easy and medium questions
        # ---------------------------------------------------------
        curated_sources = [
            ("technical_easy.json", "easy"),
            ("technical_medium.json", "medium")
        ]

        for filename, difficulty in curated_sources:
            source_file = os.path.join(
                self.data_dir,
                "questions",
                filename
            )

            try:
                with open(source_file, "r", encoding="utf-8") as file:
                    data = json.load(file)

                if isinstance(data, dict):
                    question_list = data.get("questions", [])
                elif isinstance(data, list):
                    question_list = data
                else:
                    question_list = []

                if not isinstance(question_list, list):
                    continue

                for index, question in enumerate(question_list, start=1):
                    add_mcq(
                        question,
                        filename.replace(".json", ""),
                        index,
                        default_difficulty=difficulty,
                        default_track="technical"
                    )

            except FileNotFoundError:
                print(f"Curated question file not found: {source_file}")

            except (json.JSONDecodeError, OSError) as error:
                print(f"Error loading {filename}: {error}")

        print(
            f"Question bank loaded: {len(questions['mcq'])} "
            "validated MCQs"
        )

        return questions


    def _load_coding_tasks(self) -> dict:
        """Load coding tasks from data files"""
        coding_tasks = {}

        # Load from main data directory
        for lang in ['python', 'javascript', 'java']:
            try:
                with open(f"{self.data_dir}/coding_tasks/{lang}.json", 'r') as f:
                    data = json.load(f)

                    # Process the tasks and add track field
                    processed_tasks = []
                    for task in data.get("tasks", []):
                        # Add track field to each task
                        task_with_track = task.copy()
                        task_with_track["track"] = "technical"  # Coding tasks are always technical
                        task_with_track["type"] = "coding"  # Add type field
                        processed_tasks.append(task_with_track)

                    coding_tasks[lang] = processed_tasks
            except FileNotFoundError:
                print(f"Coding tasks for {lang} not found in main data")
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
                            "constraints": "Input: two integers a and b. Output: integer sum",
                            "track": "technical"  # Added track field
                        },
                        {
                            "id": "COD_PY_EASY_002",
                            "type": "coding",
                            "difficulty": "easy",
                            "question": "Write a function that checks if a number is even.",
                            "template": "def is_even(n):\n    # Your code here\n    pass",
                            "expected_output": "The function should return True if n is even, False otherwise",
                            "constraints": "Input: integer n. Output: boolean",
                            "track": "technical"  # Added track field
                        },
                        {
                            "id": "COD_PY_MEDIUM_001",
                            "type": "coding",
                            "difficulty": "medium",
                            "question": "Write a function that reverses a string.",
                            "template": "def reverse_string(s):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the reversed string",
                            "constraints": "Input: string s. Output: reversed string",
                            "track": "technical"  # Added track field
                        },
                        {
                            "id": "COD_PY_MEDIUM_002",
                            "type": "coding",
                            "difficulty": "medium",
                            "question": "Write a function that finds the maximum number in a list.",
                            "template": "def find_max(numbers):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the maximum number in the list",
                            "constraints": "Input: list of numbers. Output: single number",
                            "track": "technical"  # Added track field
                        },
                        {
                            "id": "COD_PY_HARD_001",
                            "type": "coding",
                            "difficulty": "hard",
                            "question": "Write a function that implements binary search on a sorted array.",
                            "template": "def binary_search(arr, target):\n    # Your code here\n    pass",
                            "expected_output": "The function should return the index of target in arr, or -1 if not found",
                            "constraints": "Input: sorted list arr, target number. Output: index or -1. Time complexity O(log n)",
                            "track": "technical"  # Added track field
                        }
                    ]
                else:
                    coding_tasks[lang] = []

        # Load additional coding tasks from datasets
        data_dir = "datasets/technical/questions"
        if os.path.exists(data_dir):
            for filename in os.listdir(data_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(data_dir, filename), 'r') as f:
                            dataset_tasks = json.load(f)
                            # Process coding tasks from the dataset
                            for task in dataset_tasks:
                                if task.get('type') == 'coding':
                                    # Add track field if not present
                                    if "track" not in task:
                                        task["track"] = "technical"
                                    # Add to appropriate language list
                                    lang_key = task.get('keywords', ['python'])[0] if task.get('keywords') else 'python'
                                    lang_key = lang_key.lower()
                                    if lang_key not in coding_tasks:
                                        coding_tasks[lang_key] = []
                                    coding_tasks[lang_key].append(task)
                    except Exception as e:
                        print(f"Error loading coding tasks from dataset {filename}: {e}")

        # Load coding tasks from skills datasets
        skills_data_dir = "datasets/skills/technical"
        if os.path.exists(skills_data_dir):
            for filename in os.listdir(skills_data_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(skills_data_dir, filename), 'r') as f:
                            skill_data = json.load(f)
                            # Process coding tasks from the skill dataset
                            if isinstance(skill_data, dict) and "questions" in skill_data:
                                for task in skill_data["questions"]:
                                    if task.get('type', '').lower() == 'coding':
                                        # Convert question format to coding task format
                                        converted_task = {
                                            "id": task.get('question_id', ''),
                                            "type": "coding",
                                            "difficulty": task.get('difficulty', 'medium'),
                                            "question": task.get('question_text', task.get('question', '')),
                                            "template": task.get('template', ''),
                                            "expected_output": task.get('expected_output', ''),
                                            "constraints": task.get('constraints', ''),
                                            "track": "technical",
                                            "test_cases": task.get('test_cases', [])
                                        }
                                        # Add to appropriate language list
                                        lang_key = task.get('keywords', ['python'])[0] if task.get('keywords') else 'python'
                                        lang_key = lang_key.lower()
                                        if lang_key not in coding_tasks:
                                            coding_tasks[lang_key] = []
                                        coding_tasks[lang_key].append(converted_task)
                    except Exception as e:
                        print(f"Error loading coding tasks from skills dataset {filename}: {e}")

        return coding_tasks

    def _load_soft_skills_questions(self) -> dict:
        """Load soft skills questions"""
        soft_skills_questions = {}

        # Load from main data directory
        try:
            with open(f"{self.data_dir}/soft_skills/general.json", 'r') as f:
                data = json.load(f)

                # Process scenarios and ensure track field exists
                scenarios = []
                for q in data.get("scenarios", []):
                    # Add track field if not present
                    q_with_track = q.copy()
                    if "track" not in q_with_track:
                        q_with_track["track"] = "non-technical"  # Soft skills are non-technical
                    scenarios.append(q_with_track)

                soft_skills_questions["scenarios"] = scenarios

                # Also process other question types if needed
                all_questions = []

                # Process questions by difficulty level
                for difficulty, q_list in data.get("questions", {}).items():
                    for q in q_list:
                        # Add track field if not present
                        q_with_track = q.copy()
                        if "track" not in q_with_track:
                            q_with_track["track"] = "non-technical"  # Soft skills are non-technical
                        all_questions.append(q_with_track)

                # Add scenarios to all questions as well
                all_questions.extend(scenarios)

                soft_skills_questions["all"] = all_questions
        except FileNotFoundError:
            print("Soft skills questions file not found in main data")
            soft_skills_questions["scenarios"] = []
            soft_skills_questions["all"] = []

        # Load additional soft skills questions from datasets

        # Load soft skills from the soft_skills directory
        soft_skills_dir = f"{self.data_dir}/soft_skills"
        if os.path.exists(soft_skills_dir):
            for filename in os.listdir(soft_skills_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(soft_skills_dir, filename), 'r') as f:
                            dataset_questions = json.load(f)
                            scenarios_from_file = []

                            # Process scenarios from the file
                            for q in dataset_questions.get("scenarios", []):
                                q_with_track = q.copy()
                                if "track" not in q_with_track:
                                    q_with_track["track"] = "non-technical"
                                if "type" not in q_with_track:
                                    q_with_track["type"] = "scenario"
                                scenarios_from_file.append(q_with_track)

                            # Add to existing scenarios
                            soft_skills_questions["scenarios"].extend(scenarios_from_file)

                            # Process other questions
                            all_questions = soft_skills_questions.get("all", [])
                            for difficulty, q_list in dataset_questions.get("questions", {}).items():
                                for q in q_list:
                                    q_with_track = q.copy()
                                    if "track" not in q_with_track:
                                        q_with_track["track"] = "non-technical"
                                    if "type" not in q_with_track:
                                        q_with_track["type"] = "scenario"
                                    all_questions.append(q_with_track)

                            soft_skills_questions["all"] = all_questions
                    except Exception as e:
                        print(f"Error loading soft skills questions from {filename}: {e}")

        # Load from non-technical datasets
        non_technical_dir = "datasets/non_technical/questions"
        if os.path.exists(non_technical_dir):
            for filename in os.listdir(non_technical_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(non_technical_dir, filename), 'r') as f:
                            dataset_questions = json.load(f)
                            scenarios_from_file = []

                            for q in dataset_questions:
                                if q.get('type') in ['scenario', 'hr_scenario']:
                                    q_with_track = q.copy()
                                    if "track" not in q_with_track:
                                        q_with_track["track"] = "non-technical"
                                    if "type" not in q_with_track:
                                        q_with_track["type"] = "scenario"
                                    scenarios_from_file.append(q_with_track)

                            # Add to existing scenarios
                            soft_skills_questions["scenarios"].extend(scenarios_from_file)

                            # Also add to all questions
                            all_questions = soft_skills_questions.get("all", [])
                            all_questions.extend(scenarios_from_file)
                            soft_skills_questions["all"] = all_questions
                    except Exception as e:
                        print(f"Error loading soft skills from non-technical dataset {filename}: {e}")

        # Load from skills datasets as well
        skills_non_tech_dir = "datasets/skills/non_technical"
        if os.path.exists(skills_non_tech_dir):
            for filename in os.listdir(skills_non_tech_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(skills_non_tech_dir, filename), 'r') as f:
                            skill_data = json.load(f)
                            # Process scenario questions from the skill data
                            if isinstance(skill_data, dict) and "questions" in skill_data:
                                for q in skill_data["questions"]:
                                    if q.get('type', '').lower() in ['scenario', 'hr_scenario', 'hr']:
                                        # Convert question format
                                        converted_q = {
                                            "id": q.get('question_id', ''),
                                            "type": q.get('type', 'scenario').lower(),
                                            "difficulty": q.get('difficulty', 'medium'),
                                            "question": q.get('question_text', q.get('question', '')),
                                            "evaluation_points": q.get('evaluation_points', []),
                                            "sample_response": q.get('sample_response', q.get('expected_output', '')),
                                            "track": "non-technical",
                                            "topic": q.get('topic', 'general')
                                        }
                                        # Add to scenarios
                                        soft_skills_questions["scenarios"].append(converted_q)
                                        # Also add to all questions
                                        soft_skills_questions.get("all", []).append(converted_q)
                    except Exception as e:
                        print(f"Error loading soft skills from skills dataset {filename}: {e}")

        # Create fallback if no questions were loaded
        if not soft_skills_questions.get("scenarios"):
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
                        "sample_response": "I would have a private conversation with the team member to understand any challenges they're facing and offer support or resources. I'd also clarify expectations and deadlines, while being empathetic to their situation.",
                        "track": "non-technical"  # Added track field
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
                        "sample_response": "When our company implemented a new project management system, I took the initiative to learn it early, created quick reference guides for my team, and offered to help others transition, which helped maintain productivity during the change.",
                        "track": "non-technical"  # Added track field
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
                        "sample_response": "I assess the urgency and importance of each task, communicate with stakeholders about realistic timelines, break large tasks into smaller manageable chunks, and focus on high-impact items first.",
                        "track": "non-technical"  # Added track field
                    }
                ]
            }
        return soft_skills_questions

    def _load_hr_questions(self) -> list:
        """Load HR questions"""
        hr_questions = []

        # Load from main data directory
        try:
            with open(f"{self.data_dir}/questions/hr_round.json", 'r') as f:
                data = json.load(f)

                # Process HR questions from the nested structure and ensure track field exists
                for q in data.get('questions', []):
                    # Add track field if not present (HR questions are non-technical)
                    q_with_track = q.copy()
                    if "track" not in q_with_track:
                        q_with_track["track"] = "non-technical"  # HR questions are non-technical
                    if "type" not in q_with_track:
                        q_with_track["type"] = "hr"  # Add type field if not present
                    hr_questions.append(q_with_track)
        except FileNotFoundError:
            print("HR questions file not found in main data")

        # Load additional HR questions from datasets

        # Load technical HR questions
        technical_dir = "datasets/technical/questions"
        if os.path.exists(technical_dir):
            for filename in os.listdir(technical_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(technical_dir, filename), 'r') as f:
                            dataset_questions = json.load(f)
                            for q in dataset_questions:
                                if q.get('type') in ['hr', 'hr_scenario']:
                                    if "track" not in q:
                                        q["track"] = "technical"
                                    if "type" not in q:
                                        q["type"] = "hr"
                                    hr_questions.append(q)
                    except Exception as e:
                        print(f"Error loading technical HR questions from {filename}: {e}")

        # Load non-technical HR questions
        non_technical_dir = "datasets/non_technical/questions"
        if os.path.exists(non_technical_dir):
            for filename in os.listdir(non_technical_dir):
                if filename.endswith('.json'):
                    try:
                        with open(os.path.join(non_technical_dir, filename), 'r') as f:
                            dataset_questions = json.load(f)
                            for q in dataset_questions:
                                if q.get('type') in ['hr', 'hr_scenario']:
                                    if "track" not in q:
                                        q["track"] = "non-technical"
                                    if "type" not in q:
                                        q["type"] = "hr"
                                    hr_questions.append(q)
                    except Exception as e:
                        print(f"Error loading non-technical HR questions from {filename}: {e}")

        # Load HR questions from skills datasets
        for skills_hr_dir in ["datasets/skills/technical", "datasets/skills/non_technical"]:
            if os.path.exists(skills_hr_dir):
                for filename in os.listdir(skills_hr_dir):
                    if filename.endswith('.json'):
                        try:
                            with open(os.path.join(skills_hr_dir, filename), 'r') as f:
                                skill_data = json.load(f)
                                # Process HR questions from the skill data
                                if isinstance(skill_data, dict) and "questions" in skill_data:
                                    for q in skill_data["questions"]:
                                        if q.get('type', '').lower() in ['hr', 'hr_scenario']:
                                            # Convert question format
                                            converted_q = {
                                                "id": q.get('question_id', ''),
                                                "type": q.get('type', 'hr').lower(),
                                                "difficulty": q.get('difficulty', 'medium'),
                                                "question": q.get('question_text', q.get('question', '')),
                                                "topic": q.get('topic', 'general'),
                                                "evaluation_criteria": q.get('evaluation_criteria', []),
                                                "track": q.get('track', 'non-technical')
                                            }
                                            hr_questions.append(converted_q)
                        except Exception as e:
                            print(f"Error loading HR questions from skills dataset {filename}: {e}")

        # Create fallback if no questions were loaded
        if not hr_questions:
            hr_questions = [
                {
                    "id": "HR_INTRO_001",
                    "type": "hr",
                    "question": "Tell me about yourself and your background.",
                    "topic": "introduction",
                    "track": "non-technical"  # Added track field
                },
                {
                    "id": "HR_MOTIVATION_001",
                    "type": "hr",
                    "question": "Why do you want to work for our company?",
                    "topic": "motivation",
                    "track": "non-technical"  # Added track field
                },
                {
                    "id": "HR_SELF_ASSESSMENT_001",
                    "type": "hr",
                    "question": "What are your strengths and weaknesses?",
                    "topic": "self assessment",
                    "track": "non-technical"  # Added track field
                },
                {
                    "id": "HR_GOALS_001",
                    "type": "hr",
                    "question": "Where do you see yourself in 5 years?",
                    "topic": "career goals",
                    "track": "non-technical"  # Added track field
                },
                {
                    "id": "HR_EXPERIENCE_001",
                    "type": "hr",
                    "question": "Describe your most challenging project and what you learned from it.",
                    "topic": "experience",
                    "track": "non-technical"  # Added track field
                }
            ]
        return hr_questions

    def generate_assessment(self, user_id: str, track_type: str, job_role_id: str,
                          difficulty_level: Optional[str] = None) -> dict:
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
        assessment["rounds"]["mcq"] = self._generate_mcq_round(
            user_id, selected_skills, difficulty_level, track_type=track_type, job_role_id=job_role_id, assessment_id=assessment_id
        )
        assessment["rounds"]["hr"] = self._generate_hr_round(user_id, track_type=track_type, job_role_id=job_role_id, assessment_id=assessment_id)
        assessment["rounds"]["voice_hr"] = self._generate_voice_hr_round(user_id, track_type=track_type, job_role_id=job_role_id, assessment_id=assessment_id)

        if track_type.lower() == "technical":
            assessment["rounds"]["coding"] = self._generate_coding_round(
                user_id, selected_skills, track_type=track_type, job_role_id=job_role_id, assessment_id=assessment_id
            )
            assessment["rounds"]["scenario"] = self._generate_scenario_round(
                user_id, selected_skills, track_type=track_type, job_role_id=job_role_id, assessment_id=assessment_id
            )
        else:  # Non-technical
            assessment["rounds"]["scenario"] = self._generate_scenario_round(
                user_id, selected_skills, track_type=track_type, job_role_id=job_role_id, assessment_id=assessment_id
            )

        return assessment

    def _select_skills_for_assessment(self, required_skills: list,
                                    skill_weight: dict) -> list:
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


    def _generate_mcq_round(
        self,
        user_id: str,
        selected_skills: list,
        difficulty_level: Optional[str] = None,
        track_type: str = "technical",
        job_role_id: str = "",
        assessment_id: str = ""
    ) -> dict:
        """Generate an MCQ round with unique validated questions."""

        num_questions = random.randint(15, 20)
        user_history = self.get_user_history(user_id)

        # Maintain a working history during this round.
        working_history = list(user_history or [])
        used_ids = {str(qid) for qid in working_history if qid is not None}
        used_texts = set()
        questions = []

        def add_unique_questions(new_questions):
            for q in new_questions:
                question_id = str(q.get("question_id") or q.get("id") or "").strip()
                question_text = " ".join(
                    str(q.get("question", "")).strip().lower().split()
                )

                if not question_id or not question_text:
                    continue

                if question_id in used_ids or question_text in used_texts:
                    continue

                # Ensure the question is a valid MCQ.
                options = q.get("options", [])
                correct_answer = str(q.get("correct_answer", "")).strip()

                if not isinstance(options, list) or len(options) < 2:
                    continue

                normalized_options = {
                    str(option).strip().lower() for option in options
                }

                if correct_answer.lower() not in normalized_options:
                    continue

                questions.append(q)
                used_ids.add(question_id)
                used_texts.add(question_text)
                working_history.append(question_id)

                if len(questions) >= num_questions:
                    break

        # Use up to five selected skills.
        skills_to_use = (selected_skills or [])[:5]

        if skills_to_use:
            questions_per_skill = num_questions // len(skills_to_use)
            remaining_questions = num_questions % len(skills_to_use)

            for i, skill_id in enumerate(skills_to_use):
                if len(questions) >= num_questions:
                    break

                skill_name = self._get_skill_name(skill_id)

                required_count = (
                    questions_per_skill
                    + (1 if i < remaining_questions else 0)
                )

                skill_questions = self._get_questions_for_skill_by_name(
                    skill_name,
                    "mcq",
                    working_history,
                    required_count,
                    difficulty_level,
                    track_type
                )

                add_unique_questions(skill_questions)

        # Fill remaining slots from the complete validated MCQ bank.
        if len(questions) < num_questions:
            additional_questions = self._get_additional_questions(
                num_questions - len(questions),
                working_history,
                "mcq",
                difficulty_level,
                track_type
            )

            add_unique_questions(additional_questions)

        # Save selected questions to persistent user history.
        question_ids = [
            str(q.get("question_id") or q.get("id"))
            for q in questions
            if q.get("question_id") or q.get("id")
        ]

        if question_ids:
            self.add_to_user_history(
                user_id,
                question_ids,
                job_role_id,
                assessment_id
            )

        return {
            "question_count": len(questions),
            "questions": questions,
            "difficulty_distribution": self._calculate_difficulty_distribution(
                questions
            )
        }



    def _generate_coding_round(
        self,
        user_id: str,
        selected_skills: list,
        track_type: str = "technical",
        job_role_id: str = "",
        assessment_id: str = ""
    ) -> dict:
        """Generate a coding round using available, unique coding tasks."""

        empty_distribution = {
            "easy": 0,
            "medium": 0,
            "hard": 0
        }

        normalized_track = str(track_type or "technical").strip().lower()

        if normalized_track in ("non-technical", "nontechnical"):
            return {
                "question_count": 0,
                "questions": [],
                "difficulty_distribution": empty_distribution
            }

        # Get previously answered question IDs.
        user_history = self.get_user_history(user_id) or []

        history_ids = set()

        for item in user_history:
            if isinstance(item, dict):
                item_id = item.get("id", item.get("question_id"))
            else:
                item_id = item

            if item_id is not None:
                history_ids.add(str(item_id))

        # Identify programming languages selected by the user.
        programming_languages = {
            "python",
            "javascript",
            "java"
        }

        selected_languages = []

        for skill_id in (selected_skills or []):
            skill_name = str(self._get_skill_name(skill_id)).strip().lower()

            if skill_name in programming_languages:
                if skill_name not in selected_languages:
                    selected_languages.append(skill_name)

        # If no programming language was selected, use all available languages.
        languages_to_use = (
            selected_languages
            if selected_languages
            else list(self.coding_tasks.keys())
        )

        # Collect eligible coding tasks.
        eligible_questions = []
        seen_ids = set()

        for language in languages_to_use:
            task_list = self.coding_tasks.get(language, [])

            if not isinstance(task_list, list):
                continue

            for original_task in task_list:
                if not isinstance(original_task, dict):
                    continue

                task = original_task.copy()

                task_id = str(
                    task.get("id", task.get("question_id", ""))
                ).strip()

                description = str(
                    task.get("description", task.get("title", ""))
                ).strip()

                if not task_id or not description:
                    continue

                # Exclude previously answered and duplicate tasks.
                if task_id in history_ids or task_id in seen_ids:
                    continue

                # Validate task difficulty.
                difficulty = str(
                    task.get("difficulty", "")
                ).strip().lower()

                if difficulty not in ("easy", "medium", "hard"):
                    continue

                # Ensure task belongs to the technical track.
                task_track = str(
                    task.get("track", "technical")
                ).strip().lower().replace("_", "-")

                if task_track != "technical":
                    continue

                # Validate test cases.
                test_cases = task.get("testCases", {})

                if not isinstance(test_cases, dict):
                    continue

                visible_tests = test_cases.get("visible", [])
                hidden_tests = test_cases.get("hidden", [])

                if not isinstance(visible_tests, list):
                    continue

                if not isinstance(hidden_tests, list):
                    continue

                if not visible_tests and not hidden_tests:
                    continue

                task["difficulty"] = difficulty
                task["language"] = language

                eligible_questions.append(task)
                seen_ids.add(task_id)

        # Randomize the eligible tasks without repeating any task.
        random.shuffle(eligible_questions)

        # The current complete bank contains only 15 tasks.
        questions = eligible_questions[:15]

        # Save selected tasks to user history.
        question_ids = [
            str(task.get("id") or task.get("question_id"))
            for task in questions
        ]

        if question_ids:
            self.add_to_user_history(
                user_id,
                question_ids,
                job_role_id,
                assessment_id
            )

        # Calculate actual difficulty distribution.
        difficulty_distribution = self._calculate_difficulty_distribution(
            questions
        )

        return {
            "question_count": len(questions),
            "questions": questions,
            "difficulty_distribution": difficulty_distribution
        }




    def _generate_scenario_round(
        self,
        user_id: str,
        selected_skills: list,
        track_type: str = "technical",
        job_role_id: str = "",
        assessment_id: str = ""
    ) -> dict:
        """Generate unique soft-skills scenario questions for both tracks."""

        num_questions = random.randint(8, 10)

        # Both assessment tracks can use the available soft-skills scenarios.
        user_history = self.get_user_history(user_id) or []

        working_history = []

        for item in user_history:
            if isinstance(item, dict):
                item_id = item.get("id", item.get("question_id"))
            else:
                item_id = item

            if item_id is not None:
                working_history.append(str(item_id))

        used_ids = set(working_history)
        used_texts = set()
        questions = []

        def add_unique_questions(question_list):
            for question in question_list:
                if not isinstance(question, dict):
                    continue

                question_id = str(
                    question.get("id", question.get("question_id", ""))
                ).strip()

                question_text = str(
                    question.get(
                        "question",
                        question.get(
                            "question_text",
                            question.get("description", "")
                        )
                    )
                ).strip()

                normalized_text = " ".join(
                    question_text.casefold().split()
                )

                if not normalized_text:
                    continue

                if question_id and question_id in used_ids:
                    continue

                if normalized_text in used_texts:
                    continue

                questions.append(question)
                used_texts.add(normalized_text)

                if question_id:
                    used_ids.add(question_id)
                    working_history.append(question_id)

                if len(questions) >= num_questions:
                    break

        # Identify relevant selected soft skills.
        soft_skills = {
            "communication",
            "leadership",
            "problem_solving",
            "teamwork",
            "adaptability",
            "critical_thinking",
            "creativity",
            "decision_making",
            "conflict_resolution"
        }

        selected_soft_skills = []

        for skill_id in (selected_skills or []):
            skill_name = str(
                self._get_skill_name(skill_id)
            ).strip().lower().replace(" ", "_").replace("-", "_")

            if (
                skill_name in soft_skills
                and skill_name not in selected_soft_skills
            ):
                selected_soft_skills.append(skill_name)

        # Try selected soft skills first.
        for skill_name in selected_soft_skills:
            if len(questions) >= num_questions:
                break

            skill_questions = self._get_questions_for_skill_by_name(
                skill_name,
                "scenario",
                working_history,
                1,
                track_type="non-technical"
            )

            add_unique_questions(skill_questions)

        # Fill remaining slots from the complete scenario bank.
        if len(questions) < num_questions:
            additional_questions = self._get_additional_questions(
                num_questions - len(questions),
                working_history,
                "scenario",
                track_type="non-technical"
            )

            add_unique_questions(additional_questions)

        # Save selected IDs to user history.
        question_ids = [
            str(q.get("id") or q.get("question_id"))
            for q in questions
            if q.get("id") or q.get("question_id")
        ]

        if question_ids:
            self.add_to_user_history(
                user_id,
                question_ids,
                job_role_id,
                assessment_id
            )

        return {
            "question_count": len(questions),
            "questions": questions
        }




    def _generate_hr_round(
        self,
        user_id: str,
        track_type: str = "technical",
        job_role_id: str = "",
        assessment_id: str = ""
    ) -> dict:
        """Generate an HR round with unique questions from different categories."""

        num_questions = random.randint(8, 10)
        user_history = self.get_user_history(user_id)

        history_ids = {str(item) for item in user_history if item is not None}
        track_type = str(track_type or "technical").strip().lower()

        # Include the available non-technical HR bank for technical assessments.
        eligible_questions = []

        for q in self.hr_questions:
            q_track = str(q.get("track", "non-technical")).strip().lower()

            if (
                q_track == track_type
                or q_track == "general"
                or (track_type == "technical" and q_track == "non-technical")
            ):
                eligible_questions.append(q)

        # Group questions by category.
        categories = {}

        for q in eligible_questions:
            category = q.get("topic", "general")
            categories.setdefault(category, []).append(q)

        selected_questions = []
        selected_ids = set()
        selected_texts = set()

        def get_question_id(q):
            return str(q.get("question_id") or q.get("id") or "").strip()

        def add_question(q):
            question_id = get_question_id(q)
            question_text = " ".join(
                str(q.get("question", "")).strip().lower().split()
            )

            if not question_id or not question_text:
                return False

            if question_id in history_ids or question_id in selected_ids:
                return False

            if question_text in selected_texts:
                return False

            selected_questions.append(q)
            selected_ids.add(question_id)
            selected_texts.add(question_text)
            history_ids.add(question_id)

            return True

        # First, select questions from different categories.
        available_categories = list(categories.keys())
        random.shuffle(available_categories)

        for category in available_categories:
            if len(selected_questions) >= num_questions:
                break

            available = [
                q for q in categories[category]
                if get_question_id(q) not in history_ids
            ]

            if available:
                add_question(random.choice(available))

        # Fill remaining slots from any eligible category.
        remaining_questions = [
            q for q in eligible_questions
            if get_question_id(q) not in history_ids
        ]

        random.shuffle(remaining_questions)

        for q in remaining_questions:
            if len(selected_questions) >= num_questions:
                break

            add_question(q)

        # Update user history.
        question_ids = [
            get_question_id(q)
            for q in selected_questions
            if get_question_id(q)
        ]

        self.add_to_user_history(
            user_id,
            question_ids,
            job_role_id,
            assessment_id
        )

        return {
            "question_count": len(selected_questions),
            "questions": selected_questions,
            "voice_enabled": True
        }

    def _generate_voice_hr_round(
        self,
        user_id: str,
        track_type: str = "technical",
        job_role_id: str = "",
        assessment_id: str = ""
    ) -> dict:
        """Generate a voice-based HR round with unique questions."""

        num_questions = random.randint(8, 10)
        user_history = self.get_user_history(user_id)

        history_ids = {str(item) for item in user_history if item is not None}
        track_type = str(track_type or "technical").strip().lower()

        # Preserve the existing behavior: voice HR can use
        # technical, non-technical, and general HR questions.
        eligible_questions = []

        for q in self.hr_questions:
            q_track = str(q.get("track", "non-technical")).strip().lower()

            if (
                q_track == track_type
                or q_track == "general"
                or q_track == "non-technical"
            ):
                eligible_questions.append(q)

        categories = {}

        for q in eligible_questions:
            category = q.get("topic", "general")
            categories.setdefault(category, []).append(q)

        selected_questions = []
        selected_ids = set()
        selected_texts = set()

        def get_question_id(q):
            return str(q.get("question_id") or q.get("id") or "").strip()

        def add_question(q):
            question_id = get_question_id(q)
            question_text = " ".join(
                str(q.get("question", "")).strip().lower().split()
            )

            if not question_id or not question_text:
                return False

            if question_id in history_ids or question_id in selected_ids:
                return False

            if question_text in selected_texts:
                return False

            voice_question = q.copy()
            voice_question["type"] = "voice"

            selected_questions.append(voice_question)
            selected_ids.add(question_id)
            selected_texts.add(question_text)
            history_ids.add(question_id)

            return True

        # First, select questions from different categories.
        available_categories = list(categories.keys())
        random.shuffle(available_categories)

        for category in available_categories:
            if len(selected_questions) >= num_questions:
                break

            available = [
                q for q in categories[category]
                if get_question_id(q) not in history_ids
            ]

            if available:
                add_question(random.choice(available))

        # Fill remaining slots without repeating questions.
        remaining_questions = [
            q for q in eligible_questions
            if get_question_id(q) not in history_ids
        ]

        random.shuffle(remaining_questions)

        for q in remaining_questions:
            if len(selected_questions) >= num_questions:
                break

            add_question(q)

        # Update user history.
        question_ids = [
            get_question_id(q)
            for q in selected_questions
            if get_question_id(q)
        ]

        self.add_to_user_history(
            user_id,
            question_ids,
            job_role_id,
            assessment_id
        )

        return {
            "question_count": len(selected_questions),
            "questions": selected_questions,
            "voice_enabled": True
        }


    def _get_skill_name(self, skill_id: str) -> str:
        """Get skill name from skill ID"""
        skill_info = self.skills.get(skill_id, {})
        return skill_info.get('skill_name', skill_id).lower()


    def _get_questions_for_skill_by_name(
        self,
        skill_name: str,
        question_type: str,
        user_history: list,
        count: int,
        difficulty: Optional[str] = None,
        track_type: str = "technical"
    ) -> list:
        """Retrieve validated questions from the in-memory question banks."""

        question_type = str(question_type or "mcq").strip().lower()
        track_type = str(track_type or "technical").strip().lower()
        skill_name = str(skill_name or "").strip().lower()

        # Normalize track names.
        if track_type in ("nontechnical", "non_technical"):
            track_type = "non-technical"

        # Convert user history to strings for consistent comparison.
        history_ids = {
            str(item)
            for item in (user_history or [])
            if item is not None
        }

        def matches_track(question):
            question_track = str(
                question.get("track", "technical")
            ).strip().lower().replace("_", "-")

            return question_track == track_type

        def matches_history(question):
            question_id = question.get(
                "id",
                question.get("question_id", "")
            )

            return str(question_id) not in history_ids

        def matches_difficulty(question):
            if not difficulty:
                return True

            return str(
                question.get("difficulty", "")
            ).strip().lower() == str(difficulty).strip().lower()

        # ---------------------------------------------------------
        # MCQ QUESTIONS
        # ---------------------------------------------------------
        if question_type == "mcq":

            question_pool = self.questions.get("mcq", [])

            eligible_questions = [
                q.copy()
                for q in question_pool
                if isinstance(q, dict)
                and matches_track(q)
                and matches_history(q)
                and matches_difficulty(q)
            ]

            # Prefer questions related to the requested skill.
            if skill_name and eligible_questions:

                skill_tokens = {
                    token for token in skill_name.replace("_", " ").split()
                    if len(token) > 2
                }

                skill_questions = []

                for question in eligible_questions:

                    question_text = str(
                        question.get("question", "")
                    ).lower()

                    keywords = question.get("keywords", [])

                    if not isinstance(keywords, list):
                        keywords = []

                    keyword_text = " ".join(
                        str(keyword).lower() for keyword in keywords
                    )

                    searchable_text = (
                        question_text + " " + keyword_text
                    )

                    if (
                        skill_name in searchable_text
                        or any(
                            token in searchable_text
                            for token in skill_tokens
                        )
                    ):
                        skill_questions.append(question)

                # Use skill-related questions when available.
                # Otherwise retain the eligible track-specific pool.
                if skill_questions:
                    eligible_questions = skill_questions

        # ---------------------------------------------------------
        # CODING QUESTIONS
        # ---------------------------------------------------------
        elif question_type == "coding":

            eligible_questions = []

            # Prefer tasks for the requested programming language.
            language_questions = self.coding_tasks.get(
                skill_name, []
            )

            for question in language_questions:
                if (
                    isinstance(question, dict)
                    and matches_track(question)
                    and matches_history(question)
                    and matches_difficulty(question)
                ):
                    eligible_questions.append(question.copy())

            # If the requested language has no eligible tasks,
            # use other available coding tasks.
            if not eligible_questions:

                for language, task_list in self.coding_tasks.items():

                    if language == skill_name:
                        continue

                    for question in task_list:

                        if (
                            isinstance(question, dict)
                            and matches_track(question)
                            and matches_history(question)
                            and matches_difficulty(question)
                        ):
                            eligible_questions.append(question.copy())

        # ---------------------------------------------------------
        # SCENARIO QUESTIONS
        # ---------------------------------------------------------
        elif question_type in ("scenario", "situational"):

            scenario_questions = self.soft_skills_questions.get(
                "scenarios", []
            )

            eligible_questions = [
                q.copy()
                for q in scenario_questions
                if isinstance(q, dict)
                and matches_track(q)
                and matches_history(q)
                and matches_difficulty(q)
            ]

        else:
            print(
                f"Unsupported question type requested: {question_type}"
            )
            return []

        # ---------------------------------------------------------
        # REMOVE DUPLICATES
        # ---------------------------------------------------------
        unique_questions = []
        seen_ids = set()
        seen_texts = set()

        for question in eligible_questions:

            question_id = str(
                question.get(
                    "id",
                    question.get("question_id", "")
                )
            )

            question_text = str(
                question.get(
                    "question",
                    question.get("question_text", "")
                )
            ).strip().lower()

            normalized_text = " ".join(question_text.split())

            if question_id and question_id in seen_ids:
                continue

            if normalized_text and normalized_text in seen_texts:
                continue

            if question_id:
                seen_ids.add(question_id)

            if normalized_text:
                seen_texts.add(normalized_text)

            unique_questions.append(question)

        random.shuffle(unique_questions)

        return unique_questions[:max(0, count)]



    def _get_additional_questions(
        self,
        count: int,
        user_history: list,
        question_type: str,
        difficulty: Optional[str] = None,
        track_type: str = "technical"
    ) -> list:
        """Get additional validated questions from the in-memory question banks."""

        question_type = str(question_type or "mcq").strip().lower()
        track_type = str(track_type or "technical").strip().lower().replace("_", "-")

        if track_type == "nontechnical":
            track_type = "non-technical"

        try:
            count = max(0, int(count))
        except (TypeError, ValueError):
            return []

        if count == 0:
            return []

        # Normalize previously answered question IDs.
        history_ids = set()

        for item in (user_history or []):
            if isinstance(item, dict):
                item_id = item.get("id", item.get("question_id"))
            else:
                item_id = item

            if item_id is not None:
                history_ids.add(str(item_id))

        # Select the appropriate in-memory question bank.
        if question_type == "mcq":
            question_pool = self.questions.get("mcq", [])
            default_track = "technical"

        elif question_type == "coding":
            question_pool = []

            if track_type == "technical":
                for task_list in self.coding_tasks.values():
                    if isinstance(task_list, list):
                        question_pool.extend(task_list)

            default_track = "technical"

        elif question_type in ("scenario", "situational", "hr_scenario"):
            question_pool = self.soft_skills_questions.get("scenarios", [])
            default_track = "non-technical"

        else:
            print(f"Unsupported additional question type: {question_type}")
            return []

        eligible_questions = []

        for original_question in question_pool:
            if not isinstance(original_question, dict):
                continue

            question = original_question.copy()

            # Check question ID.
            question_id = question.get(
                "id",
                question.get("question_id", "")
            )

            if question_id and str(question_id) in history_ids:
                continue

            # Check question text.
            question_text = str(
                question.get(
                    "question",
                    question.get(
                        "question_text",
                        question.get("description", question.get("title", ""))
                    )
                )
            ).strip()

            if not question_text:
                continue

            # Check track.
            question_track = str(
                question.get("track", default_track)
            ).strip().lower().replace("_", "-")

            if question_track == "nontechnical":
                question_track = "non-technical"

            if question_track != track_type:
                continue

            # Check difficulty when requested.
            if difficulty:
                question_difficulty = str(
                    question.get("difficulty", "")
                ).strip().lower()

                if question_difficulty != str(difficulty).strip().lower():
                    continue

            # Validate MCQ options and correct answer.
            if question_type == "mcq":
                options = question.get("options", [])

                if not isinstance(options, list):
                    continue

                # Remove duplicate options while preserving their order.
                unique_options = []
                seen_options = set()

                for option in options:
                    option_text = str(option).strip()

                    if not option_text:
                        continue

                    normalized_option = option_text.casefold()

                    if normalized_option not in seen_options:
                        seen_options.add(normalized_option)
                        unique_options.append(option_text)

                if len(unique_options) < 2:
                    continue

                correct_answer = str(
                    question.get("correct_answer", "")
                ).strip()

                # Reject invalid answers. Never invent a correct answer.
                matching_option = next(
                    (
                        option for option in unique_options
                        if option.casefold() == correct_answer.casefold()
                    ),
                    None
                )

                if matching_option is None:
                    continue

                question["options"] = unique_options
                question["correct_answer"] = matching_option

            eligible_questions.append(question)

        # Remove duplicate questions using both ID and question text.
        unique_questions = []
        seen_ids = set()
        seen_texts = set()

        for question in eligible_questions:
            question_id = str(
                question.get(
                    "id",
                    question.get("question_id", "")
                )
            ).strip()

            question_text = str(
                question.get(
                    "question",
                    question.get("question_text", "")
                )
            ).strip().casefold()

            normalized_text = " ".join(question_text.split())

            if question_id and question_id in seen_ids:
                continue

            if normalized_text and normalized_text in seen_texts:
                continue

            if question_id:
                seen_ids.add(question_id)

            if normalized_text:
                seen_texts.add(normalized_text)

            unique_questions.append(question)

        random.shuffle(unique_questions)

        return unique_questions[:count]


    def _calculate_difficulty_distribution(self, questions: list) -> dict:
        """Calculate difficulty distribution for questions"""
        distribution = {'easy': 0, 'medium': 0, 'hard': 0}
        for q in questions:
            difficulty = q.get('difficulty', 'medium')  # default to medium
            if difficulty in distribution:
                distribution[difficulty] += 1
        return distribution


# Create the blueprint and generator instance
bp = Blueprint('assessment_api', __name__)

generator = AssessmentGenerator(data_dir=os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data')))

@bp.route('/generate-assessment', methods=['POST'])
def generate_assessment():
    """Generate an assessment based on user selections"""
    try:
        data = request.get_json()

        user_id = data.get('userId')
        track_type = data.get('trackType')
        job_role_id = data.get('jobRoleId')
        difficulty_level = data.get('difficultyLevel')

        if not user_id or not track_type or not job_role_id:
            return jsonify({'error': 'userId, trackType, and jobRoleId are required'}), 400

        # Validate track type
        if track_type.lower() not in ['technical', 'non-technical']:
            return jsonify({'error': 'trackType must be "technical" or "non-technical"'}), 400

        # Generate assessment
        assessment = generator.generate_assessment(
            user_id=user_id,
            track_type=track_type,
            job_role_id=job_role_id,
            difficulty_level=difficulty_level
        )

        return jsonify(assessment)

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@bp.route('/get-available-roles', methods=['GET'])
def get_available_roles():
    """Get list of available job roles for the front page"""
    try:
        # Load roles from the generator
        roles = []

        # Add roles from the generator if available
        generator_roles = generator.job_roles
        if generator_roles:
            # Convert internal job roles to front page format
            for role_id, role_data in list(generator_roles.items())[:50]:  # Limit to first 50
                role = {
                    "track": role_data.get('category', 'technical'),
                    "jobRoleId": role_id,
                    "displayName": role_data.get('job_role_name', 'Unknown Role'),
                    "shortDescription": f"Role in {role_data.get('category', 'technical')} category",
                    "requiredSkillsPreview": role_data.get('required_skills', [])[:5],  # First 5 skills
                }
                roles.append(role)

        return jsonify({
            "success": True,
            "data": {
                "technical": [role for role in roles if role["track"] == "technical"],
                "nonTechnical": [role for role in roles if role["track"] == "non-technical"]
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@bp.route('/get-skills-career-recommendations', methods=['POST'])
def get_skills_career_recommendations():
    """Get career recommendations based on selected skills"""
    try:
        data = request.get_json()

        selected_skills = data.get('skills', [])
        user_scores = data.get('scores', {})  # Skill scores from user performance

        if not selected_skills:
            return jsonify({'error': 'skills are required'}), 400

        # Get job roles that match the selected skills
        matching_roles = []

        # Analyze each job role to see how many of the selected skills it requires
        for role_id, role_data in generator.job_roles.items():
            required_skills = role_data.get('required_skills', [])

            # Count how many of the user's selected skills match this role
            matched_skills = [skill for skill in selected_skills if skill in required_skills]
            match_percentage = len(matched_skills) / len(required_skills) * 100 if required_skills else 0

            # Calculate average score for matched skills if scores are provided
            avg_skill_score = 0
            if user_scores:
                matched_skill_scores = [user_scores.get(skill, 0) for skill in matched_skills if skill in user_scores]
                avg_skill_score = sum(matched_skill_scores) / len(matched_skill_scores) if matched_skill_scores else 0

            if matched_skills:  # Only include roles that have at least one matched skill
                matching_roles.append({
                    'jobRoleId': role_id,
                    'jobRoleName': role_data.get('job_role_name', ''),
                    'category': role_data.get('category', 'technical'),
                    'skillsMatched': len(matched_skills),
                    'totalRequiredSkills': len(required_skills),
                    'matchPercentage': round(match_percentage, 2),
                    'averageScore': round(avg_skill_score, 2),
                    'matchedSkills': matched_skills,
                    'requiredSkills': required_skills,
                    'experienceLevel': role_data.get('experience_level', 'junior')
                })

        # Sort roles by match percentage and average score (descending)
        matching_roles.sort(key=lambda x: (x['matchPercentage'], x['averageScore']), reverse=True)

        return jsonify({
            'success': True,
            'data': {
                'skillsBasedRecommendations': {
                    'selectedSkills': selected_skills,
                    'matchingRoles': matching_roles,
                    'totalCount': len(matching_roles)
                }
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@bp.route('/get-score-based-career-recommendations', methods=['POST'])
def get_score_based_career_recommendations():
    """Get career recommendations based on skill scores and performance"""
    try:
        data = request.get_json()

        skill_scores = data.get('skillScores', {})

        if not skill_scores:
            return jsonify({'error': 'skillScores are required'}), 400

        # Get job roles based on skill strengths and weaknesses
        recommended_roles = []

        for role_id, role_data in generator.job_roles.items():
            required_skills = role_data.get('required_skills', [])

            # Calculate overall fit score based on user's skill scores
            total_possible_score = 0
            actual_score = 0
            matched_skills = []

            for skill in required_skills:
                if skill in skill_scores:
                    matched_skills.append(skill)
                    actual_score += skill_scores[skill]
                    total_possible_score += 100  # Assuming max score is 100

            # If user has any of the required skills, calculate the fit
            if matched_skills:
                fit_score = (actual_score / total_possible_score * 100) if total_possible_score > 0 else 0

                # Identify strong and weak skills for improvement suggestions
                strong_skills = []
                weak_skills = []

                for skill in matched_skills:
                    score = skill_scores[skill]
                    if score >= 70:
                        strong_skills.append({'skill': skill, 'score': score})
                    else:
                        weak_skills.append({'skill': skill, 'score': score})

                # Calculate skill gap for improvement
                skill_gaps = []
                for skill in required_skills:
                    if skill not in skill_scores:
                        # Missing skill
                        skill_gaps.append({
                            'skill': skill,
                            'status': 'missing',
                            'currentScore': 0,
                            'recommendedImprovement': 'High priority to learn'
                        })
                    elif skill_scores[skill] < 70:
                        # Weak skill
                        skill_gaps.append({
                            'skill': skill,
                            'status': 'weak',
                            'currentScore': skill_scores[skill],
                            'recommendedImprovement': 'Focus on improvement'
                        })

                recommended_roles.append({
                    'jobRoleId': role_id,
                    'jobRoleName': role_data.get('job_role_name', ''),
                    'category': role_data.get('category', 'technical'),
                    'fitScore': round(fit_score, 2),
                    'matchedSkillsCount': len(matched_skills),
                    'strongSkills': strong_skills,
                    'weakSkills': weak_skills,
                    'skillGaps': skill_gaps,
                    'requiredSkills': required_skills,
                    'experienceLevel': role_data.get('experience_level', 'junior')
                })

        # Sort roles by fit score (descending)
        recommended_roles.sort(key=lambda x: x['fitScore'], reverse=True)

        return jsonify({
            'success': True,
            'data': {
                'scoreBasedRecommendations': {
                    'totalRolesAnalyzed': len(generator.job_roles),
                    'recommendedRoles': recommended_roles,
                    'improvementSuggestions': get_improvement_suggestions(skill_scores, recommended_roles)
                }
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def get_improvement_suggestions(skill_scores, recommended_roles):
    """Generate improvement suggestions based on skill scores and recommendations"""
    suggestions = []

    # Identify weakest skills across all recommended roles
    all_weak_skills = {}
    all_missing_skills = []

    for role in recommended_roles:
        for weak_skill in role['weakSkills']:
            skill_name = weak_skill['skill']
            if skill_name not in all_weak_skills:
                all_weak_skills[skill_name] = {
                    'skill': skill_name,
                    'currentScore': weak_skill['score'],
                    'rolesNeedingImprovement': []
                }
            all_weak_skills[skill_name]['rolesNeedingImprovement'].append(role['jobRoleName'])

        for gap in role['skillGaps']:
            if gap['status'] == 'missing':
                all_missing_skills.append(gap['skill'])

    # Create improvement suggestions for weak skills
    for skill_name, info in all_weak_skills.items():
        suggestions.append({
            'type': 'improve_existing',
            'skill': info['skill'],
            'currentScore': info['currentScore'],
            'rolesAffected': info['rolesNeedingImprovement'],
            'suggestion': f"Improve '{info['skill']}' to increase fit for {len(info['rolesNeedingImprovement'])} role(s)",
            'priority': 'high' if info['currentScore'] < 50 else ('medium' if info['currentScore'] < 70 else 'low')
        })

    # Create learning suggestions for missing skills
    for skill_name in set(all_missing_skills):
        roles_needing_skill = []
        for role in recommended_roles:
            if skill_name in [gap['skill'] for gap in role['skillGaps'] if gap['status'] == 'missing']:
                roles_needing_skill.append(role['jobRoleName'])

        suggestions.append({
            'type': 'learn_new',
            'skill': skill_name,
            'currentScore': 0,
            'rolesAffected': roles_needing_skill,
            'suggestion': f"Learn '{skill_name}' to qualify for {len(roles_needing_skill)} role(s)",
            'priority': 'high'
        })

    # Sort by priority and score
    suggestions.sort(key=lambda x: (
        {'high': 0, 'medium': 1, 'low': 2}[x['priority']],
        x['currentScore']
    ))

    return suggestions


@bp.route('/get-detailed-performance-analysis', methods=['POST'])
def get_detailed_performance_analysis():
    """Get detailed performance analysis with strengths, weaknesses, and improvement suggestions"""
    try:
        data = request.get_json()

        skill_scores = data.get('skillScores', {})
        track_type = data.get('trackType', 'technical')

        if not skill_scores:
            return jsonify({'error': 'skillScores are required'}), 400

        # Categorize skills into strengths and weaknesses
        strengths = []
        weaknesses = []

        for skill, score in skill_scores.items():
            skill_info = {
                'skill': skill,
                'score': score,
                'category': 'strength' if score >= 70 else 'weakness'
            }

            if score >= 70:
                strengths.append(skill_info)
            else:
                weaknesses.append(skill_info)

        # Sort by score (descending for strengths, ascending for weaknesses)
        strengths.sort(key=lambda x: x['score'], reverse=True)
        weaknesses.sort(key=lambda x: x['score'])

        # Generate detailed improvement suggestions with specific courses and topics
        improvement_plan = generate_improvement_plan(weaknesses, track_type)

        # Generate resources for strengths to maintain excellence
        strength_resources = generate_strength_resources(strengths, track_type)

        # Get relevant projects for the track type
        relevant_projects = get_relevant_projects(track_type)

        # Get upskilling plan
        upskilling_plan = generate_upskilling_plan(weaknesses, track_type)

        # Get resources
        resources = get_learning_resources(track_type)

        return jsonify({
            'success': True,
            'data': {
                'trackType': track_type,
                'softSkillsPerformance': {
                    'strengths': strengths,
                    'weaknesses': weaknesses,
                    'strengthsCount': len(strengths),
                    'weaknessesCount': len(weaknesses)
                },
                'areasForImprovement': [w['skill'] for w in weaknesses],
                'improvementPlan': improvement_plan,
                'strengthResources': strength_resources,
                'relevantProjects': relevant_projects,
                'upskillingPlan': upskilling_plan,
                'learningResources': resources
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def generate_improvement_plan(weaknesses, track_type):
    """Generate detailed improvement plan with specific topics and courses"""
    improvement_plan = []

    # Define improvement courses based on track type
    if track_type.lower() == 'technical':
        improvement_courses = {
            'python': {
                'topics': ['Advanced Python', 'Python Best Practices', 'Performance Optimization'],
                'courses': ['Python for Data Science', 'Advanced Python Programming', 'Python Design Patterns'],
                'timeframe': '2-4 weeks'
            },
            'javascript': {
                'topics': ['ES6+', 'React/Angular', 'Node.js'],
                'courses': ['Modern JavaScript', 'React Masterclass', 'Full Stack JavaScript'],
                'timeframe': '3-6 weeks'
            },
            'data_structures': {
                'topics': ['Algorithms', 'Trees', 'Graphs', 'Dynamic Programming'],
                'courses': ['Data Structures & Algorithms', 'Competitive Programming'],
                'timeframe': '4-8 weeks'
            },
            'algorithms': {
                'topics': ['Sorting', 'Search', 'Graph Algorithms', 'Dynamic Programming'],
                'courses': ['Algorithm Design', 'LeetCode Practice'],
                'timeframe': '4-8 weeks'
            },
            'sql': {
                'topics': ['Advanced SQL', 'Database Design', 'Performance Tuning'],
                'courses': ['SQL for Data Science', 'Advanced Database Management'],
                'timeframe': '2-4 weeks'
            }
        }
    else:  # non-technical
        improvement_courses = {
            'communication': {
                'topics': ['Public Speaking', 'Written Communication', 'Presentation Skills'],
                'courses': ['Communication Mastery', 'Business Communication', 'Public Speaking Workshop'],
                'timeframe': '2-4 weeks'
            },
            'leadership': {
                'topics': ['Team Management', 'Decision Making', 'Strategic Thinking'],
                'courses': ['Leadership Excellence', 'Management Skills', 'Executive Leadership'],
                'timeframe': '4-8 weeks'
            },
            'time_management': {
                'topics': ['Prioritization', 'Scheduling', 'Productivity'],
                'courses': ['Time Management Mastery', 'Productivity Hacks', 'Personal Organization'],
                'timeframe': '1-2 weeks'
            },
            'decision_making': {
                'topics': ['Critical Thinking', 'Problem Solving', 'Risk Assessment'],
                'courses': ['Decision Making Skills', 'Critical Thinking', 'Problem Solving'],
                'timeframe': '2-3 weeks'
            },
            'negotiation': {
                'topics': ['Negotiation Techniques', 'Conflict Resolution', 'Persuasion'],
                'courses': ['Negotiation Mastery', 'Conflict Resolution', 'Business Negotiation'],
                'timeframe': '2-3 weeks'
            }
        }

    for weakness in weaknesses:
        skill = weakness['skill'].lower()
        score = weakness['score']

        improvement_info = {
            'skill': weakness['skill'],
            'currentScore': score,
            'suggestedImprovement': f"Target score of 70+ to move from weakness to strength"
        }

        # Add specific courses and topics if available
        if skill in improvement_courses:
            course_info = improvement_courses[skill]
            improvement_info.update({
                'topicsToFocus': course_info['topics'],
                'recommendedCourses': course_info['courses'],
                'estimatedTimeframe': course_info['timeframe'],
                'actionSteps': [
                    f"Complete {course_info['courses'][0] if course_info['courses'] else 'relevant course'}",
                    f"Practice {course_info['topics'][0] if course_info['topics'] else 'the skill'} daily",
                    f"Seek feedback on improvement progress"
                ]
            })
        else:
            # Generic improvement suggestions
            improvement_info.update({
                'topicsToFocus': [f'Fundamentals of {skill}', f'Intermediate {skill}', f'Advanced {skill}'],
                'recommendedCourses': [f'Introduction to {skill}', f'Advanced {skill} Course'],
                'estimatedTimeframe': '3-6 weeks',
                'actionSteps': [
                    f"Study fundamentals of {skill}",
                    f"Practice {skill} regularly",
                    f"Take online course on {skill}",
                    f"Seek mentorship for {skill} improvement"
                ]
            })

        improvement_plan.append(improvement_info)

    return improvement_plan


def generate_strength_resources(strengths, track_type):
    """Generate resources to maintain and enhance strengths"""
    resources = []

    for strength in strengths:
        skill = strength['skill'].lower()
        resource_info = {
            'skill': strength['skill'],
            'currentScore': strength['score'],
            'status': 'strength'
        }

        if track_type.lower() == 'technical':
            resource_info['maintenanceSuggestions'] = [
                f"Stay updated with latest {skill} trends",
                f"Contribute to {skill} open source projects",
                f"Mentor others in {skill}",
                f"Take advanced {skill} courses to deepen expertise"
            ]
            resource_info['advancedTopics'] = [
                f"Advanced {skill} techniques",
                f"{skill} best practices",
                f"Performance optimization in {skill}",
                f"Emerging trends in {skill}"
            ]
        else:
            resource_info['maintenanceSuggestions'] = [
                f"Continue practicing {skill}",
                f"Share {skill} knowledge with team",
                f"Seek leadership opportunities using {skill}",
                f"Take advanced {skill} workshops"
            ]
            resource_info['advancedTopics'] = [
                f"Advanced {skill} techniques",
                f"Strategic application of {skill}",
                f"Teaching others {skill}",
                f"Industry best practices for {skill}"
            ]

        resources.append(resource_info)

    return resources


def get_relevant_projects(track_type):
    """Get relevant projects for the track type"""
    if track_type.lower() == 'technical':
        return [
            {
                'projectName': 'Full Stack Web Application',
                'description': 'Build a complete web application using modern technologies',
                'skillsUsed': ['javascript', 'python', 'sql', 'react'],
                'difficulty': 'intermediate'
            },
            {
                'projectName': 'Data Analysis Project',
                'description': 'Analyze real-world dataset and present insights',
                'skillsUsed': ['python', 'data_structures', 'algorithms'],
                'difficulty': 'intermediate'
            }
        ]
    else:
        return [
            {
                'projectName': 'Leadership Workshop',
                'description': 'Organize and lead a team project',
                'skillsUsed': ['leadership', 'communication', 'decision_making'],
                'difficulty': 'intermediate'
            },
            {
                'projectName': 'Team Collaboration Project',
                'description': 'Work on a cross-functional team project',
                'skillsUsed': ['communication', 'teamwork', 'negotiation'],
                'difficulty': 'beginner'
            }
        ]


def generate_upskilling_plan(weaknesses, track_type):
    """Generate a structured upskilling plan"""
    weeks = []

    for i, weakness in enumerate(weaknesses[:3]):  # Focus on top 3 weaknesses
        week_num = i + 1
        weeks.append({
            'week': f'Week {week_num*2 - 1}-{week_num*2}',
            'focusSkill': weakness['skill'],
            'targetScore': min(70, weakness['score'] + 20),  # Aim to improve by 20 points
            'activities': [
                f"Study fundamentals of {weakness['skill']}",
                f"Complete practice exercises for {weakness['skill']}",
                f"Take online course on {weakness['skill']}",
                f"Apply {weakness['skill']} in practical scenarios"
            ],
            'resources': [
                f"Course: Introduction to {weakness['skill']}",
                f"Practice: {weakness['skill']} exercises",
                f"Reading: {weakness['skill']} best practices"
            ]
        })

    return weeks


def get_learning_resources(track_type):
    """Get general learning resources"""
    if track_type.lower() == 'technical':
        return {
            'courses': [
                'Coursera Technical Skills',
                'Udemy Programming Courses',
                'Pluralsight Technical Training',
                'Codecademy Interactive Learning'
            ],
            'books': [
                'Clean Code by Robert Martin',
                'Design Patterns by Gang of Four',
                'Cracking the Coding Interview'
            ],
            'platforms': [
                'LeetCode for practice',
                'HackerRank challenges',
                'GitHub for projects',
                'Stack Overflow for help'
            ]
        }
    else:
        return {
            'courses': [
                'Coursera Leadership Courses',
                'Udemy Communication Skills',
                'LinkedIn Learning Management',
                'edX Business Skills'
            ],
            'books': [
                'Leaders Eat Last by Simon Sinek',
                'How to Win Friends and Influence People',
                'The 7 Habits of Highly Effective People'
            ],
            'platforms': [
                'Dale Carnegie Training',
                'Toastmasters International',
                'Harvard Business Review',
                'MindTools for Management'
            ]
        }
