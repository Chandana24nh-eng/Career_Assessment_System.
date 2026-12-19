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

# In-memory cache backed by SQLite so assessments survive server reloads
assessments = {}
_ASSESSMENT_DB = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "instance",
    "career_assessment.sqlite3",
)
print("Initialized assessments dictionary")


def _assessment_conn():
    os.makedirs(os.path.dirname(_ASSESSMENT_DB), exist_ok=True)
    conn = sqlite3.connect(_ASSESSMENT_DB, timeout=10)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS assessments (
            assessment_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            data_json TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    return conn


def save_assessment_record(assessment_id, assessment_data):
    assessments[assessment_id] = assessment_data
    serializable = copy.deepcopy(assessment_data)
    if isinstance(serializable.get("used_question_ids"), set):
        serializable["used_question_ids"] = list(serializable["used_question_ids"])
    try:
        with _assessment_conn() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO assessments (assessment_id, user_id, data_json, updated_at) VALUES (?, ?, ?, ?)",
                (
                    assessment_id,
                    str(assessment_data.get("userId", "anonymous")),
                    json.dumps(serializable, ensure_ascii=False),
                    datetime.utcnow().isoformat(),
                ),
            )
    except Exception as e:
        print(f"Warning: could not persist assessment {assessment_id} to SQLite: {e}")


def get_assessment_record(assessment_id):
    if assessment_id in assessments:
        return assessments[assessment_id]
    try:
        with _assessment_conn() as conn:
            row = conn.execute(
                "SELECT data_json FROM assessments WHERE assessment_id = ?",
                (assessment_id,),
            ).fetchone()
            if row:
                loaded = json.loads(row[0])
                if isinstance(loaded.get("used_question_ids"), list):
                    loaded["used_question_ids"] = set(loaded["used_question_ids"])
                assessments[assessment_id] = loaded
                return loaded
    except Exception as e:
        print(f"Warning: could not load assessment {assessment_id} from SQLite: {e}")
    return None


# Supported coding skills & domain mappings to coding task banks
CODING_SKILLS_LIST = [
    "python", "java", "javascript", "c", "c++", "csharp", "sql", "typescript",
    "golang", "kotlin", "swift", "scala", "nodejs", "react", "html", "css",
    "algorithms", "data_structures", "pandas", "rust", "php", "ruby"
]

