from flask import Blueprint, jsonify, request
import json
import os
import random
import copy
import uuid
import re
import sqlite3
import hashlib
import urllib.request
import urllib.error
from datetime import datetime, timedelta

try:
    from dotenv import load_dotenv
    # Load backend/.env even when the server is started from the project root.
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))
except Exception:
    pass

bp = Blueprint("questions", __name__, url_prefix="/api/questions")

# In-memory storage
assessments = {}
print("Initialized assessments dictionary")

# Supported coding skills
CODING_SKILLS_LIST = [
    "python", "java", "javascript", "c", "c++", "assembly language", "sql",
    "objective-c", "ruby", "rust", "html", "css", "jsx", "mongodb",
    "prolog", "absys", "datalog", "alma-0", "php", "pascal"
]


# ------------------------- HELPERS ------------------------- #

def _data_base_dir():
    """Return project base data directory (safe guard)."""
    try:
        return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..")
    except Exception:
        return os.path.dirname(os.path.abspath(__file__))


def load_json_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Could not load JSON file {path}: {e}")
        return {}


def load_questions_for_skill(skill_name, track_type="technical"):
    """Load skill questions from the requested track folder(s)."""
    empty = {"easy": [], "medium": [], "advanced": []}
    try:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        normalized_track = str(track_type).strip().lower().replace("-", "").replace("_", "")
        if normalized_track == "technical":
            folders = ["technical"]
        elif normalized_track in ("nontechnical", "softskills"):
            folders = ["non_technical"]
        else:
            folders = ["technical", "non_technical"]

        skill_formatted = str(skill_name).strip().lower().replace(" ", "_")
        merged = {"easy": [], "medium": [], "advanced": []}
        for folder in folders:
            skill_dir = os.path.join(base_dir, "data", "skills", folder)
            candidates = [
                os.path.join(skill_dir, f"{skill_formatted}.json"),
                os.path.join(skill_dir, f"{skill_formatted}_extended.json"),
            ]
            for skill_file in candidates:
                if not os.path.isfile(skill_file):
                    continue
                data = load_json_file(skill_file)
                questions = data.get("questions", {}) if isinstance(data, dict) else {}
                for level in ("easy", "medium", "advanced"):
                    for question in questions.get(level, []) if isinstance(questions, dict) else []:
                        if isinstance(question, dict):
                            item = copy.deepcopy(question)
                            item.setdefault("skill", skill_name)
                            merged[level].append(item)
        return merged
    except Exception as e:
        print(f"Error loading questions for skill {skill_name}: {e}")
        return empty


# ------------------------- GROQ + QUESTION HISTORY ------------------------- #

_HISTORY_DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "instance", "question_history.sqlite3")


def _question_text(question):
    return str(question.get("question") or question.get("title") or "").strip()


def _question_fingerprint(question):
    normalized = re.sub(r"\s+", " ", _question_text(question).lower()).strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest() if normalized else ""


def _history_connection():
    os.makedirs(os.path.dirname(_HISTORY_DB), exist_ok=True)
    conn = sqlite3.connect(_HISTORY_DB, timeout=10)
    conn.execute("CREATE TABLE IF NOT EXISTS question_history (user_id TEXT NOT NULL, fingerprint TEXT NOT NULL, question_text TEXT NOT NULL, used_at TEXT NOT NULL, PRIMARY KEY(user_id, fingerprint))")
    return conn


def _recent_question_fingerprints(user_id, days=90):
    cutoff = (datetime.utcnow() - timedelta(days=days)).isoformat()
    try:
        with _history_connection() as conn:
            rows = conn.execute("SELECT fingerprint FROM question_history WHERE user_id=? AND used_at>=?", (str(user_id), cutoff)).fetchall()
        return {row[0] for row in rows}
    except Exception as e:
        print(f"Question history read skipped: {e}")
        return set()


def _record_question_history(user_id, questions):
    if not user_id or not questions:
        return
    now = datetime.utcnow().isoformat()
    records = []
    for question in questions:
        fingerprint = _question_fingerprint(question)
        if fingerprint:
            records.append((str(user_id), fingerprint, _question_text(question), now))
    if not records:
        return
    try:
        with _history_connection() as conn:
            conn.executemany("INSERT OR REPLACE INTO question_history(user_id, fingerprint, question_text, used_at) VALUES (?, ?, ?, ?)", records)
    except Exception as e:
        print(f"Question history write skipped: {e}")


def _generate_groq_questions(user_id, job_role, skills, level, track, count, existing_questions):
    """Generate validated MCQ/open questions through Groq; return [] on any failure."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or count <= 0:
        return []

    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    skill_text = ", ".join(str(skill) for skill in skills if str(skill).strip()) or "the selected subject"
    examples = [_question_text(q) for q in existing_questions if _question_text(q)][:20]
    prompt = f"""Create {count} original assessment questions for job role: {job_role}.
