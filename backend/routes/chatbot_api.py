from flask import Blueprint, jsonify, request
import random
import json
import os

bp = Blueprint('chatbot', __name__, url_prefix='/api/chatbot')

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load_all_roles():
    roles = []
    for fname in ("technical.json", "non_technical.json"):
        fpath = os.path.join(PROJECT_ROOT, "data", "job_roles", fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                data = json.load(f)
                roles.extend(data.get("roles", []))
        except Exception:
            pass
    return roles


def _load_skills_catalog():
    spath = os.path.join(PROJECT_ROOT, "data", "skills.json")
    try:
        with open(spath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def _parse_job_role_name(raw_role):
    if not raw_role:
        return ""
    if isinstance(raw_role, dict):
        return raw_role.get("job_role_name") or raw_role.get("name") or ""
    s = str(raw_role).strip()
    if s.startswith("{"):
        try:
            obj = json.loads(s)
            if isinstance(obj, dict):
                return obj.get("job_role_name") or obj.get("name") or s
        except Exception:
            pass
    return s


def _get_real_assessment(assessment_id):
    if not assessment_id:
        return None
    try:
        from .questions_api import get_assessment_record
        return get_assessment_record(assessment_id)
    except Exception:
        return None


def analyze_skills_in_real_time(assessment_id):
    """Analyze skills in real-time based on stored assessment progress & answers."""
    asmt = _get_real_assessment(assessment_id)
    if not asmt:
        return {
            "found": False,
            "strong_skills": [],
            "improvement_areas": [],
            "progress": 0,
            "overall_score": 0,
            "job_role": "",
            "selected_skills": [],
        }

    answers = asmt.get("answers", {})
    coding_analysis = asmt.get("codingAnalysis", {})
    soft_analysis = asmt.get("softSkillsAnalysis", {})

    total_q = 0
    answered_q = 0
    correct_q = 0
    per_skill = {}

    for section in ("general", "coding", "softSkills", "hr", "voice_hr"):
        sec_data = asmt.get(section) or {}
        for lvl in ("easy", "medium", "advanced"):
            for q in sec_data.get(lvl, []):
                total_q += 1
                qid = q.get("id")
                ans = answers.get(qid)
                is_ans = qid in answers and ans is not None and str(ans).strip() != ""
                is_ok = False
                if is_ans:
                    answered_q += 1
                    if "options" in q and "correct_answer" in q:
                        is_ok = ans == q["correct_answer"]
                    elif qid in coding_analysis:
                        is_ok = coding_analysis[qid].get("score", 0) >= 60
                    elif qid in soft_analysis:
                        is_ok = soft_analysis[qid].get("score", 0) >= 60
                if is_ok:
                    correct_q += 1

                sk = q.get("codingSkill") or q.get("skill") or "general"
                if sk not in ("general", "hr", "voice_hr", "soft-skills"):
                    st = per_skill.setdefault(sk, {"ok": 0, "tot": 0})
                    st["tot"] += 1
                    if is_ok:
                        st["ok"] += 1

    strong = []
    weak = []
    for sk, st in per_skill.items():
        pct = int(round((st["ok"] / st["tot"]) * 100)) if st["tot"] else 0
        label = f"{sk.replace('_', ' ').title()} ({pct}%)"
        if pct >= 70:
            strong.append(label)
        else:
            weak.append(label)

    progress = int(round((answered_q / total_q) * 100)) if total_q else 0
    overall = int(round((correct_q / total_q) * 100)) if total_q else 0
    return {
        "found": True,
        "strong_skills": strong,
        "improvement_areas": weak,
        "progress": progress,
        "overall_score": overall,
        "answered": answered_q,
        "total": total_q,
        "job_role": asmt.get("jobRole", ""),
        "selected_skills": asmt.get("selectedSkills", []),
    }


def get_skill_gap_analysis(user_id, assessment_id=None, context=None):
    """Build real skill gap analysis from the active assessment and job-role catalog."""
    context = context or {}
    rt = analyze_skills_in_real_time(assessment_id)
    roles = _load_all_roles()

    target_role = _parse_job_role_name(context.get("jobRole")) or rt.get("job_role") or "Software Engineer"
    user_skills = context.get("skills") or rt.get("selected_skills") or []
    resume_skills = (context.get("resumeData") or {}).get("skills", [])
    combined_skills = list(dict.fromkeys([str(s).strip().lower().replace(" ", "_") for s in (user_skills + resume_skills) if s]))

    matched_role = next((r for r in roles if r["job_role_name"].lower() == target_role.lower()), None)
    if not matched_role and roles:
        matched_role = roles[0]

    detailed_gaps = []
    recommended_paths = []
    if matched_role:
        req = matched_role.get("required_skills", [])
        missing = [s for s in req if s.lower() not in combined_skills]
        weak_names = [w.split(" (")[0].lower().replace(" ", "_") for w in rt.get("improvement_areas", [])]
        focus = list(dict.fromkeys(missing + weak_names))
        detailed_gaps.append({
            "job_role": matched_role["job_role_name"],
            "missing_skills": [s.replace("_", " ").title() for s in focus[:6]],
            "what_to_improve": [f"Practice {s.replace('_', ' ').title()} concepts and projects" for s in focus[:4]] or ["Maintain current strong mastery across required skills"],
        })
        for sk in focus[:4]:
            pretty = sk.replace("_", " ").title()
            recommended_paths.append({
                "skill": pretty,
                "resources": [f"{pretty} Official Docs", f"Hands-on {pretty} Practice Problems", f"{pretty} Mini-Project"],
                "time_estimate": "2-4 weeks",
            })

    return {
        "user_id": user_id,
        "target_role": target_role,
        "overall_analysis": {
            "total_skills_assessed": len(combined_skills) or len(rt.get("strong_skills", [])) + len(rt.get("improvement_areas", [])),
            "strong_skills": rt.get("strong_skills", []),
            "skills_needing_improvement": rt.get("improvement_areas", []),
            "overall_score": rt.get("overall_score", 0),
        },
        "detailed_gaps": detailed_gaps,
        "recommended_learning_paths": recommended_paths,
    }


def get_chatbot_response(message, context=None):
    """Generate a helpful, context-aware career guidance response."""
    context = context or {}
    msg_raw = (message or "").strip()
    msg = msg_raw.lower()

    # 1. Greetings & Help (handle BEFORE career keyword filter!)
    if any(msg == g or msg.startswith(g + " ") for g in ("hi", "hello", "hey", "good morning", "good evening", "help", "what can you do")):
        job_role = _parse_job_role_name(context.get("jobRole"))
        role_hint = f" I see you're exploring **{job_role}**." if job_role else ""
        return (
            f"Hello! I'm your Career Guidance Assistant.{role_hint} Here's what I can help you with:\n"
            "- **Job Role Requirements**: e.g., 'What skills are needed for Data Scientist?'\n"
            "- **Skill Insights & Upskilling**: e.g., 'How can I improve Python?' or 'Recommend resources for SQL'\n"
            "- **Skill Gap Analysis**: Click 'Analyze Skill Gaps' or ask 'Analyze my skill gaps'\n"
            "- **Assessment Results & Guidance**: e.g., 'How did I perform on my assessment?'\n"
            "- **Resume & Interview Tips**: Upload your resume or ask about interview prep!"
        )

    # 2. Assessment structure queries
    if any(w in msg for w in ("assessment", "structure", "format", "how does the test work", "levels")):
        if any(w in msg for w in ("score", "result", "perform", "did i do", "my progress")):
            rt = analyze_skills_in_real_time(context.get("assessmentId"))
            if rt["found"]:
                return (
                    f"Here is your live assessment snapshot for **{rt['job_role'] or 'your role'}**:\n"
                    f"- **Progress**: {rt['answered']}/{rt['total']} questions answered ({rt['progress']}%)\n"
                    f"- **Current Score**: {rt['overall_score']}%\n"
                    f"- **Strong Skills**: {', '.join(rt['strong_skills']) or 'Keep answering to build strengths'}\n"
                    f"- **Areas to Improve**: {', '.join(rt['improvement_areas']) or 'None flagged yet'}\n\n"
                    "Visit **Results** or **Dashboard -> View Answers** for question-by-question explanations and your upskilling plan!"
                )
        return (
            "Each assessment has 3 difficulty levels (**Easy**, **Medium**, **Advanced**):\n"
            "- **Technical Assessments**: Domain MCQs + hands-on **Coding Tasks** at every difficulty level.\n"
            "- **Non-Technical Assessments**: Domain MCQs + Soft Skills scenarios + HR & Voice HR questions.\n\n"
            "After submitting, you get detailed View Answers feedback, a Technical Upskilling Plan, Learning Resources, and Career Recommendations."
        )

    # 3. Real-time score / performance / results queries
    if any(w in msg for w in ("score", "result", "performance", "how did i do", "my answers", "dashboard")):
        rt = analyze_skills_in_real_time(context.get("assessmentId"))
        if rt["found"]:
            return (
                f"For your **{rt['job_role']}** assessment:\n"
                f"- **Answered**: {rt['answered']} / {rt['total']} questions\n"
                f"- **Score**: {rt['overall_score']}%\n"
                f"- **Strong Areas**: {', '.join(rt['strong_skills']) or 'Complete more questions to measure'}\n"
                f"- **Improvement Focus**: {', '.join(rt['improvement_areas']) or 'Great work so far!'}\n\n"
                "Open **View My Answers** on the Results page to inspect each answer and explanation."
            )
        return "Once you start or submit an assessment, I can break down your scores, strong skills, and personalized upskilling plan here!"

    # 4. Job role requirements lookup from real dataset (all 150 roles!)
    roles = _load_all_roles()
    # Sort longest role names first so 'Senior Software Engineer' matches before 'Software Engineer'
    roles_sorted = sorted(roles, key=lambda r: len(r.get("job_role_name", "")), reverse=True)
    for role in roles_sorted:
        rname = role.get("job_role_name", "")
        if rname and rname.lower() in msg:
            req_skills = [s.replace("_", " ").title() for s in role.get("required_skills", [])]
            cat = role.get("category", "technical").title()
            lvl = role.get("experience_level", "mid").title()
            return (
                f"**{rname}** ({cat} • {lvl} Level)\n\n"
                f"**Key Required Skills ({len(req_skills)})**:\n- " + "\n- ".join(req_skills) +
                f"\n\nTip: Select **{rname}** on the Job Roles page to take an assessment tailored to these skills!"
            )

    # 5. Resume insights
    resume_data = context.get("resumeData") or {}
    if ("resume" in msg or "cv" in msg) and resume_data:
        skills_str = ", ".join(s.replace("_", " ").title() for s in resume_data.get("skills", [])[:8]) or "None detected"
        exp = resume_data.get("experience_years", 0)
        track = resume_data.get("suggested_track", "Technical")
        matches = resume_data.get("job_matches", [])[:3]
        resp = (
            f"**Resume Insights**:\n"
            f"- **Detected Skills**: {skills_str}\n"
            f"- **Estimated Experience**: {exp} years\n"
            f"- **Suggested Track**: {track}\n"
        )
        if matches:
            resp += "\n**Top Job Matches**:\n"
            for m in matches:
                missing = ", ".join(s.replace("_", " ").title() for s in m.get("missing_skills", [])[:3])
                resp += f"- {m.get('role')} ({m.get('match_percentage')}% match)" + (f" — Missing: {missing}" if missing else "") + "\n"
        return resp
    if "resume" in msg or "cv" in msg:
        return "Click **Upload Resume** above to upload a PDF or DOCX resume. I will extract your skills, suggest the best assessment track, and match you to job roles!"

    # 6. Skill-specific lookup from data/skills.json
    skills_catalog = _load_skills_catalog()
    for sk in sorted(skills_catalog, key=lambda x: len(x.get("skill_name", "")), reverse=True):
        sname = sk.get("skill_name", "").lower()
        if sname and len(sname) >= 2 and sname in msg:
            stype = sk.get("skill_type", "technical")
            diff = sk.get("difficulty_level", "intermediate")
            related = sk.get("related_roles", [])[:5]
            return (
                f"**{sname.replace('_', ' ').title()}** is a **{stype}** skill ({diff} level).\n\n"
                f"**Related Job Roles**:\n- " + "\n- ".join(related) +
                f"\n\n**How to Improve**: Practice real-world problems, review documentation, and take the {sname.replace('_', ' ').title()} assessment to benchmark your level."
            )

    # 7. Upskilling / Resources / Improvement
    if any(w in msg for w in ("improve", "upskill", "resource", "learn", "roadmap", "study", "course", "project")):
        job_role = _parse_job_role_name(context.get("jobRole"))
        user_skills = context.get("skills") or []
        rt = analyze_skills_in_real_time(context.get("assessmentId"))
        focus_skills = rt.get("improvement_areas") or [s.replace("_", " ").title() for s in user_skills[:3]]
        focus_txt = ", ".join(focus_skills) if focus_skills else "your target role skills"
        return (
            f"**Recommended Upskilling Plan{f' for {job_role}' if job_role else ''}**:\n"
            f"1. **Focus Areas**: Strengthen {focus_txt}.\n"
            "2. **Practice Daily**: Solve coding & scenario challenges progressively from Easy -> Medium -> Advanced.\n"
            "3. **Build Portfolio Projects**: Apply concepts in an end-to-end project with automated tests.\n"
            "4. **Resources**: Official docs, freeCodeCamp, Coursera, LeetCode/HackerRank, and Mode SQL.\n\n"
            "After submitting your assessment, your full **Technical Upskilling Plan** and **Technical Resources** appear on the Results Dashboard!"
        )

    # 8. Career paths / job match / interview / salary / certifications
    if any(w in msg for w in ("career path", "career option", "career guidance", "career advice", "job match", "suitable", "job", "role", "career")):
        job_role = _parse_job_role_name(context.get("jobRole"))
        user_skills = context.get("skills") or []
        if job_role or user_skills:
            return (
                f"Based on your focus on **{job_role or 'your selected track'}**"
                + (f" and skills ({', '.join(s.replace('_', ' ').title() for s in user_skills[:4])})" if user_skills else "")
                + ":\n- Complete the assessment to unlock exact match percentages across 150 technical & non-technical roles.\n"
                  "- Typical growth path: Junior -> Mid-Level -> Senior -> Lead / Architect or Manager."
            )
        return (
            "Common Career Growth Paths:\n"
            "- **Technical**: Software Engineer -> Senior Engineer -> Tech Lead -> Principal / Architect\n"
            "- **Data & AI**: Data Analyst -> Data Scientist -> ML Engineer -> Lead AI Architect\n"
            "- **Product & Management**: Business Analyst -> Product/Project Manager -> Director"
        )

    if any(w in msg for w in ("interview", "prep", "tips")):
        return (
            "**Interview Preparation Guide**:\n"
            "- **Technical**: Practice Easy/Medium/Advanced MCQs, write clean code with edge-case checks, and explain time/space complexity.\n"
            "- **Behavioral / HR**: Use the **STAR** method (Situation, Task, Action, Result) with concrete metrics."
        )

    if any(w in msg for w in ("salary", "package", "pay", "compensation")):
        return (
            "Compensation varies by role, location, and skill depth:\n"
            "- **Entry (0-2 yrs)**: Foundational execution & strong problem-solving\n"
            "- **Mid (3-5 yrs)**: Independent system/project ownership\n"
            "- **Senior (6+ yrs)**: Architecture, cross-team leadership & measurable impact"
        )

    if any(w in msg for w in ("certification", "certificate")):
        return (
            "High-impact certifications by track:\n"
            "- **Cloud/DevOps**: AWS Solutions Architect, Azure Administrator, CKA (Kubernetes)\n"
            "- **Security**: CompTIA Security+, CEH, CISSP\n"
            "- **Management**: PMP, Certified ScrumMaster (CSM)"
        )

    # 9. Context-aware helpful fallback instead of rejecting valid user queries
    job_role = _parse_job_role_name(context.get("jobRole"))
    return (
        f"I'm your Career Guidance Assistant{f' (helping with {job_role})' if job_role else ''}. "
        "You can ask me:\n"
        "- *'What skills are needed for Software Engineer?'* (works for any of our 150 roles)\n"
        "- *'Analyze my skill gaps'*\n"
        "- *'How did I score on my assessment?'*\n"
        "- *'Give me an upskilling plan and resources for Python and SQL'*\n"
        "- *'Upload my resume'* to match roles!"
    )


@bp.route('/message', methods=['POST'])
def chatbot_message():
    """Handle chatbot messages"""
    data = request.get_json(force=True, silent=True) or {}
    user_message = data.get('message', '')
    assessment_id = data.get('assessmentId', '')

    if not user_message:
        return jsonify({'error': 'Message is required'}), 400

    context = {
        'assessmentId': assessment_id,
        'jobRole': data.get('jobRole', ''),
        'skills': data.get('skills', [])
    }

    bot_response = get_chatbot_response(user_message, context)
    return jsonify({
        'userMessage': user_message,
        'botResponse': bot_response,
        'assessmentId': assessment_id
    })


@bp.route('/interact', methods=['POST'])
def chatbot_interact():
    """Handle advanced chatbot interactions with real-time assessment & skill-gap analysis"""
    data = request.get_json(force=True, silent=True) or {}
    user_message = data.get('message', '')
    user_id = data.get('userId', 'anonymous')
    context = data.get('context', {}) or {}

    if not user_message:
        return jsonify({'error': 'Message is required'}), 400

    msg_lower = user_message.lower()
    assessment_id = context.get('assessmentId', '')

    if any(k in msg_lower for k in ('skill gap', 'gap analysis', 'analyze gaps', 'analyze my skill')):
        gap = get_skill_gap_analysis(user_id, assessment_id, context)
        oa = gap['overall_analysis']
        response = f"## Skill Gap Analysis ({gap['target_role']})\n\n"
        response += f"- **Skills Tracked**: {oa['total_skills_assessed']}\n"
        if oa['overall_score']:
            response += f"- **Current Assessment Score**: {oa['overall_score']}%\n"
        if oa['strong_skills']:
            response += f"- **Strong Skills**: {', '.join(oa['strong_skills'])}\n"
        if oa['skills_needing_improvement']:
            response += f"- **Needs Improvement**: {', '.join(oa['skills_needing_improvement'])}\n"

        if gap['detailed_gaps']:
            response += "\n**Role Readiness Gaps**:\n"
            for g in gap['detailed_gaps']:
                response += f"- **{g['job_role']}**:\n"
                if g['missing_skills']:
                    response += f"  - Missing/Weak Skills: {', '.join(g['missing_skills'])}\n"
                response += f"  - Next Steps: {', '.join(g['what_to_improve'])}\n"

        if gap['recommended_learning_paths']:
            response += "\n**Recommended Upskilling Paths**:\n"
            for p in gap['recommended_learning_paths']:
                response += f"- **{p['skill']}** ({p['time_estimate']}): {', '.join(p['resources'])}\n"

        return jsonify({'response': response})

    bot_response = get_chatbot_response(user_message, context)
    return jsonify({'response': bot_response})


@bp.route('/skill-gap-analysis', methods=['POST'])
def get_skill_gap_analysis_route():
    """Get skill gap analysis for a user"""
    data = request.get_json(force=True, silent=True) or {}
    user_id = data.get('userId', 'anonymous')
    assessment_id = data.get('assessmentId')
    context = data.get('context', {})
    return jsonify(get_skill_gap_analysis(user_id, assessment_id, context))