SKILL_TO_CODING_BANK = {
    "python": ("python", "python"),
    "java": ("java", "java"),
    "javascript": ("javascript", "javascript"),
    "c": ("c", "c"),
    "c++": ("c++", "cpp"),
    "cpp": ("c++", "cpp"),
    "csharp": ("csharp", "csharp"),
    "c#": ("csharp", "csharp"),
    "sql": ("sql", "sql"),
    "database_design": ("sql", "sql"),
    "database_management": ("sql", "sql"),
    "database_administration": ("sql", "sql"),
    "stored_procedures": ("sql", "sql"),
    "power_bi": ("sql", "sql"),
    "tableau": ("sql", "sql"),
    "typescript": ("typescript", "javascript"),
    "golang": ("golang", "golang"),
    "go": ("golang", "golang"),
    "kotlin": ("kotlin", "kotlin"),
    "android_sdk": ("kotlin", "kotlin"),
    "swift": ("swift", "swift"),
    "ios_sdk": ("swift", "swift"),
    "scala": ("scala", "scala"),
    "spark": ("scala", "scala"),
    "nodejs": ("nodejs", "javascript"),
    "restful_apis": ("nodejs", "javascript"),
    "api_design": ("nodejs", "javascript"),
    "graphql": ("nodejs", "javascript"),
    "react": ("react", "javascript"),
    "react_native": ("react", "javascript"),
    "angular": ("typescript", "javascript"),
    "ui_frameworks": ("react", "javascript"),
    "html": ("html", "javascript"),
    "css": ("css", "javascript"),
    "responsive_design": ("css", "javascript"),
    "web_performance": ("javascript", "javascript"),
    "accessibility": ("html", "javascript"),
    "algorithms": ("algorithms", "python"),
    "data_structures": ("data_structures", "python"),
    "programming_fundamentals": ("python", "python"),
    "object_oriented_programming": ("java", "java"),
    "pandas": ("pandas", "python"),
    "data_analysis": ("pandas", "python"),
    "data_cleaning": ("pandas", "python"),
    "data_science": ("pandas", "python"),
    "machine_learning": ("python", "python"),
    "deep_learning": ("python", "python"),
    "tensorflow": ("python", "python"),
    "nlp": ("python", "python"),
    "computer_vision": ("python", "python"),
    "opencv": ("python", "python"),
    "statistics": ("python", "python"),
    "etl": ("python", "python"),
    "embedded_systems": ("c", "c"),
    "microcontrollers": ("c", "c"),
    "rtos": ("c", "c"),
    "operating_systems": ("c", "c"),
    "unity": ("csharp", "csharp"),
    "unreal_engine": ("c++", "cpp"),
}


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
                 os.path.join(skill_dir, f"{skill_formatted}_advanced.json"),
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
    """Load coding tasks for a technical skill, falling back to its mapped domain bank or general_technical."""
    try:
        base_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..")
        )
        coding_tasks_dir = os.path.join(base_dir, "data", "coding_tasks")

        skill_norm = str(skill_name).strip().lower().replace(" ", "_")
        mapped_bank, mapped_lang = SKILL_TO_CODING_BANK.get(skill_norm, (skill_norm, "python"))

        candidates = [
            os.path.join(coding_tasks_dir, f"{skill_norm}.json"),
            os.path.join(coding_tasks_dir, f"{mapped_bank}.json"),
            os.path.join(coding_tasks_dir, "general_technical.json"),
        ]
        file_path = next((p for p in candidates if os.path.isfile(p)), None)
        if not file_path:
            return []

        data = load_json_file(file_path)
        tasks = data.get("tasks", []) if isinstance(data, dict) else []
        cleaned_tasks = []
        for task in tasks:
            if not isinstance(task, dict):
                continue
            t = copy.deepcopy(task)
            t.setdefault("language", mapped_lang)
            t["codingSkill"] = skill_name
            if "options" in t:
                seen = set()
                unique_options = []
                for option in t["options"]:
                    if option not in seen:
                        seen.add(option)
                        unique_options.append(option)
                t["options"] = unique_options
                if t.get("correct_answer") not in t["options"] and t["options"]:
                    t["correct_answer"] = t["options"][0]
            cleaned_tasks.append(t)

        return cleaned_tasks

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
    """Return valid MCQ questions with real options (no placeholders)."""
    valid = []
    for q in questions:
        if not isinstance(q, dict):
            continue
        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) < 2:
            continue
        if any(str(o).strip().lower().startswith(("option a", "option b", "option c", "option d")) for o in opts):
            continue
        if "Question #" in str(q.get("question", "")):
            continue
        valid.append(q)
    return valid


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

    # Parse job_role if a JSON object string was passed
    if isinstance(job_role, str) and job_role.strip().startswith("{"):
        try:
            parsed_jr = json.loads(job_role)
            if isinstance(parsed_jr, dict):
                job_role = parsed_jr.get("job_role_name") or parsed_jr.get("name") or job_role
        except Exception:
            pass

    assessment_id = f"assessment_{uuid.uuid4()}"
    print(f"Generated assessment ID: {assessment_id}")

    # Authoritative track resolution
    norm_track = str(track or "").strip().lower().replace("-", "").replace("_", "")
    if assessment_type == "technical" or norm_track == "technical":
        assessment_type = "technical"
        track = "technical"
    elif assessment_type in ("soft-skills", "nontechnical") or norm_track == "nontechnical":
        assessment_type = "soft-skills"
        track = "nonTechnical"
    else:
        track = "both"

    # For technical assessments, EVERY selected technical skill can source coding tasks (via mapped bank or fallback)
    coding_selected = [str(s).strip().lower().replace(" ", "_") for s in selected_skills] if assessment_type in ("technical", "combined") else []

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
        "track": track,
        "general": {"easy": [], "medium": [], "advanced": []},
        "coding": {"easy": [], "medium": [], "advanced": []},
        "softSkills": {"easy": [], "medium": [], "advanced": []} if need_soft else None,
        "hr": {"easy": [], "medium": [], "advanced": []},
        "voice_hr": {"easy": [], "medium": [], "advanced": []},
        "timing": {
            "easy": {"start": None, "end": None, "duration": 0},
            "medium": {"start": None, "end": None, "duration": 0},
            "advanced": {"start": None, "end": None, "duration": 0},
        },
        "answers": {},
        "codingAnalysis": {},
        "softSkillsAnalysis": {},
        "used_question_ids": set(),
    }

    # Load skill-specific questions strictly from the matching track folder
    skill_specific_questions = {}
    for skill in selected_skills:
        skill_questions = load_questions_for_skill(skill, track)
        skill_specific_questions[skill] = skill_questions
        print(f"Loaded {len(skill_questions.get('easy', [])) + len(skill_questions.get('medium', [])) + len(skill_questions.get('advanced', []))} questions for skill: {skill}")

    # 1) GENERAL QUESTIONS
    general_questions = load_general_questions()

    # 2) CODING POOL (build full pool across ALL selected technical skills so every level has coding tasks)
    all_coding_questions = {"easy": [], "medium": [], "advanced": []}
    if assessment_type in ["technical", "combined"]:
        seen_task_titles = set()
        for skill in coding_selected:
            tasks = load_coding_tasks(skill)
            categorized_tasks = categorize_tasks_by_difficulty(tasks)
            for lvl in ["easy", "medium", "advanced"]:
                for t in categorized_tasks.get(lvl, []):
                    title_fp = str(t.get("title") or t.get("question") or "").strip().lower()
                    if title_fp and title_fp not in seen_task_titles:
                        seen_task_titles.add(title_fp)
                        all_coding_questions[lvl].append(t)

        # Ensure every difficulty level has coding tasks (fallback to general_technical if any level is thin)
        for lvl in ["easy", "medium", "advanced"]:
            if len(all_coding_questions[lvl]) < 3:
                fallback_tasks = categorize_tasks_by_difficulty(load_coding_tasks("general_technical")).get(lvl, [])
                for t in fallback_tasks:
                    title_fp = str(t.get("title") or t.get("question") or "").strip().lower()
                    if title_fp and title_fp not in seen_task_titles:
                        seen_task_titles.add(title_fp)
                        all_coding_questions[lvl].append(t)

    # 3) SOFT SKILLS POOL - only for non-technical or combined
    soft_data = load_soft_skills_questions(job_role) if need_soft else {"easy": [], "medium": [], "advanced": []}

    # 4) HR QUESTIONS POOL - only for non-technical or combined
    hr_questions = load_hr_questions() if assessment_type in ["soft-skills", "combined"] else []

    # ===== FINAL QUESTION ASSEMBLY PER LEVEL ===== #
    for level in ["easy", "medium", "advanced"]:
        # SELECT QUESTIONS FROM SKILL-SPECIFIC DATA FIRST (only valid MCQs, balanced across selected skills)
        per_skill_lists = []
        for skill in selected_skills:
            raw_skill_qs = skill_specific_questions.get(skill, {}).get(level, [])
            valid_skill_qs = filter_questions_by_type(raw_skill_qs, level)
            tagged = []
            for q in valid_skill_qs:
                q_copy = copy.deepcopy(q)
                q_copy["skill"] = skill
                q_copy["track"] = "technical" if track == "technical" else "non-technical"
                tagged.append(q_copy)
            random.shuffle(tagged)
            per_skill_lists.append(tagged)

        # Interleave across selected skills so every selected skill gets fair representation
        skill_questions_pool = []
        max_len = max((len(lst) for lst in per_skill_lists), default=0)
        for idx in range(max_len):
            for lst in per_skill_lists:
                if idx < len(lst):
                    skill_questions_pool.append(lst[idx])

        # GENERAL: strict track filtering (no 'both' leakage)
        general_pool = filter_questions_by_type(general_questions.get(level, []), level)
        selected_track = str(track).strip().lower().replace("-", "").replace("_", "")
        if selected_track == "technical":
            general_pool = [
                q for q in general_pool
                if str(q.get("track", "")).strip().lower().replace("-", "").replace("_", "") == "technical"
            ]
        elif selected_track == "nontechnical":
            general_pool = [
                q for q in general_pool
                if str(q.get("track", "")).strip().lower().replace("-", "").replace("_", "") == "nontechnical"
            ]

        # Prioritize skill-specific questions first; supplement with track-filtered general pool only if needed
        target_mcq_count = 10
        fresh_skill = [
            q for q in skill_questions_pool
            if q.get("id") not in assessment_data["used_question_ids"]
            and _question_fingerprint(q) not in previously_used
        ]
        fresh_general = [
            q for q in general_pool
            if q.get("id") not in assessment_data["used_question_ids"]
            and _question_fingerprint(q) not in previously_used
        ]

        chosen_mcqs = []
        chosen_fps = set()

        def _append_unique(source_list, limit):
            for q in source_list:
                if len(chosen_mcqs) >= limit:
                    break
                fp = _question_fingerprint(q)
                if fp and fp not in chosen_fps:
                    chosen_fps.add(fp)
                    chosen_mcqs.append(q)

        _append_unique(fresh_skill, target_mcq_count)
        if len(chosen_mcqs) < target_mcq_count:
            # Allow reusable skill questions before falling back to general pool
            reusable_skill = [q for q in skill_questions_pool if q.get("id") not in assessment_data["used_question_ids"]]
            _append_unique(reusable_skill, target_mcq_count)
        if len(chosen_mcqs) < target_mcq_count:
            _append_unique(fresh_general, target_mcq_count)
        if len(chosen_mcqs) < target_mcq_count:
            reusable_general = [q for q in general_pool if q.get("id") not in assessment_data["used_question_ids"]]
            _append_unique(reusable_general, target_mcq_count)

        # Optional Groq boost only if still short
        if len(chosen_mcqs) < 6:
            groq_questions = _generate_groq_questions(
                user_id, job_role, selected_skills, level, track, 6 - len(chosen_mcqs), chosen_mcqs
            )
            _append_unique(groq_questions, 6)

        print(f"Selected {len(chosen_mcqs)} MCQs for {level} level (track={track})")
        for i, q in enumerate(chosen_mcqs):
            item = copy.deepcopy(q)
            if "id" not in item:
                item["id"] = f"general-{level}-{i+1}"
            item["type"] = "mcq"
            item["difficulty"] = level
            item["level"] = level
            item["track"] = "technical" if track == "technical" else "non-technical"
            assessment_data["general"][level].append(item)
            assessment_data["used_question_ids"].add(item["id"])

        # CODING: Always include 3 coding tasks per difficulty level for technical/combined assessments
        if assessment_type in ["technical", "combined"]:
            coding_pool = all_coding_questions.get(level, [])
            available_coding = [
                q for q in coding_pool
                if q.get("id") not in assessment_data["used_question_ids"]
                and _question_fingerprint(q) not in previously_used
            ]
            if len(available_coding) < 3:
                available_coding = [
                    q for q in coding_pool
                    if q.get("id") not in assessment_data["used_question_ids"]
                ]

            c_take = min(3, len(available_coding))
            coding_selected_tasks = pick_random(available_coding, c_take) if c_take > 0 else []
            print(f"Selected {len(coding_selected_tasks)} coding questions for {level} level")

            for i, q in enumerate(coding_selected_tasks):
                item = copy.deepcopy(q)
                source_skill = item.get("codingSkill") or (selected_skills[0] if selected_skills else "python")
                item["codingSkill"] = source_skill
                item["skill"] = "coding"
                item["type"] = "coding"
                item["track"] = "technical"
                if "language" not in item or not item["language"]:
                    _, mapped_lang = SKILL_TO_CODING_BANK.get(str(source_skill).lower().replace(" ", "_"), ("python", "python"))
                    item["language"] = mapped_lang
                if "question" not in item and "title" in item:
                    item["question"] = item["title"]
                item.setdefault("inputFormat", "Standard input format")
                item.setdefault("outputFormat", "Standard output format")
                item.setdefault("constraints", "Time limit: 1s, Memory limit: 256MB")
                item.setdefault("sampleInput", "Sample input")
                item.setdefault("sampleOutput", "Sample output")
                item.setdefault("expectedInputOutput", "Provide a clean, well-structured solution.")
                item.setdefault("testCases", {"visible": [], "hidden": []})
                item["difficulty"] = level
                item["level"] = level
                if "id" not in item:
                    item["id"] = f"coding-{level}-{i+1}"
                else:
                    # Ensure unique id per level/assessment even if reused from fallback
                    if item["id"] in assessment_data["used_question_ids"]:
                        item["id"] = f"{item['id']}-{level}-{i+1}"
                assessment_data["coding"][level].append(item)
                assessment_data["used_question_ids"].add(item["id"])

        # SOFT SKILLS: strictly for non-technical or combined assessments
        if assessment_type in ["soft-skills", "combined"]:
            soft_pool = soft_data.get(level, [])
            available_soft = [q for q in soft_pool if q.get('id') not in assessment_data['used_question_ids'] and _question_fingerprint(q) not in previously_used]
            soft_selected_pool = [q for q in available_soft if "options" not in q]

            if len(soft_selected_pool) < 2:
                mcq_questions = [q for q in available_soft if "options" in q]
                for q in mcq_questions:
                    converted_q = copy.deepcopy(q)
                    converted_q.pop("options", None)
                    converted_q.pop("correct_answer", None)
                    converted_q['id'] = converted_q.get('id', f"converted-soft-{level}-{len(soft_selected_pool)+1}")
                    soft_selected_pool.append(converted_q)

            s_take = min(2, len(soft_selected_pool)) if soft_selected_pool else 0
            soft_selected = pick_random(soft_selected_pool, s_take) if s_take > 0 else []
            if assessment_data["softSkills"] is None:
                assessment_data["softSkills"] = {"easy": [], "medium": [], "advanced": []}

            for i, q in enumerate(soft_selected):
                item = copy.deepcopy(q)
                item["skill"] = "soft-skills"
                item["type"] = "open"
                item["track"] = "non-technical"
                if "id" not in item:
                    item["id"] = f"soft-{level}-{i+1}"
                assessment_data["softSkills"][level].append(item)
                assessment_data["used_question_ids"].add(item["id"])

            # HR QUESTIONS
            available_hr = [q for q in hr_questions if q.get('id') not in assessment_data['used_question_ids'] and _question_fingerprint(q) not in previously_used]
            if not available_hr:
                available_hr = [q for q in hr_questions if q.get('id') not in assessment_data['used_question_ids']]
            hr_take = min(2, len(available_hr)) if available_hr else 0
            hr_selected = pick_random(available_hr, hr_take) if hr_take > 0 else []
            for i, q in enumerate(hr_selected):
                item = copy.deepcopy(q)
                item["skill"] = "hr"
                item["type"] = "hr"
                item["track"] = "non-technical"
                if "id" not in item:
                    item["id"] = f"hr-{level}-{i+1}"
                assessment_data["hr"][level].append(item)
                assessment_data["used_question_ids"].add(item["id"])

            # VOICE HR QUESTIONS
            used_for_voice = {q['id'] for q in assessment_data['hr'][level]}
            available_for_voice = [q for q in hr_questions if q.get('id') not in assessment_data['used_question_ids'] and q.get('id') not in used_for_voice]
            voice_hr_take = min(2, len(available_for_voice)) if available_for_voice else 0
            voice_hr_selected = pick_random(available_for_voice, voice_hr_take) if voice_hr_take > 0 else []
            for i, q in enumerate(voice_hr_selected):
                item = copy.deepcopy(q)
                item["skill"] = "voice_hr"
                item["type"] = "voice"
                item["track"] = "non-technical"
                if "id" not in item:
                    item["id"] = f"voice-hr-{level}-{i+1}"
                assessment_data["voice_hr"][level].append(item)
                assessment_data["used_question_ids"].add(item["id"])

    selected_for_history = []
    for section_name in ("general", "coding", "softSkills", "hr", "voice_hr"):
        section = assessment_data.get(section_name) or {}
        for level_questions in section.values():
            selected_for_history.extend(level_questions)
    _record_question_history(user_id, selected_for_history)

    save_assessment_record(assessment_id, assessment_data)
    print(f"Assessment created successfully with ID: {assessment_id}")
    return {"assessmentId": assessment_id}, 200