Selected skills: {skill_text}. Track: {track}. Difficulty: {level}.
Return ONLY a JSON array. Each item must have: question (string), type (mcq or open),
options (array of exactly 4 strings for mcq; omit for open), correct_answer (must exactly match
one option for mcq; omit for open), explanation (short string), skill (one selected skill).
For easy use MCQ only. For advanced use open only. For medium use a mix.
Do not create HR, behavioral, personality, communication, leadership, or voice-interview questions
unless the track is nontechnical. Keep every question directly relevant to the selected skills.
Do not repeat or paraphrase these existing questions: {json.dumps(examples, ensure_ascii=False)}"""
    payload = {
        "model": model,
        "temperature": 0.6,
        "max_tokens": 3500,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": "You create accurate, unambiguous assessment questions. Output valid JSON only."},
            {"role": "user", "content": prompt + "\nUse this exact JSON object shape: {\"questions\": [...]}"},
        ],
    }
    request_obj = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request_obj, timeout=35) as response:
            response_data = json.loads(response.read().decode("utf-8"))
        content = response_data["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        generated = parsed.get("questions", []) if isinstance(parsed, dict) else parsed
        if not isinstance(generated, list):
            return []

        allowed_skills = {str(skill).strip().lower() for skill in skills}
        existing_fingerprints = {_question_fingerprint(q) for q in existing_questions}
        validated = []
        for item in generated:
            if not isinstance(item, dict):
                continue
            question_text = str(item.get("question", "")).strip()
            kind = str(item.get("type", "")).lower()
            skill = str(item.get("skill", "")).strip()
            if len(question_text) < 12 or not skill or skill.lower() not in allowed_skills:
                continue
            if level == "easy" and kind != "mcq":
                continue
            if level == "advanced" and kind != "open":
                continue
            if kind == "mcq":
                options = item.get("options")
                answer = item.get("correct_answer")
                if not isinstance(options, list) or len(options) != 4 or not all(isinstance(x, str) and x.strip() for x in options):
                    continue
                options = [x.strip() for x in options]
                if len({x.lower() for x in options}) != 4 or answer not in options:
                    continue
            elif kind == "open":
                options = None
            else:
                continue
            normalized = {"question": question_text, "skill": skill, "difficulty": level, "level": level, "track": track, "type": kind, "id": f"groq-{uuid.uuid4().hex}"}
            if options is not None:
                normalized["options"] = options
                normalized["correct_answer"] = answer
            explanation = str(item.get("explanation", "")).strip()
            if explanation:
                normalized["explanation"] = explanation[:500]
            fingerprint = _question_fingerprint(normalized)
            if fingerprint in existing_fingerprints:
                continue
            existing_fingerprints.add(fingerprint)
            validated.append(normalized)
            if len(validated) >= count:
                break
        return validated
    except urllib.error.HTTPError as e:
        details = e.read().decode("utf-8", errors="replace")[:500]
        print(f"Groq request failed ({e.code}): {details}")
    except Exception as e:
        print(f"Groq question generation unavailable; using question bank only: {e}")
    return []


def load_general_questions():
    """Loads general question bank"""
    try:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        qpath = os.path.join(base_dir, "data", "general_questions.json")
        data = load_json_file(qpath)
        questions = data.get("questions", {"easy": [], "medium": [], "advanced": []})

        # Ensure options are unique within each MCQ question
        for level in ["easy", "medium", "advanced"]:
            for question in questions.get(level, []):
                if "options" in question:
                    # Remove duplicate options while preserving order
                    seen = set()
                    unique_options = []
                    for option in question["options"]:
                        if option not in seen:
                            seen.add(option)
                            unique_options.append(option)
                    question["options"] = unique_options

                    # If correct answer is in the removed duplicates, update it
                    if question.get("correct_answer") not in question["options"]:
                        # Set the first option as correct if original correct answer was removed
                        if question["options"]:
                            question["correct_answer"] = question["options"][0]

        return questions
    except Exception as e:
        print(f"Error loading general questions: {e}")
        return {"easy": [], "medium": [], "advanced": []}


def load_soft_skills_questions(job_role: str):
    """Load soft skills questions for specific job role"""
    try:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        soft_dir = os.path.join(base_dir, "data", "soft_skills")

        filename = job_role.lower().replace(" ", "_") + ".json"
        fp = os.path.join(soft_dir, filename)

        if os.path.exists(fp):
            data = load_json_file(fp)
            questions = data.get("questions", {"easy": [], "medium": [], "advanced": []})
        else:
            general_fp = os.path.join(soft_dir, "general.json")
            if os.path.exists(general_fp):
                data = load_json_file(general_fp)
                questions = data.get("questions", {"easy": [], "medium": [], "advanced": []})
            else:
                questions = {"easy": [], "medium": [], "advanced": []}

        # Ensure options are unique within each MCQ question
        for level in ["easy", "medium", "advanced"]:
            for question in questions.get(level, []):
                if "options" in question:
                    # Remove duplicate options while preserving order
                    seen = set()
                    unique_options = []
                    for option in question["options"]:
                        if option not in seen:
                            seen.add(option)
                            unique_options.append(option)
                    question["options"] = unique_options

                    # If correct answer is in the removed duplicates, update it
                    if question.get("correct_answer") not in question["options"]:
                        # Set the first option as correct if original correct answer was removed
                        if question["options"]:
                            question["correct_answer"] = question["options"][0]

        return questions
    except Exception as e:
        print(f"Error loading soft skills questions: {e}")
        return {"easy": [], "medium": [], "advanced": []}


def load_hr_questions():
    """Load HR questions from the data file"""
    try:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        hr_file = os.path.join(base_dir, "data", "questions", "hr_round.json")

        if os.path.exists(hr_file):
            data = load_json_file(hr_file)
            questions = data.get("questions", [])

            # Ensure options are unique within each MCQ question
            for question in questions:
                if "options" in question:
                    # Remove duplicate options while preserving order
                    seen = set()
                    unique_options = []
                    for option in question["options"]:
                        if option not in seen:
                            seen.add(option)
                            unique_options.append(option)
                    question["options"] = unique_options

                    # If correct answer is in the removed duplicates, update it
                    if question.get("correct_answer") not in question["options"]:
                        # Set the first option as correct if original correct answer was removed
                        if question["options"]:
                            question["correct_answer"] = question["options"][0]

            return questions
        else:
            print(f"HR questions file not found at: {hr_file}")
            return []
    except Exception as e:
        print(f"Error loading HR questions: {e}")
        return []


def load_coding_tasks(skill_name):
    """Load coding tasks for a specific skill"""
    try:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        coding_tasks_dir = os.path.join(base_dir, "data", "coding_tasks")

        filename = skill_name.lower().replace(" ", "_") + ".json"
        file_path = os.path.join(coding_tasks_dir, filename)

        # If specific skill file doesn't exist, try fallbacks
        if not os.path.exists(file_path):
            language_files = ["python.json", "javascript.json", "java.json"]
            for lang_file in language_files:
                lang_path = os.path.join(coding_tasks_dir, lang_file)
                if os.path.exists(lang_path):
                    file_path = lang_path
                    break

        if not os.path.exists(file_path):
            print(f"No coding task file found for {skill_name}; searched path: {file_path}")
            return []

        data = load_json_file(file_path)
        tasks = data.get("tasks", [])

        # Ensure options are unique within each MCQ coding task question
        for task in tasks:
            if "options" in task:
                # Remove duplicate options while preserving order
                seen = set()
                unique_options = []
                for option in task["options"]:
                    if option not in seen:
                        seen.add(option)
                        unique_options.append(option)
                task["options"] = unique_options

                # If correct answer is in the removed duplicates, update it
                if task.get("correct_answer") not in task["options"]:
                    # Set the first option as correct if original correct answer was removed
                    if task["options"]:
                        task["correct_answer"] = task["options"][0]

        return tasks
    except Exception as e:
        print(f"Error loading coding tasks for {skill_name}: {e}")
        return []


def categorize_tasks_by_difficulty(tasks):
    """Categorize coding tasks by difficulty level"""
    categorized = {"easy": [], "medium": [], "advanced": []}
    for task in tasks:
        difficulty = str(task.get("difficulty", "medium")).lower()
        if difficulty in ["easy", "beginner"]:
            categorized["easy"].append(task)
        elif difficulty in ["medium", "intermediate"]:
            categorized["medium"].append(task)
        elif difficulty in ["hard", "advanced"]:
            categorized["advanced"].append(task)
        else:
            categorized["medium"].append(task)
    return categorized


def pick_random(arr, count):
    """Pick N random items (safe when count > len(arr))"""
    if not arr or count <= 0:
        return []
    if len(arr) <= count:
        return copy.deepcopy(arr)
    # Shuffle the array first to ensure randomness
    shuffled_arr = copy.deepcopy(arr)
    random.shuffle(shuffled_arr)
    return shuffled_arr[:count]


def filter_questions_by_type(questions, level):
    """Level-based filtering"""
    if level == "easy":
        return [q for q in questions if "options" in q]
    elif level == "medium":
        return [q for q in questions if "options" in q or "options" not in q]  # Include all for medium
    elif level == "advanced":
        return [q for q in questions if "options" not in q]
    return questions


def _generate_questions_logic(data):
    user_id = data.get("userId")
    job_role = data.get("jobRole")
    selected_skills = data.get("selectedSkills", [])
    include_soft = data.get("includeSoftSkills", False)
    assessment_type = data.get("assessmentType", "combined")  # technical, soft-skills, combined
    track = data.get("track", "both")  # technical, nonTechnical, both

    print(
        f"Generating questions with data: user_id={user_id}, job_role={job_role}, selected_skills={selected_skills}, assessment_type={assessment_type}, track={track}"
    )

    if not user_id or not job_role or not selected_skills:
        print("Missing required data for assessment generation")
        return {"error": "userId, jobRole, selectedSkills required"}, 400

    assessment_id = f"assessment_{uuid.uuid4()}"
    print(f"Generated assessment ID: {assessment_id}")

    coding_selected = [s.lower() for s in selected_skills if s.lower() in CODING_SKILLS_LIST]

    # Determine track based on assessment type if not explicitly provided
    if not track or track == "both":
        if assessment_type == "technical":
            track = "technical"
        elif assessment_type == "soft-skills":
            track = "nonTechnical"
        else:
            track = "both"

    # Category is authoritative: Technical must never include HR/voice HR.
    if assessment_type == "technical":
        track = "technical"
    elif assessment_type == "soft-skills":
        track = "nonTechnical"

    # Ensure softSkills structure exists if needed
    need_soft = include_soft or (assessment_type in ["soft-skills", "combined"])
    previously_used = _recent_question_fingerprints(user_id)

    assessment_data = {
        "assessmentId": assessment_id,
        "userId": user_id,
        "jobRole": job_role,
        "selectedSkills": selected_skills,
        "codingSelected": coding_selected,
        "includeSoftSkills": include_soft,
        "assessmentType": assessment_type,
        "track": track,  # Add track field
        "general": {"easy": [], "medium": [], "advanced": []},
        "coding": {"easy": [], "medium": [], "advanced": []},
        "softSkills": {"easy": [], "medium": [], "advanced": []} if need_soft else None,
        "hr": {"easy": [], "medium": [], "advanced": []},  # Add HR questions
        "voice_hr": {"easy": [], "medium": [], "advanced": []},  # Add voice HR questions
        "timing": {
            "easy": {"start": None, "end": None, "duration": 0},
            "medium": {"start": None, "end": None, "duration": 0},
            "advanced": {"start": None, "end": None, "duration": 0},
        },
        "answers": {},
        "codingAnalysis": {},
        "softSkillsAnalysis": {},
        "used_question_ids": set(),  # Track used questions to avoid repetition
    }

    # Load skill-specific questions for each selected skill
    skill_specific_questions = {}
    for skill in selected_skills:
        skill_questions = load_questions_for_skill(skill, track)
        skill_specific_questions[skill] = skill_questions
        print(f"Loaded {len(skill_questions.get('easy', [])) + len(skill_questions.get('medium', [])) + len(skill_questions.get('advanced', []))} questions for skill: {skill}")

    # 1) GENERAL QUESTIONS
    general_questions = load_general_questions()
    print(
        f"Loaded general questions: easy={len(general_questions.get('easy', []))}, medium={len(general_questions.get('medium', []))}, advanced={len(general_questions.get('advanced', []))}"
    )

    # 2) CODING POOL (build full pool first) - only if technical or combined assessment
    all_coding_questions = {"easy": [], "medium": [], "advanced": []}

    if assessment_type in ["technical", "combined"]:
        for skill in coding_selected:
            tasks = load_coding_tasks(skill)
            categorized_tasks = categorize_tasks_by_difficulty(tasks)
            print(
                f"Loaded coding tasks for {skill}: easy={len(categorized_tasks.get('easy', []))}, medium={len(categorized_tasks.get('medium', []))}, advanced={len(categorized_tasks.get('advanced', []))}"
            )
            for level in ["easy", "medium", "advanced"]:
                all_coding_questions[level].extend(categorized_tasks.get(level, []))

    # 3) SOFT SKILLS POOL - only if needed
    soft_data = load_soft_skills_questions(job_role) if need_soft else {"easy": [], "medium": [], "advanced": []}
    print(
        f"Loaded soft skills questions: easy={len(soft_data.get('easy', []))}, medium={len(soft_data.get('medium', []))}, advanced={len(soft_data.get('advanced', []))}"
    )

    # 4) HR QUESTIONS POOL
    hr_questions = load_hr_questions()  # Load HR questions
    print(
        f"Loaded HR questions: {len(hr_questions)} total"
    )

    # ===== FINAL QUESTION ASSEMBLY PER LEVEL ===== #
    for level in ["easy", "medium", "advanced"]:
        # SELECT QUESTIONS FROM SKILL-SPECIFIC DATA FIRST
        skill_questions_pool = []
        for skill in selected_skills:
            skill_questions = skill_specific_questions.get(skill, {}).get(level, [])
            # Add skill identifier to each question
            for q in skill_questions:
                q['skill'] = skill
            skill_questions_pool.extend(skill_questions)

        # GENERAL: select questions that match the chosen assessment track.
        # Skill-specific questions are already loaded from the selected track folder.
        general_pool = filter_questions_by_type(general_questions.get(level, []), level)

        selected_track = (
            str(track).strip().lower().replace("-", "").replace("_", "")
        )

        if selected_track == "technical":
            # Technical assessments must not receive non-technical questions.
            general_pool = [
                q for q in general_pool
                if str(q.get("track", "both")).strip().lower()
                    .replace("-", "").replace("_", "") in ("technical", "both")
            ]
        elif selected_track == "nontechnical":
            # Non-technical assessments must only receive non-technical questions.
            general_pool = [
                q for q in general_pool
                if str(q.get("track", "both")).strip().lower()
                    .replace("-", "").replace("_", "") in ("nontechnical", "both")
            ]

        # Combine track-specific skill questions with the filtered general bank.
        combined_pool = skill_questions_pool + general_pool

        # Filter out questions already used in this assessment.
        available_general = [
            q for q in combined_pool
            if q.get("id") not in assessment_data["used_question_ids"]
            and _question_fingerprint(q) not in previously_used
        ]


        # JSON bank first; Groq is called only when fewer than 15 usable questions remain.
        if len(available_general) < 15:
            missing_count = 15 - len(available_general)
            groq_questions = _generate_groq_questions(
                user_id, job_role, selected_skills, level, track, missing_count,
                available_general
            )
            available_general.extend(groq_questions)
            print(f"Groq supplied {len(groq_questions)} additional questions for {level}")

        g_take = min(random.randint(15, 20), len(available_general)) if available_general else 0
        general_selected = pick_random(available_general, g_take)
        print(f"Selected {len(general_selected)} general questions for {level} level from {len(available_general)} available after skill filtering")

        for i, q in enumerate(general_selected):
            item = copy.deepcopy(q)
            if "id" not in item:
                item["id"] = f"general-{level}-{i+1}"
            assessment_data["general"][level].append(item)
            assessment_data['used_question_ids'].add(item['id'])

        # CODING: Total of 15-20 coding tasks across all levels for technical assessments with programming skills
        # Note: Coding questions are collected here but will be shown after all general questions are completed
        if assessment_type in ["technical", "combined"] and coding_selected:
            # For the first level (easy), select 5-7 coding tasks
            # For the second level (medium), select 5-7 coding tasks
            # For the third level (advanced), select 5-7 coding tasks
            # This will give us a total of 15-21 coding tasks across all levels
            coding_pool = all_coding_questions.get(level, [])
            # Filter out already used questions
            coding_pool = all_coding_questions.get(level, [])

            # First, exclude questions already used in this assessment
            # and questions used in the previous 90 days.
            available_coding = [
                q for q in coding_pool
                if q.get("id") not in assessment_data["used_question_ids"]
                and _question_fingerprint(q) not in previously_used
            ]

            # If fewer than 5 unused coding questions are available,
            # allow previously used questions as a fallback.
            if len(available_coding) < 5:
                fallback_coding = [
                    q for q in coding_pool
                    if q.get("id") not in assessment_data["used_question_ids"]
                ]

                if len(fallback_coding) > len(available_coding):
                    print(
                        f"Coding history fallback for {level}: "
                        f"{len(available_coding)} unused questions, "
                        f"{len(fallback_coding)} reusable questions"
                    )
                    available_coding = fallback_coding

            # Select available coding tasks for this difficulty level.
            c_take = min(random.randint(5, 7), len(available_coding))
            coding_selected_tasks = (
                pick_random(available_coding, c_take)
                if c_take > 0 else []
            )

            print(
                f"Selected {len(coding_selected_tasks)} coding "
                f"questions for {level} level"
            )

            for i, q in enumerate(coding_selected_tasks):
                item = copy.deepcopy(q)
                item["skill"] = "coding"
                # Determine language based on the skill that loaded this question
                skill_language_map = {
                    "python": "python",
                    "java": "java",
                    "javascript": "javascript",
                    "c": "c",
                    "cpp": "cpp"
                }
                # Set language based on the skill that was selected
                item["language"] = "python"  # default
                for skill in coding_selected:
                    if skill in skill_language_map:
                        item["language"] = skill_language_map[skill]
                        break

                # Ensure coding questions have required fields
                if "question" not in item and "title" in item:
                    item["question"] = item["title"]
                if "inputFormat" not in item:
                    item["inputFormat"] = "Standard input format"
                if "outputFormat" not in item:
                    item["outputFormat"] = "Standard output format"
                if "constraints" not in item:
                    item["constraints"] = "Time limit: 1s, Memory limit: 256MB"
                if "sampleInput" not in item:
                    item["sampleInput"] = "Sample input here"
                if "sampleOutput" not in item:
                    item["sampleOutput"] = "Sample output here"
                if "expectedInputOutput" not in item:
                    item["expectedInputOutput"] = "Provide a clear explanation of what the function should do with the given input and expected output."
                if "testCases" not in item:
                    item["testCases"] = {"visible": [], "hidden": []}
                if "difficulty" not in item:
                    item["difficulty"] = level
                if "id" not in item:
                    item["id"] = f"coding-{level}-{i+1}"
                assessment_data["coding"][level].append(item)
                assessment_data['used_question_ids'].add(item['id'])

        # SOFT SKILLS: for soft-skills assessments or combined
        if assessment_type in ["soft-skills", "combined"] or include_soft:
            soft_pool = soft_data.get(level, [])
            # Filter out already used questions
            available_soft = [q for q in soft_pool if q.get('id') not in assessment_data['used_question_ids'] and _question_fingerprint(q) not in previously_used]
            soft_selected_pool = [q for q in available_soft if "options" not in q]

            if len(soft_selected_pool) < 2:
                mcq_questions = [q for q in available_soft if "options" in q]
                converted_questions = []
                for q in mcq_questions:
                    converted_q = copy.deepcopy(q)
                    converted_q.pop("options", None)
                    converted_q.pop("correct_answer", None)
                    converted_q['id'] = converted_q.get('id', f"converted-soft-{level}-{len(converted_questions)+1}")
                    converted_questions.append(converted_q)
                soft_selected_pool.extend(converted_questions)

            s_take = min(random.randint(1, 2), len(soft_selected_pool)) if soft_selected_pool else 0
            soft_selected = pick_random(soft_selected_pool, s_take) if s_take > 0 else []
            print(f"Selected {len(soft_selected)} soft skills questions for {level} level")

            # ensure softSkills exists in assessment_data
            if assessment_data["softSkills"] is None:
                assessment_data["softSkills"] = {"easy": [], "medium": [], "advanced": []}

            for i, q in enumerate(soft_selected):
                item = copy.deepcopy(q)
                item["skill"] = "soft-skills"
                if "id" not in item:
                    item["id"] = f"soft-{level}-{i+1}"
                assessment_data["softSkills"][level].append(item)
                assessment_data['used_question_ids'].add(item['id'])

        # HR QUESTIONS: Add HR questions for both technical and non-technical assessments
        if assessment_type in ["soft-skills", "combined"]:
            hr_pool = hr_questions
            # Filter out already used questions
            available_hr = [q for q in hr_pool if q.get('id') not in assessment_data['used_question_ids'] and _question_fingerprint(q) not in previously_used]

            # Select HR questions for this level
            hr_take = min(3, len(available_hr)) if available_hr else 0
            hr_selected = pick_random(available_hr, hr_take) if hr_take > 0 else []
            print(f"Selected {len(hr_selected)} HR questions for {level} level")

            for i, q in enumerate(hr_selected):
                item = copy.deepcopy(q)
                item["skill"] = "hr"
                if "id" not in item:
                    item["id"] = f"hr-{level}-{i+1}"
                assessment_data["hr"][level].append(item)
                assessment_data['used_question_ids'].add(item['id'])

        # VOICE HR QUESTIONS: Add voice HR questions for both technical and non-technical assessments
        if assessment_type in ["soft-skills", "combined"]:
            # Use the same HR pool for voice HR, but mark them as voice type
            hr_pool = hr_questions
            # Filter out already used questions (including regular HR questions)
            used_for_voice = {q['id'] for q in assessment_data['hr'][level]}
            available_for_voice = [q for q in hr_pool if q.get('id') not in assessment_data['used_question_ids'] and q.get('id') not in used_for_voice and _question_fingerprint(q) not in previously_used]

            # Select voice HR questions for this level
            voice_hr_take = min(3, len(available_for_voice)) if available_for_voice else 0
            voice_hr_selected = pick_random(available_for_voice, voice_hr_take) if voice_hr_take > 0 else []
            print(f"Selected {len(voice_hr_selected)} voice HR questions for {level} level")

            for i, q in enumerate(voice_hr_selected):
                item = copy.deepcopy(q)
                item["skill"] = "voice_hr"
                item["type"] = "voice"  # Mark as voice question
                if "id" not in item:
                    item["id"] = f"voice-hr-{level}-{i+1}"
                assessment_data["voice_hr"][level].append(item)
                assessment_data['used_question_ids'].add(item['id'])

    # Persist question use across assessments (90-day reuse cooldown).
    selected_for_history = []
    for section_name in ("general", "coding", "softSkills", "hr", "voice_hr"):
        section = assessment_data.get(section_name) or {}
        for level_questions in section.values():
            selected_for_history.extend(level_questions)
    _record_question_history(user_id, selected_for_history)

    assessments[assessment_id] = assessment_data
    print(f"Assessment created successfully with ID: {assessment_id}")
    print(f"Current assessments in memory: {list(assessments.keys())}")
    return {"assessmentId": assessment_id}, 200


def analyze_code_answer(answer, question, language="python"):
    """Analyze a coding answer (simplified for demo)"""
    if not isinstance(answer, str):
        answer = str(answer or "")

    if "title" in question and "description" in question:
        feedback = f"Good approach to solving the coding challenge in {language.title()}. Consider optimizing for better performance."
        strengths = ["Problem understanding", "Logical approach"]
        answer_lower = answer.lower()

        # Language-specific analysis
        if language == "python":
            if "def " in answer_lower or "def(" in answer_lower:
                strengths.append("Function definition")
            if "import " in answer_lower:
                strengths.append("Import statements")
        elif language in ["java", "cpp", "c"]:
            if "class " in answer_lower:
                strengths.append("Class structure")
            if "public " in answer_lower or "private " in answer_lower:
                strengths.append("Access modifiers")
        elif language == "javascript":
            if "function " in answer_lower or "=>" in answer_lower:
                strengths.append("Function definition")
            if "const " in answer_lower or "let " in answer_lower or "var " in answer_lower:
                strengths.append("Variable declaration")

        if "test" in answer_lower or "case" in answer_lower:
            strengths.append("Test case consideration")
        improvement_areas = ["Code optimization", "Edge case handling"]
        if "time" not in answer_lower and "complexity" not in answer_lower:
            improvement_areas.append("Algorithmic complexity analysis")
    else:
        feedback = f"Good approach to solving the problem in {language.title()}. Consider optimizing for better performance."
        strengths = ["Logical approach", "Clear structure"]
        improvement_areas = ["Code optimization", "Edge case handling"]

    return {
        "score": random.randint(70, 100),
        "feedback": feedback,
        "improvementAreas": improvement_areas,
        "strengths": strengths,
    }


def analyze_soft_skills_answer(answer, question):
    """Analyze a soft skills answer using NLP techniques"""
    import re
    from collections import Counter

    if not isinstance(answer, str):
        answer = str(answer or "")

    # Basic NLP analysis
    words = re.findall(r'\b\w+\b', answer.lower())
    word_count = len(words)

    # Check for common positive indicators
    positive_indicators = ['collaboration', 'team', 'communication', 'problem', 'solution', 'leadership', 'initiative', 'responsible', 'organized', 'creative', 'adaptability', 'flexibility']
    positive_count = sum(1 for word in words if word in positive_indicators)

    # Check for specific examples
    example_indicators = ['example', 'time', 'instance', 'case', 'situation', 'experience']
    example_count = sum(1 for word in words if word in example_indicators)

    # Check for STAR method (Situation, Task, Action, Result)
    star_indicators = ['situation', 'task', 'action', 'result', 'achieved', 'performed', 'managed', 'handled', 'resolved', 'improved']
    star_count = sum(1 for word in words if word in star_indicators)

    # Calculate score based on various factors
    base_score = 60  # Base score
    word_score = min(len(words) * 2, 20)  # Longer answers get more points
    positive_score = min(positive_count * 5, 15)  # Positive indicators
    example_score = min(example_count * 3, 10)  # Examples mentioned
    star_score = min(star_count * 4, 15)  # STAR method usage

    # Calculate total score
    total_score = min(base_score + word_score + positive_score + example_score + star_score, 100)

    # Generate feedback
    feedback_parts = []
    if word_count < 20:
        feedback_parts.append("Your answer is quite brief. Consider providing more detail and specific examples.")
    else:
        feedback_parts.append("Good response with appropriate length.")

    if example_count == 0:
        feedback_parts.append("Try to include specific examples to support your points.")
    else:
        feedback_parts.append("Good use of examples to illustrate your points.")

    if star_count == 0:
        feedback_parts.append("Consider using the STAR method (Situation, Task, Action, Result) to structure your responses.")
    else:
        feedback_parts.append("Effective use of the STAR method to structure your response.")

    feedback = " ".join(feedback_parts)

    # Determine strengths and improvement areas
    strengths = []
    improvement_areas = []

    if word_count >= 30:
        strengths.append("Good length and detail")
    else:
        improvement_areas.append("Provide more detail")

    if example_count > 0:
        strengths.append("Good use of examples")
    else:
        improvement_areas.append("Include specific examples")

    if star_count > 0:
        strengths.append("Good structure")
    else:
        improvement_areas.append("Use STAR method")

    if positive_count > 0:
        strengths.append("Positive indicators")

    return {
        "score": total_score,
        "feedback": feedback,
        "improvementAreas": improvement_areas if improvement_areas else ["Consider adding more specific examples"],
        "strengths": strengths if strengths else ["Good attempt"]
    }


def analyze_hr_answer(answer, question):
    """Analyze HR answer using advanced NLP techniques"""
    import re

    if not isinstance(answer, str):
        answer = str(answer or "")

    # Extract key information
    words = re.findall(r'\b\w+\b', answer.lower())
    word_count = len(words)

    # Check for confidence indicators
    confidence_indicators = ['confident', 'certain', 'sure', 'believe', 'know', 'able', 'capable', 'experience', 'expert', 'able to', 'ready to', 'prepared to', 'comfortable', 'familiar', 'versed', 'skilled', 'proficient']
    confidence_count = sum(1 for word in words if word in confidence_indicators)

    # Check for communication skills indicators
    communication_indicators = ['communicate', 'teamwork', 'collaborate', 'listen', 'understand', 'explain', 'present', 'negotiate', 'interact', 'connect', 'engage', 'articulate', 'express', 'convey', 'persuade', 'influence']
    communication_count = sum(1 for word in words if word in communication_indicators)

    # Check for problem-solving indicators
    problem_solving_indicators = ['solve', 'resolve', 'address', 'handle', 'manage', 'tackle', 'overcome', 'improve', 'solution', 'approach', 'strategy', 'method', 'technique', 'process']
    problem_solving_count = sum(1 for word in words if word in problem_solving_indicators)

    # Check for leadership indicators
    leadership_indicators = ['lead', 'lead', 'manage', 'supervise', 'direct', 'guide', 'mentor', 'inspire', 'motivate', 'delegate', 'coordinate', 'organize', 'initiative', 'initiative']
    leadership_count = sum(1 for word in words if word in leadership_indicators)

    # Check for positive sentiment indicators
    positive_indicators = ['positive', 'excited', 'passionate', 'enthusiastic', 'motivated', 'driven', 'goal-oriented', 'proactive', 'enthusiastic', 'optimistic', 'energetic', 'dedicated', 'committed', 'reliable', 'responsible']
    positive_count = sum(1 for word in words if word in positive_indicators)

    # Check for structured response indicators (STAR method)
    structure_indicators = ['situation', 'task', 'action', 'result', 'first', 'then', 'next', 'finally', 'because', 'therefore', 'consequently', 'specifically', 'for example', 'instance', 'time when', 'experience where']
    structure_count = sum(1 for word in words if word in structure_indicators)

    # Check for specific examples indicators
    example_indicators = ['example', 'time', 'instance', 'case', 'situation', 'experience', 'scenario', 'project', 'role', 'position', 'when', 'during', 'while']
    example_count = sum(1 for word in words if word in example_indicators)

    # Calculate scores
    base_score = 35
    confidence_score = min(confidence_count * 2, 12)
    communication_score = min(communication_count * 2, 12)
    problem_solving_score = min(problem_solving_count * 2, 12)
    leadership_score = min(leadership_count * 2, 12)
    positive_score = min(positive_count * 1.5, 8)
    structure_score = min(structure_count * 2, 12)
    example_score = min(example_count * 2, 8)
    length_score = min(max(0, (word_count - 15) * 0.4), 12)  # Minimum 15 words for meaningful response

    total_score = min(base_score + confidence_score + communication_score + problem_solving_score +
                      leadership_score + positive_score + structure_score + example_score + length_score, 100)

    # Generate feedback
    feedback_parts = []

    if word_count < 20:
        feedback_parts.append("Your answer is quite brief. Provide more detail and specific examples to better showcase your skills.")
    elif word_count > 150:
        feedback_parts.append("Your response is very detailed. Focus on being concise while still providing key information.")
    else:
        feedback_parts.append("Good level of detail in your response.")

    if structure_count > 0:
        feedback_parts.append("Good use of structured response format (like STAR method).")
    else:
        feedback_parts.append("Consider using a structured approach (Situation, Task, Action, Result) to organize your response.")

    if example_count > 0:
        feedback_parts.append("Good use of specific examples to support your points.")
    else:
        feedback_parts.append("Try to include specific examples to support your points.")

    if communication_count > 0:
        feedback_parts.append("Good demonstration of communication skills.")

    if problem_solving_count > 0:
        feedback_parts.append("Good problem-solving examples provided.")

    if confidence_count > 0:
        feedback_parts.append("Good confidence indicators in your response.")

    feedback = " ".join(feedback_parts)

    # Determine strengths and improvement areas
    strengths = []
    improvement_areas = []

    if communication_count > 0:
        strengths.append("Communication skills")
    else:
        improvement_areas.append("Communication examples")

    if problem_solving_count > 0:
        strengths.append("Problem-solving")
    else:
        improvement_areas.append("Problem-solving examples")

    if structure_count > 0:
        strengths.append("Response structure")
    else:
        improvement_areas.append("Response organization")

    if example_count > 0:
        strengths.append("Specific examples")
    else:
        improvement_areas.append("Specific examples")

    if confidence_count > 0:
        strengths.append("Confidence")
    else:
        improvement_areas.append("Confidence indicators")

    if word_count >= 25:
        strengths.append("Good detail")
    else:
        improvement_areas.append("More detail")

    return {
        "score": total_score,
        "feedback": feedback,
        "improvementAreas": improvement_areas if improvement_areas else ["Consider providing more detailed examples with better structure"],
        "strengths": strengths if strengths else ["Good attempt"]
    }


def analyze_voice_hr_answer(answer, question):
    """Analyze voice HR answer using advanced NLP techniques for speech analysis"""
    import re

    # For voice answers, we may receive a dict with audio data
    if isinstance(answer, dict):
        # Extract text if it's a voice response with text transcription
        if 'transcript' in answer:
            text_answer = answer['transcript']
        elif 'text' in answer:
            text_answer = answer['text']
        else:
            text_answer = str(answer)

        # Extract voice-specific metrics if available
        speech_rate = answer.get('speech_rate', None)
        pause_count = answer.get('pause_count', 0)
        clarity_score = answer.get('clarity_score', 0.5)
        confidence_score = answer.get('confidence_score', 0.5)
    else:
        text_answer = str(answer or "")
        speech_rate = None
        pause_count = 0
        clarity_score = 0.5
        confidence_score = 0.5

    # Extract key information
    words = re.findall(r'\b\w+\b', text_answer.lower())
    word_count = len(words)

    # Check for confidence indicators
    confidence_indicators = ['confident', 'certain', 'sure', 'believe', 'know', 'able', 'capable', 'experience', 'expert', 'able to', 'ready to', 'prepared to', 'comfortable', 'familiar', 'versed', 'skilled']
    confidence_count = sum(1 for word in words if word in confidence_indicators)

    # Check for communication skills indicators
    communication_indicators = ['communicate', 'teamwork', 'collaborate', 'listen', 'understand', 'explain', 'present', 'negotiate', 'speak', 'talk', 'express', 'articulate', 'convey', 'interact', 'connect', 'engage']
    communication_count = sum(1 for word in words if word in communication_indicators)

    # Check for fluency indicators
    fluency_indicators = ['well', 'clearly', 'effectively', 'smoothly', 'fluently', 'articulate', 'express', 'convey', 'communicate', 'seamlessly', 'naturally', 'effortlessly']
    fluency_count = sum(1 for word in words if word in fluency_indicators)

    # Check for positive indicators
    positive_indicators = ['positive', 'excited', 'passionate', 'enthusiastic', 'motivated', 'driven', 'goal-oriented', 'proactive', 'optimistic', 'energetic', 'motivated']
    positive_count = sum(1 for word in words if word in positive_indicators)

    # Check for structured response indicators (STAR method)
    structure_indicators = ['situation', 'task', 'action', 'result', 'first', 'then', 'next', 'finally', 'because', 'therefore', 'consequently', 'specifically', 'example', 'when', 'during', 'while', 'after', 'before']
    structure_count = sum(1 for word in words if word in structure_indicators)

    # Check for specific examples indicators
    example_indicators = ['example', 'time', 'instance', 'case', 'situation', 'experience', 'scenario', 'project', 'role', 'position', 'when', 'during', 'while', 'once', 'twice', 'specifically']
    example_count = sum(1 for word in words if word in example_indicators)

    # Calculate scores
    base_score = 25

    # Text-based scores
    confidence_text_score = min(confidence_count * 2, 12)
    communication_text_score = min(communication_count * 2, 12)
    fluency_text_score = min(fluency_count * 2, 12)
    positive_text_score = min(positive_count * 2, 10)
    structure_text_score = min(structure_count * 2, 12)
    example_text_score = min(example_count * 2, 12)
    length_text_score = min(max(0, (word_count - 15) * 0.5), 15)  # Minimum 15 words for meaningful response

    # Voice-based scores (if available)
    clarity_voice_score = min(clarity_score * 10, 10) if clarity_score else 0
    confidence_voice_score = min(confidence_score * 10, 10) if confidence_score else 0

    # Penalty for excessive pauses
    pause_penalty = min(pause_count * 2, 10) if pause_count > 3 else 0

    total_score = min(base_score + confidence_text_score + communication_text_score + fluency_text_score +
                      positive_text_score + structure_text_score + example_text_score + length_text_score +
                      clarity_voice_score + confidence_voice_score - pause_penalty, 100)

    # Ensure score doesn't go below 0
    total_score = max(0, total_score)

    # Generate feedback
    feedback_parts = []

    if word_count < 20:
        feedback_parts.append("Your voice response is quite brief. Try to provide more detail and specific examples.")
    elif word_count > 150:
        feedback_parts.append("Your response is very detailed. Focus on being concise while still providing key information.")
    else:
        feedback_parts.append("Good level of detail in your voice response.")

    if pause_count > 5:
        feedback_parts.append("There were several pauses in your response. Practice speaking more fluidly.")
    elif pause_count > 2:
        feedback_parts.append("A few pauses were detected. Try to speak more continuously.")

    if structure_count > 0:
        feedback_parts.append("Good use of structured response format (like STAR method).")
    else:
        feedback_parts.append("Consider using a structured approach (Situation, Task, Action, Result) to organize your response.")

    if example_count > 0:
        feedback_parts.append("Good use of specific examples to support your points.")
    else:
        feedback_parts.append("Try to include specific examples to support your points.")

    if communication_count > 0:
        feedback_parts.append("Good demonstration of communication skills in your voice response.")

    if fluency_count > 0:
        feedback_parts.append("Good fluency and articulation demonstrated.")

    if positive_count > 0:
        feedback_parts.append("Positive attitude demonstrated in your response.")

    feedback = " ".join(feedback_parts)

    # Determine strengths and improvement areas
    strengths = []
    improvement_areas = []

    if communication_count > 0:
        strengths.append("Communication")
    else:
        improvement_areas.append("Communication clarity")

    if structure_count > 0:
        strengths.append("Structure")
    else:
        improvement_areas.append("Response structure")

    if example_count > 0:
        strengths.append("Specific examples")
    else:
        improvement_areas.append("Specific examples")

    if positive_count > 0:
        strengths.append("Positive attitude")
    else:
        improvement_areas.append("Positive attitude")

    if word_count >= 25:
        strengths.append("Good detail")
    else:
        improvement_areas.append("More detail")

    if pause_count <= 2:
        strengths.append("Good fluency")
    else:
        improvement_areas.append("Speaking fluency")

    return {
        "score": total_score,
        "feedback": feedback,
        "improvementAreas": improvement_areas if improvement_areas else ["Practice speaking more fluently with better structure and specific examples"],
        "strengths": strengths if strengths else ["Good attempt"]
    }


@bp.route("", methods=["POST"])
@bp.route("/", methods=["POST"])
def generate_questions():
    data = request.get_json(force=True, silent=True) or {}
    print(f"Received request to generate questions: {data}")
    result, status = _generate_questions_logic(data)
    print(f"Generate questions result: {result}, status: {status}")
    return jsonify(result), status


@bp.route("/<assessment_id>/<level>", methods=["GET"])
def get_questions_by_level(assessment_id, level):
    print(f"Getting questions for assessment_id: {assessment_id}, level: {level}")
    print(f"Available assessment IDs: {list(assessments.keys())}")

    if level not in ["easy", "medium", "advanced"]:
        print(f"Invalid level: {level}")
        return jsonify({"error": "Invalid level"}), 400

    if assessment_id not in assessments:
        print(f"Assessment ID {assessment_id} not found in assessments")
        return jsonify({"error": "Not found"}), 404

    asmt = assessments[assessment_id]
    print(f"Found assessment: {assessment_id}")

    if asmt["timing"][level]["start"] is None:
        asmt["timing"][level]["start"] = datetime.now().isoformat()

    assessment_type = asmt.get("assessmentType", "combined")
    print(f"Assessment type: {assessment_type}")
    questions_data = {}

    if assessment_type == "technical":
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["coding"] = asmt["coding"].get(level, [])
        print(f"Technical assessment - general questions: {len(questions_data['general'])}, coding questions: {len(questions_data['coding'])}")
    elif assessment_type == "soft-skills":
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["softSkills"] = (asmt.get("softSkills") or {}).get(level, [])
        questions_data["hr"] = asmt["hr"].get(level, [])  # Add HR questions
        questions_data["voice_hr"] = asmt["voice_hr"].get(level, [])  # Add voice HR questions
        print(f"Soft-skills assessment - general questions: {len(questions_data['general'])}, soft skills questions: {len(questions_data['softSkills'])}, HR questions: {len(questions_data['hr'])}, Voice HR questions: {len(questions_data['voice_hr'])}")
    elif assessment_type == "combined":
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["coding"] = asmt["coding"].get(level, [])
        questions_data["softSkills"] = (asmt.get("softSkills") or {}).get(level, [])
        questions_data["hr"] = asmt["hr"].get(level, [])  # Add HR questions
        questions_data["voice_hr"] = asmt["voice_hr"].get(level, [])  # Add voice HR questions
        print(f"Combined assessment - general: {len(questions_data['general'])}, coding: {len(questions_data['coding'])}, softSkills: {len(questions_data.get('softSkills', []))}, HR: {len(questions_data['hr'])}, Voice HR: {len(questions_data['voice_hr'])}")
    else:
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["softSkills"] = (asmt.get("softSkills") or {}).get(level, [])
        questions_data["hr"] = asmt.get("hr", {}).get(level, [])
        questions_data["voice_hr"] = asmt.get("voice_hr", {}).get(level, [])

    data = {
        "assessmentId": assessment_id,
        "level": level,
        "assessmentType": assessment_type,
        "questions": questions_data,
        "timing": asmt["timing"][level],
    }

    print(f"Returning questions data: {data}")
    return jsonify(data)


@bp.route("/<assessment_id>/submit", methods=["POST"])
def submit_answers(assessment_id):
    """Submit answers and get analysis"""
    if assessment_id not in assessments:
        return jsonify({"error": "Assessment not found"}), 404

    data = request.get_json(force=True, silent=True) or {}
    answers = data.get("answers", {})

    asmt = assessments[assessment_id]
    asmt["answers"] = answers

    coding_analysis = {}
    soft_skills_analysis = {}

    # Analyze coding answers (if any)
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("coding", {}).get(level, []):
            qid = question.get("id")
            if qid and qid in answers:
                # Extract language from question or default to python
                language = question.get("language", "python")
                coding_analysis[qid] = analyze_code_answer(answers[qid], question, language)

    # Analyze soft skills answers (if any)
    for level in ["easy", "medium", "advanced"]:
        for question in (asmt.get("softSkills") or {}).get(level, []):
            qid = question.get("id")
            if qid and qid in answers:
                soft_skills_analysis[qid] = analyze_soft_skills_answer(answers[qid], question)

    # Analyze HR questions
    hr_analysis = {}
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("hr", {}).get(level, []):
            qid = question.get("id")
            if qid and qid in answers:
                answer = answers[qid]
                hr_analysis[qid] = analyze_hr_answer(answer, question)
                soft_skills_analysis[qid] = hr_analysis[qid]  # Also store in soft_skills_analysis for consistency

    # Analyze voice HR questions
    voice_hr_analysis = {}
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("voice_hr", {}).get(level, []):
            qid = question.get("id")
            if qid and qid in answers:
                answer = answers[qid]
                voice_hr_analysis[qid] = analyze_voice_hr_answer(answer, question)
                soft_skills_analysis[qid] = voice_hr_analysis[qid]  # Also store in soft_skills_analysis for consistency

    # Analyze general questions (MCQs to coding_analysis; open-ended to soft_skills_analysis)
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("general", {}).get(level, []):
            qid = question.get("id")
            if not qid or qid not in answers:
                continue
            answer = answers[qid]
            if "options" in question:
                is_correct = answer == question.get("correct_answer")
                score = 100 if is_correct else 0
                feedback = "Correct answer!" if is_correct else "Incorrect. Review this concept."
                coding_analysis[qid] = {
                    "score": score,
                    "feedback": feedback,
                    "improvementAreas": [] if is_correct else ["Review this concept"],
                    "strengths": ["Correct answer"] if is_correct else [],
                }
            else:
                soft_skills_analysis[qid] = analyze_soft_skills_answer(answer, question)

    asmt["codingAnalysis"] = coding_analysis
    asmt["softSkillsAnalysis"] = soft_skills_analysis
    asmt["hrAnalysis"] = hr_analysis
    asmt["voiceHrAnalysis"] = voice_hr_analysis

    total_coding_score = sum([analysis.get("score", 0) for analysis in coding_analysis.values()])
    total_soft_skills_score = sum([analysis.get("score", 0) for analysis in soft_skills_analysis.values()])
    total_hr_score = sum([analysis.get("score", 0) for analysis in hr_analysis.values()])
    total_voice_hr_score = sum([analysis.get("score", 0) for analysis in voice_hr_analysis.values()])

    coding_count = len(coding_analysis)
    soft_skills_count = len(soft_skills_analysis)
    hr_count = len(hr_analysis)
    voice_hr_count = len(voice_hr_analysis)

    overall_coding_score = total_coding_score / coding_count if coding_count > 0 else 0
    overall_soft_skills_score = total_soft_skills_score / soft_skills_count if soft_skills_count > 0 else 0
    overall_hr_score = total_hr_score / hr_count if hr_count > 0 else 0
    overall_voice_hr_score = total_voice_hr_score / voice_hr_count if voice_hr_count > 0 else 0

    asmt["results"] = {
        "overallCodingScore": overall_coding_score,
        "overallSoftSkillsScore": overall_soft_skills_score,
        "overallHrScore": overall_hr_score,
        "overallVoiceHrScore": overall_voice_hr_score,
        "codingAnalysis": coding_analysis,
        "softSkillsAnalysis": soft_skills_analysis,
        "hrAnalysis": hr_analysis,
        "voiceHrAnalysis": voice_hr_analysis
    }

    return jsonify({"message": "Assessment submitted successfully", "assessmentId": assessment_id})


@bp.route("/<assessment_id>", methods=["GET"])
def get_assessment_questions(assessment_id):
    """Get assessment questions by assessment ID"""
    print(f"Getting assessment questions for ID: {assessment_id}")
    print(f"Available assessment IDs: {list(assessments.keys())}")

    if assessment_id not in assessments:
        print(f"Assessment ID {assessment_id} not found")
        return jsonify({"error": "Assessment not found"}), 404

    asmt = assessments[assessment_id]
    assessment_type = asmt.get("assessmentType", "combined")

    # Return all questions for the assessment
    questions_data = {
        "assessmentId": assessment_id,
        "assessmentType": assessment_type,
        "jobRole": asmt.get("jobRole"),
        "general": asmt.get("general", {}),
        "coding": asmt.get("coding", {}),
        "softSkills": asmt.get("softSkills", {}),
    }
    if assessment_type != "technical":
        questions_data["hr"] = asmt.get("hr", {})
        questions_data["voice_hr"] = asmt.get("voice_hr", {})

    print(f"Returning assessment questions: {assessment_id}")
    return jsonify(questions_data)


@bp.route("/<assessment_id>/results", methods=["GET"])
def get_results(assessment_id):
    """Get assessment results"""
    if assessment_id not in assessments:
        return jsonify({"error": "Assessment not found"}), 404

    asmt = assessments[assessment_id]

        # Collect all questions while preserving their difficulty levels
    all_questions = []

    for level in ["easy", "medium", "advanced"]:
        general_questions = asmt.get("general", {}).get(level, [])
        all_questions.extend([
            {**q, "level": level} for q in general_questions
        ])

        coding_questions = asmt.get("coding", {}).get(level, [])
        all_questions.extend([
            {**q, "level": level} for q in coding_questions
        ])

        soft_skills_questions = (asmt.get("softSkills") or {}).get(level, [])
        all_questions.extend([
            {**q, "level": level} for q in soft_skills_questions
        ])

        if asmt.get("assessmentType") != "technical":
            hr_questions = asmt.get("hr", {}).get(level, [])
            all_questions.extend([
                {**q, "level": level} for q in hr_questions
            ])

            voice_hr_questions = asmt.get("voice_hr", {}).get(level, [])
            all_questions.extend([
                {**q, "level": level} for q in voice_hr_questions
            ])

    # Count answered questions
    answered_questions = 0
    correct_answers = 0

    # Get answers
    answers = asmt.get("answers", {})

    # Process each question to determine if it was answered and if it was correct
    for question in all_questions:
        qid = question.get("id")
        if qid and qid in answers:
            answered_questions += 1
            # For MCQ questions, check if answer is correct
            if "options" in question and "correct_answer" in question:
                if answers[qid] == question["correct_answer"]:
                    correct_answers += 1
            # For HR and voice HR questions, score is determined by analysis
            elif question.get("skill") in ["hr", "voice_hr"]:
                # For HR and voice HR questions, we don't automatically mark as correct/incorrect
                # The analysis will determine the score later
                pass
            # For coding and soft skills questions, we don't automatically mark them as correct
            # The analysis will determine that later

    # Calculate overall score
    total_questions = len(all_questions)
    overall_score = 0
    if total_questions > 0:
        overall_score = int((correct_answers / total_questions) * 100)

    # Prepare sections data
    sections = {}
    for level in ["easy", "medium", "advanced"]:
        level_questions = [q for q in all_questions if q.get("level") == level]
        level_total = len(level_questions)
        level_correct = 0
        level_answered = 0

        for q in level_questions:
            qid = q.get("id")
            if qid and qid in answers:
                level_answered += 1
                if "options" in q and "correct_answer" in q:
                    if answers[qid] == q["correct_answer"]:
                        level_correct += 1

        accuracy = 0
        if level_total > 0:
            accuracy = int((level_correct / level_total) * 100)

        sections[level] = {
            "accuracy": accuracy,
            "correct": level_correct,
            "total": level_total,
            "answered": level_answered
        }

    # Prepare analysis data for technical track
    technical_analysis = {
        "strengths": [],
        "weaknesses": [],
        "projects": [],
        "roadmap": [],
        "resources": []
    }

    # Prepare analysis data for non-technical track
    non_technical_analysis = {
        "strengths": [],
        "weaknesses": [],
        "projects": [],
        "roadmap": [],
        "resources": []
    }

        # Populate technical analysis using coding questions only
    coding_analysis = asmt.get("results", {}).get("codingAnalysis", {})

    coding_question_ids = {
        q.get("id")
        for level in ["easy", "medium", "advanced"]
        for q in asmt.get("coding", {}).get(level, [])
        if q.get("id")
    }

    if coding_analysis and coding_question_ids:
        for question_id, analysis in coding_analysis.items():

            # Ignore MCQ analysis stored in codingAnalysis
            if question_id not in coding_question_ids:
                continue

            strengths = analysis.get("strengths", [])
            weaknesses = analysis.get("improvementAreas", [])

            technical_analysis["strengths"].extend(strengths)
            technical_analysis["weaknesses"].extend(weaknesses)

            if any(skill in str(strengths).lower()
                   for skill in ["python", "data", "algorithm"]):
                technical_analysis["projects"].append(
                    "Data Visualization Dashboard"
                )

            if any(skill in str(strengths).lower()
                   for skill in ["web", "frontend", "react"]):
                technical_analysis["projects"].append(
                    "Portfolio Website"
                )

            if any(skill in str(strengths).lower()
                   for skill in ["backend", "api", "server"]):
                technical_analysis["projects"].append(
                    "Task Management App"
                )

        # Remove duplicate recommendations
        technical_analysis["strengths"] = list(
            dict.fromkeys(technical_analysis["strengths"])
        )
        technical_analysis["weaknesses"] = list(
            dict.fromkeys(technical_analysis["weaknesses"])
        )
        technical_analysis["projects"] = list(
            dict.fromkeys(technical_analysis["projects"])
        )

        if coding_question_ids:
            technical_analysis["roadmap"] = [
                "Week 1-2: Review core programming concepts",
                "Week 3-4: Practice data structures and algorithms",
                "Week 5-6: Build a small project",
                "Week 7-8: Learn system design basics",
                "Week 9-10: Practice coding interviews",
                "Week 11-12: Advanced topics and specialization"
            ]

            technical_analysis["resources"] = [
                "Coursera",
                "Udemy",
                "freeCodeCamp",
                "LeetCode",
                "HackerRank"
            ]
    # Populate non-technical analysis if soft skills analysis exists
    soft_skills_analysis = asmt.get("results", {}).get("softSkillsAnalysis", {})
    if soft_skills_analysis:
        # Extract strengths and weaknesses from soft skills analysis
        for question_id, analysis in soft_skills_analysis.items():
            score = analysis.get("score", 0)
            strengths = analysis.get("strengths", [])
            weaknesses = analysis.get("improvementAreas", [])

            non_technical_analysis["strengths"].extend(strengths)
            non_technical_analysis["weaknesses"].extend(weaknesses)

            # Add sample projects based on skills
            if any(skill in str(strengths).lower() for skill in ["team", "collaboration"]):
                non_technical_analysis["projects"].append("Team Collaboration Case Study")
            if any(skill in str(strengths).lower() for skill in ["problem", "solution"]):
                non_technical_analysis["projects"].append("Problem-Solving Workshop")
            if any(skill in str(strengths).lower() for skill in ["mentor", "guide"]):
                non_technical_analysis["projects"].append("Mentorship Program")

        # Add sample roadmap and resources
        non_technical_analysis["roadmap"] = [
            "Week 1-2: Communication skills development",
            "Week 3-4: Leadership and team management",
            "Week 5-6: Conflict resolution techniques",
            "Week 7-8: Presentation and public speaking",
            "Week 9-10: Strategic thinking and planning",
            "Week 11-12: Emotional intelligence and networking"
        ]

        non_technical_analysis["resources"] = [
            "Leadership courses",
            "Communication workshops",
            "Management training",
            "Team Collaboration resources"
        ]
    else:
        # Fallback for non-technical assessments when no answers yet
        if answered_questions == 0:
            non_technical_analysis["strengths"] = []
            non_technical_analysis["weaknesses"] = []
            non_technical_analysis["projects"] = []
            non_technical_analysis["roadmap"] = []
            non_technical_analysis["resources"] = []
        else:
            # Default values when there are answers but no analysis yet
            non_technical_analysis["strengths"] = ["Communication", "Teamwork", "Problem Solving"]
            non_technical_analysis["weaknesses"] = ["Time Management", "Decision Making"]
            non_technical_analysis["projects"] = ["Leadership Workshop", "Team Collaboration Project"]
            non_technical_analysis["roadmap"] = [
                "Week 1-2: Communication skills development",
                "Week 3-4: Leadership and team management",
                "Week 5-6: Conflict resolution techniques"
            ]
            non_technical_analysis["resources"] = [
                "Leadership courses",
                "Communication workshops",
                "Management training"
            ]

    # Get analysis from assessment results
    results_data = asmt.get("results", {})
    coding_analysis = results_data.get("codingAnalysis", {})
    soft_skills_analysis = results_data.get("softSkillsAnalysis", {})
    hr_analysis = results_data.get("hrAnalysis", {})
    voice_hr_analysis = results_data.get("voiceHrAnalysis", {})

    # Get career recommendations
    try:
        from .recommendation_api import generate_career_recommendations
        # Generate career recommendations directly
        career_data = generate_career_recommendations(asmt)
    except Exception as e:
        print(f"Error getting career recommendations: {e}")
        career_data = {"recommendedRoles": [], "eligibilityReason": ""}

    # Create detailed question data with user answers and correctness
    questions_with_answers = []
    for question in all_questions:
        qid = question.get("id")
        user_answer = answers.get(qid) if qid in answers else None
        is_correct = False
        is_answered = qid in answers  # Explicitly track if question was answered/attended

        # Determine if the answer is correct
        if qid and is_answered:  # Only check correctness if answered
            if "options" in question and "correct_answer" in question:
                is_correct = answers[qid] == question["correct_answer"]
            # For HR questions, correctness is determined by hr_analysis
            elif question.get("skill") == "hr" and qid in hr_analysis:
                is_correct = hr_analysis[qid].get("score", 0) >= 70
            # For voice HR questions, correctness is determined by voice_hr_analysis
            elif question.get("skill") == "voice_hr" and qid in voice_hr_analysis:
                is_correct = voice_hr_analysis[qid].get("score", 0) >= 70
            # For soft skills questions, correctness is determined by soft_skills_analysis
            elif qid in soft_skills_analysis:
                is_correct = soft_skills_analysis[qid].get("score", 0) >= 70
            # For coding questions, correctness is determined by coding_analysis
            elif qid in coding_analysis:
                is_correct = coding_analysis[qid].get("score", 0) >= 70

        # Get the appropriate analysis for this question
        analysis = None
        if qid in coding_analysis:
            analysis = coding_analysis[qid]
        elif qid in soft_skills_analysis:
            analysis = soft_skills_analysis[qid]
        elif qid in hr_analysis:
            analysis = hr_analysis[qid]
        elif qid in voice_hr_analysis:
            analysis = voice_hr_analysis[qid]

        question_data = {
            "id": qid,
            "question": question.get("question") or question.get("description") or question.get("title", ""),
            "level": question.get("level", "medium"),
            "skill": question.get("skill", "general"),
            "userAnswer": user_answer,
            "isCorrect": is_correct,
            "isAnswered": is_answered,  # Explicit field to indicate if question was attended
            "analysis": analysis
        }
        questions_with_answers.append(question_data)

    # Sort questions to ensure consistent ordering
    questions_with_answers.sort(key=lambda x: (x['level'], x['skill'], x['id']))

    results = {
        "assessmentId": assessment_id,
        "jobRole": asmt.get("jobRole"),
        "assessmentType": asmt.get("assessmentType"),
        "track": asmt.get("track", "both"),
        "overallScore": overall_score,
        "totalQuestions": total_questions,
        "answeredQuestions": answered_questions,
        "correctAnswers": correct_answers,
        "questions": questions_with_answers,
        "sections": sections,
        "analysis": {
            "technical": technical_analysis,
            "nonTechnical": non_technical_analysis
        },
        "career": career_data
    }

    return jsonify(results)