def analyze_code_answer(answer, question, language="python"):
    """Analyze a coding answer deterministically based on structure, test cases, and logic."""
    if not isinstance(answer, str):
        answer = str(answer or "")
    stripped = answer.strip()
    template = str(question.get("template", "")).strip()

    if not stripped or stripped == template:
        return {
            "score": 15,
            "feedback": "No custom solution code was written beyond the starter template.",
            "improvementAreas": ["Implement the problem logic", "Handle sample and edge test cases"],
            "strengths": [],
        }

    # Try running test cases via code_runner_service for runnable languages
    test_cases = question.get("testCases")
    if test_cases and language in ("python", "javascript"):
        try:
            from services.code_runner_service import code_runner_service
            run_res = code_runner_service.run_code(stripped, language, test_cases)
            tr = run_res.get("test_results")
            if tr and tr.get("total_tests", 0) > 0:
                passed = tr["passed_tests"]
                total = tr["total_tests"]
                pct = int(round((passed / total) * 100))
                if pct == 100:
                    return {
                        "score": 100,
                        "feedback": f"All {total}/{total} test cases passed in {language.title()}!",
                        "improvementAreas": [],
                        "strengths": ["Passes all test cases", "Correct logic & I/O handling"],
                    }
                elif pct > 0:
                    return {
                        "score": max(40, pct),
                        "feedback": f"Passed {passed}/{total} test cases in {language.title()}. Review failing edge cases.",
                        "improvementAreas": ["Edge case handling", "Check output formatting"],
                        "strengths": ["Partial test cases passed", "Working syntax"],
                    }
        except Exception:
            pass

    answer_lower = stripped.lower()
    lines = [ln for ln in stripped.splitlines() if ln.strip() and not ln.strip().startswith(("#", "//"))]
    score = 35
    strengths = []
    improvement_areas = []

    if len(lines) >= 3:
        score += 15
        strengths.append("Structured multi-line solution")
    if any(kw in answer_lower for kw in ("def ", "function ", "=>", "public ", "static ", "select ", "create ", "func ")):
        score += 15
        strengths.append("Modular function/query structure")
    if any(kw in answer_lower for kw in ("for ", "while ", "if ", "else", "where ", "join ", "group by", "return ")):
        score += 15
        strengths.append("Control flow and problem logic")
    if any(kw in answer_lower for kw in ("input", "stdin", "print", "console.log", "system.out", "return", "from ")):
        score += 10
        strengths.append("Input/output handling")

    if len(lines) < 3:
        improvement_areas.append("Provide a complete implementation")
    if "return" not in answer_lower and "print" not in answer_lower and "select" not in answer_lower:
        improvement_areas.append("Ensure solution produces expected output")
    if not improvement_areas:
        improvement_areas.append("Verify edge cases and time/space complexity")

    score = min(95, max(20, score))
    feedback = (
        f"Solid {language.title()} solution structure." if score >= 70
        else f"Partial {language.title()} attempt; verify logic, edge cases, and output formatting."
    )
    return {
        "score": score,
        "feedback": feedback,
        "improvementAreas": improvement_areas,
        "strengths": strengths if strengths else ["Attempted solution"],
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
    if level not in ["easy", "medium", "advanced"]:
        return jsonify({"error": "Invalid level"}), 400

    asmt = get_assessment_record(assessment_id)
    if not asmt:
        return jsonify({"error": "Not found"}), 404

    if asmt["timing"][level]["start"] is None:
        asmt["timing"][level]["start"] = datetime.now().isoformat()
        save_assessment_record(assessment_id, asmt)

    assessment_type = asmt.get("assessmentType", "combined")
    questions_data = {}

    if assessment_type == "technical":
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["coding"] = asmt["coding"].get(level, [])
    elif assessment_type == "soft-skills":
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["softSkills"] = (asmt.get("softSkills") or {}).get(level, [])
        questions_data["hr"] = asmt["hr"].get(level, [])
        questions_data["voice_hr"] = asmt["voice_hr"].get(level, [])
    else:
        questions_data["general"] = asmt["general"].get(level, [])
        questions_data["coding"] = asmt["coding"].get(level, [])
        questions_data["softSkills"] = (asmt.get("softSkills") or {}).get(level, [])
        questions_data["hr"] = asmt.get("hr", {}).get(level, [])
        questions_data["voice_hr"] = asmt.get("voice_hr", {}).get(level, [])

    return jsonify({
        "assessmentId": assessment_id,
        "level": level,
        "assessmentType": assessment_type,
        "questions": questions_data,
        "timing": asmt["timing"][level],
    })


@bp.route("/<assessment_id>/submit", methods=["POST"])
def submit_answers(assessment_id):
    """Submit answers and get analysis"""
    asmt = get_assessment_record(assessment_id)
    if not asmt:
        return jsonify({"error": "Assessment not found"}), 404

    data = request.get_json(force=True, silent=True) or {}
    answers = data.get("answers", {})
    existing_answers = asmt.get("answers", {})
    existing_answers.update(answers)
    asmt["answers"] = existing_answers
    answers = existing_answers

    coding_analysis = {}
    soft_skills_analysis = {}

    # Analyze coding answers
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("coding", {}).get(level, []):
            qid = question.get("id")
            if qid and qid in answers:
                language = question.get("language", "python")
                coding_analysis[qid] = analyze_code_answer(answers[qid], question, language)

    # Analyze soft skills answers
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
                hr_analysis[qid] = analyze_hr_answer(answers[qid], question)
                soft_skills_analysis[qid] = hr_analysis[qid]

    # Analyze voice HR questions
    voice_hr_analysis = {}
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("voice_hr", {}).get(level, []):
            qid = question.get("id")
            if qid and qid in answers:
                voice_hr_analysis[qid] = analyze_voice_hr_answer(answers[qid], question)
                soft_skills_analysis[qid] = voice_hr_analysis[qid]

    # Analyze general questions (MCQs vs open-ended)
    for level in ["easy", "medium", "advanced"]:
        for question in asmt.get("general", {}).get(level, []):
            qid = question.get("id")
            if not qid or qid not in answers:
                continue
            answer = answers[qid]
            if "options" in question:
                is_correct = answer == question.get("correct_answer")
                score = 100 if is_correct else 0
                explanation = question.get("explanation", "")
                if is_correct:
                    feedback = f"Correct answer! {explanation}".strip()
                else:
                    feedback = f"Incorrect. Correct answer: {question.get('correct_answer')}. {explanation}".strip()
                coding_analysis[qid] = {
                    "score": score,
                    "feedback": feedback,
                    "improvementAreas": [] if is_correct else [f"Review {question.get('skill', 'this concept')}"],
                    "strengths": [f"Strong grasp of {question.get('skill', 'concept')}"] if is_correct else [],
                }
            else:
                soft_skills_analysis[qid] = analyze_soft_skills_answer(answer, question)

    asmt["codingAnalysis"] = coding_analysis
    asmt["softSkillsAnalysis"] = soft_skills_analysis
    asmt["hrAnalysis"] = hr_analysis
    asmt["voiceHrAnalysis"] = voice_hr_analysis

    total_coding_score = sum(a.get("score", 0) for a in coding_analysis.values())
    total_soft_skills_score = sum(a.get("score", 0) for a in soft_skills_analysis.values())
    total_hr_score = sum(a.get("score", 0) for a in hr_analysis.values())
    total_voice_hr_score = sum(a.get("score", 0) for a in voice_hr_analysis.values())

    asmt["results"] = {
        "overallCodingScore": total_coding_score / len(coding_analysis) if coding_analysis else 0,
        "overallSoftSkillsScore": total_soft_skills_score / len(soft_skills_analysis) if soft_skills_analysis else 0,
        "overallHrScore": total_hr_score / len(hr_analysis) if hr_analysis else 0,
        "overallVoiceHrScore": total_voice_hr_score / len(voice_hr_analysis) if voice_hr_analysis else 0,
        "codingAnalysis": coding_analysis,
        "softSkillsAnalysis": soft_skills_analysis,
        "hrAnalysis": hr_analysis,
        "voiceHrAnalysis": voice_hr_analysis,
    }

    save_assessment_record(assessment_id, asmt)
    return jsonify({"message": "Assessment submitted successfully", "assessmentId": assessment_id})


@bp.route("/<assessment_id>", methods=["GET"])
def get_assessment_questions(assessment_id):
    """Get assessment questions by assessment ID"""
    asmt = get_assessment_record(assessment_id)
    if not asmt:
        return jsonify({"error": "Assessment not found"}), 404

    assessment_type = asmt.get("assessmentType", "combined")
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

    return jsonify(questions_data)


def _skill_resource_catalog(skill):
    """Return curated learning resources & project ideas for a technical skill."""
    sk = str(skill).strip().lower().replace(" ", "_")
    pretty = sk.replace("_", " ").title()
    catalog = {
        "python": {
            "resources": ["Official Python Documentation (docs.python.org)", "Real Python Tutorials & Patterns", "LeetCode Python Interview Track", "TestDriven.io — Clean Python & Pytest"],
            "project": "Build a RESTful CLI/API Analytics Pipeline with FastAPI, Pytest, and SQLite",
        },
        "java": {
            "resources": ["Oracle Java SE Tutorials", "Spring Boot Official Guides (spring.io/guides)", "Effective Java Concepts & Baeldung", "HackerRank Java Practice"],
            "project": "Build a Spring Boot Order & Inventory Microservice with JUnit Integration Tests",
        },
        "javascript": {
            "resources": ["MDN Web Docs — JavaScript Guide", "JavaScript.info Modern Tutorial", "Eloquent JavaScript (Free Online)", "Frontend Mentor Interactive Challenges"],
            "project": "Build an Async Task & Real-Time Search Dashboard in Vanilla ES6+ / TypeScript",
        },
        "react": {
            "resources": ["React Official Documentation (react.dev)", "Patterns.dev — Modern React Patterns", "Testing Library & Vitest Guides"],
            "project": "Build an Interactive Role & Analytics Dashboard with Custom Hooks and State Management",
        },
        "nodejs": {
            "resources": ["Node.js Official Docs & Event Loop Guide", "Express.js Best Practices Security & Performance", "Node.js Design Patterns"],
            "project": "Build a Rate-Limited REST API Gateway with JWT Auth, Caching, and Logging",
        },
        "sql": {
            "resources": ["SQLBolt Interactive Lessons", "Mode Analytics SQL Tutorial (Window Functions & CTEs)", "Use The Index, Luke! (Query Performance)"],
            "project": "Design a Normalized E-Commerce Warehouse Schema with Window-Function KPI Queries",
        },
        "html": {
            "resources": ["MDN HTML Semantic Reference", "web.dev Learn HTML & Accessibility", "W3C WAI-ARIA Authoring Practices"],
            "project": "Create a WCAG-AA Accessible Multi-Step Registration & Assessment Portal",
        },
        "css": {
            "resources": ["CSS-Tricks Complete Guide to Flexbox & Grid", "web.dev Learn CSS", "Josh W. Comeau CSS Layout Guides"],
            "project": "Build a Responsive Design-System Component Library with CSS Variables & Grid",
        },
        "algorithms": {
            "resources": ["NeetCode 150 Roadmap", "VisuAlgo — Visual Algorithm Animations", "GeeksforGeeks & CP-Algorithms"],
            "project": "Implement a Route-Finding & Scheduling Engine using Graph BFS/Dijkstra and DP",
        },
        "data_structures": {
            "resources": ["VisuAlgo Data Structure Visualizations", "MIT 6.006 OpenCourseWare Lectures", "LeetCode Data Structures Study Plan"],
            "project": "Build an In-Memory LRU Cache, Trie Autocomplete, and Priority Job Scheduler",
        },
        "docker": {
            "resources": ["Docker Official Get Started & Multi-Stage Docs", "Play with Docker Labs", "12-Factor App Container Best Practices"],
            "project": "Containerize a Multi-Service React + Flask + PostgreSQL Stack with Docker Compose",
        },
        "kubernetes": {
            "resources": ["Kubernetes Official Tutorials (kubernetes.io)", "CNCF Cloud Native Landscape & Labs", "Kubernetes Up & Running"],
            "project": "Deploy an Auto-Scaling Microservice with Readiness Probes, Ingress, and ConfigMaps",
        },
        "aws": {
            "resources": ["AWS Skill Builder Cloud Essentials", "AWS Well-Architected Framework Whitepapers", "freeCodeCamp AWS Cloud Practitioner Course"],
            "project": "Deploy a Serverless S3 + Lambda + API Gateway Event Pipeline with Least-Privilege IAM",
        },
        "machine_learning": {
            "resources": ["Scikit-Learn User Guide & Tutorials", "Andrew Ng Machine Learning Specialization (Coursera)", "Kaggle Learn Micro-Courses"],
            "project": "Build an End-to-End Predictive Model with Cross-Validation, Feature Pipeline, and API",
        },
        "system_design": {
            "resources": ["System Design Primer (GitHub)", "ByteByteGo Architecture Guides", "Designing Data-Intensive Applications Concepts"],
            "project": "Architect a Scalable URL Shortener & Rate-Limited Notification Service Blueprint",
        },
        "cybersecurity": {
            "resources": ["OWASP Top 10 & Cheat Sheet Series", "TryHackMe & PortSwigger Web Security Academy", "NIST Cybersecurity Framework"],
            "project": "Perform an OWASP Security Audit & Automated Hardening Checklist for a Web API",
        },
    }
    if sk in catalog:
        return catalog[sk]
    return {
        "resources": [
            f"{pretty} Official Documentation & Getting Started Guide",
            f"Coursera / Udemy Structured {pretty} Specialization",
            f"Hands-on {pretty} Practice Labs & GitHub Sample Projects",
        ],
        "project": f"Build a Portfolio {pretty} Capstone Applying Best Practices and Automated Tests",
    }


@bp.route("/<assessment_id>/results", methods=["GET"])
def get_results(assessment_id):
    """Get assessment results with view-answers details, upskilling plan, and resources"""
    asmt = get_assessment_record(assessment_id)
    if not asmt:
        return jsonify({"error": "Assessment not found"}), 404

    assessment_type = asmt.get("assessmentType", "combined")
    selected_skills = asmt.get("selectedSkills", [])
    job_role = asmt.get("jobRole", "Selected Role")
    answers = asmt.get("answers", {})
    results_data = asmt.get("results", {})
    coding_analysis = results_data.get("codingAnalysis", asmt.get("codingAnalysis", {}))
    soft_skills_analysis = results_data.get("softSkillsAnalysis", asmt.get("softSkillsAnalysis", {}))
    hr_analysis = results_data.get("hrAnalysis", asmt.get("hrAnalysis", {}))
    voice_hr_analysis = results_data.get("voiceHrAnalysis", asmt.get("voiceHrAnalysis", {}))

    all_questions = []
    for level in ["easy", "medium", "advanced"]:
        for q in asmt.get("general", {}).get(level, []):
            all_questions.append({**q, "level": level})
        for q in asmt.get("coding", {}).get(level, []):
            all_questions.append({**q, "level": level})
        for q in (asmt.get("softSkills") or {}).get(level, []):
            all_questions.append({**q, "level": level})
        if assessment_type != "technical":
            for q in asmt.get("hr", {}).get(level, []):
                all_questions.append({**q, "level": level})
            for q in asmt.get("voice_hr", {}).get(level, []):
                all_questions.append({**q, "level": level})

    answered_questions = 0
    correct_answers = 0
    questions_with_answers = []
    skill_stats = {}  # skill -> {"correct": 0, "total": 0}

    for question in all_questions:
        qid = question.get("id")
        raw_ans = answers.get(qid) if qid in answers else None
        is_answered = qid in answers and raw_ans is not None and str(raw_ans).strip() != ""
        is_correct = False

        analysis = None
        if qid in coding_analysis:
            analysis = coding_analysis[qid]
        elif qid in hr_analysis:
            analysis = hr_analysis[qid]
        elif qid in voice_hr_analysis:
            analysis = voice_hr_analysis[qid]
        elif qid in soft_skills_analysis:
            analysis = soft_skills_analysis[qid]

        if is_answered:
            answered_questions += 1
            if "options" in question and "correct_answer" in question:
                is_correct = raw_ans == question["correct_answer"]
            elif analysis is not None:
                is_correct = analysis.get("score", 0) >= 60

            if is_correct:
                correct_answers += 1

        # Track per-skill performance (use codingSkill for coding tasks)
        skill_key = question.get("codingSkill") or question.get("skill") or "general"
        if skill_key not in ("hr", "voice_hr", "soft-skills"):
            st = skill_stats.setdefault(skill_key, {"correct": 0, "total": 0})
            st["total"] += 1
            if is_correct:
                st["correct"] += 1

        question_data = {
            "id": qid,
            "question": question.get("question") or question.get("title") or question.get("description", ""),
            "description": question.get("description", ""),
            "type": question.get("type", "coding" if question.get("skill") == "coding" else "mcq" if "options" in question else "open"),
            "track": question.get("track", "technical" if assessment_type == "technical" else "non-technical"),
            "level": question.get("level", "medium"),
            "skill": question.get("skill", "general"),
            "codingSkill": question.get("codingSkill"),
            "language": question.get("language"),
            "options": question.get("options"),
            "correct_answer": question.get("correct_answer"),
            "explanation": question.get("explanation", ""),
            "sampleInput": question.get("sampleInput"),
            "sampleOutput": question.get("sampleOutput"),
            "userAnswer": raw_ans,
            "isCorrect": is_correct,
            "isAnswered": is_answered,
            "analysis": analysis,
        }
        questions_with_answers.append(question_data)

    total_questions = len(all_questions)
    overall_score = int(round((correct_answers / total_questions) * 100)) if total_questions > 0 else 0

    sections = {}
    for level in ["easy", "medium", "advanced"]:
        level_qs = [q for q in questions_with_answers if q.get("level") == level]
        level_total = len(level_qs)
        level_correct = sum(1 for q in level_qs if q["isCorrect"])
        level_answered = sum(1 for q in level_qs if q["isAnswered"])
        accuracy = int(round((level_correct / level_total) * 100)) if level_total > 0 else 0
        sections[level] = {
            "accuracy": accuracy,
            "correct": level_correct,
            "total": level_total,
            "answered": level_answered,
        }

    # Build Technical Analysis (always populated cleanly for technical/combined assessments)
    technical_analysis = {
        "strengths": [],
        "weaknesses": [],
        "projects": [],
        "roadmap": [],
        "resources": [],
    }

    if assessment_type in ("technical", "combined"):
        strong_skills = []
        weak_skills = []
        for sk, st in skill_stats.items():
            pct = int(round((st["correct"] / st["total"]) * 100)) if st["total"] > 0 else 0
            pretty = sk.replace("_", " ").title()
            if pct >= 70:
                strong_skills.append(f"{pretty} ({pct}%)")
            else:
                weak_skills.append(f"{pretty} ({pct}%)")

        # Also incorporate coding feedback strengths/weaknesses
        coding_ids = {q["id"] for q in questions_with_answers if q.get("type") == "coding"}
        for qid in coding_ids:
            an = coding_analysis.get(qid)
            if an:
                for s in an.get("strengths", []):
                    if s not in strong_skills:
                        strong_skills.append(s)
                for w in an.get("improvementAreas", []):
                    if w not in weak_skills:
                        weak_skills.append(w)

        technical_analysis["strengths"] = strong_skills
        technical_analysis["weaknesses"] = weak_skills

        # Curated Projects & Resources tailored to selectedSkills
        skills_for_plan = selected_skills if selected_skills else ["python", "algorithms"]
        projects = []
        resources = []
        for sk in skills_for_plan:
            info = _skill_resource_catalog(sk)
            if info["project"] not in projects:
                projects.append(info["project"])
            for r in info["resources"]:
                if r not in resources:
                    resources.append(r)

        technical_analysis["projects"] = projects[:6]
        technical_analysis["resources"] = resources[:10]

        weak_focus = ", ".join(s.split(" (")[0] for s in weak_skills[:3]) or ", ".join(sk.replace("_", " ").title() for sk in skills_for_plan[:3])
        all_focus = ", ".join(sk.replace("_", " ").title() for sk in skills_for_plan[:4])
        technical_analysis["roadmap"] = [
            f"Week 1-2 (Foundations): Review core concepts and missed MCQs in {weak_focus}.",
            f"Week 3-4 (Coding Practice): Solve 10-15 easy and medium coding challenges using {all_focus}.",
            f"Week 5-6 (Hands-On Build): Build '{projects[0] if projects else f'{job_role} Portfolio Project'}' with unit tests.",
            f"Week 7-8 (Architecture & Quality): Practice debugging, edge-case handling, and clean system design for {job_role}.",
            f"Week 9-10 (Advanced Challenges): Tackle timed advanced coding problems and code-optimization drills.",
            f"Week 11-12 (Interview Readiness): Re-take the {job_role} assessment and review all explanations in View Answers.",
        ]

    # Build Non-Technical Analysis
    non_technical_analysis = {
        "strengths": [],
        "weaknesses": [],
        "projects": [],
        "roadmap": [],
        "resources": [],
    }
    if assessment_type in ("soft-skills", "combined"):
        nt_strengths = []
        nt_weaknesses = []
        for sk, st in skill_stats.items():
            pct = int(round((st["correct"] / st["total"]) * 100)) if st["total"] > 0 else 0
            pretty = sk.replace("_", " ").title()
            if pct >= 70:
                nt_strengths.append(f"{pretty} ({pct}%)")
            else:
                nt_weaknesses.append(f"{pretty} ({pct}%)")

        for an in soft_skills_analysis.values():
            for s in an.get("strengths", []):
                if s not in nt_strengths:
                    nt_strengths.append(s)
            for w in an.get("improvementAreas", []):
                if w not in nt_weaknesses:
                    nt_weaknesses.append(w)

        non_technical_analysis["strengths"] = nt_strengths
        non_technical_analysis["weaknesses"] = nt_weaknesses
        nt_focus = ", ".join(sk.replace("_", " ").title() for sk in selected_skills[:3]) or "Communication & Leadership"
        non_technical_analysis["projects"] = [
            f"Lead a Cross-Functional Mini-Project Applying {nt_focus}",
            "STAR-Method Behavioral Story Portfolio (6 Real Scenarios)",
            "Stakeholder Alignment & Conflict Resolution Case Study",
        ]
        non_technical_analysis["roadmap"] = [
            f"Week 1-2: Strengthen fundamentals and review missed questions in {nt_focus}.",
            "Week 3-4: Practice structured STAR responses (Situation, Task, Action, Result) with specific metrics.",
            "Week 5-6: Run mock behavioral and HR interviews focusing on clarity and concise storytelling.",
            "Week 7-8: Lead a team retro or stakeholder presentation and gather 360-degree peer feedback.",
        ]
        non_technical_analysis["resources"] = [
            "Coursera — Improving Communication & Leadership Skills",
            "Harvard Business Review — Conflict Resolution & Stakeholder Guides",
            "STAR Behavioral Interview Preparation Workbook",
            "Toastmasters / Presentation Practice Groups",
        ]

    try:
        from .recommendation_api import generate_career_recommendations
        career_data = generate_career_recommendations(asmt)
    except Exception as e:
        print(f"Error getting career recommendations: {e}")
        career_data = {"recommendedRoles": [], "skillsBasedRecommendations": [], "eligibilityReason": ""}

    level_order = {"easy": 0, "medium": 1, "advanced": 2}
    questions_with_answers.sort(key=lambda x: (level_order.get(x["level"], 9), 0 if x["type"] == "mcq" else 1, str(x["id"])))

    return jsonify({
        "assessmentId": assessment_id,
        "jobRole": job_role,
        "selectedSkills": selected_skills,
        "assessmentType": assessment_type,
        "track": asmt.get("track", "both"),
        "overallScore": overall_score,
        "totalQuestions": total_questions,
        "answeredQuestions": answered_questions,
        "correctAnswers": correct_answers,
        "questions": questions_with_answers,
        "sections": sections,
        "analysis": {
            "technical": technical_analysis,
            "nonTechnical": non_technical_analysis,
        },
        "career": career_data,
    })
