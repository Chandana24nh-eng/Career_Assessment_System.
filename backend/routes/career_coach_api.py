from flask import Blueprint, jsonify, request
import requests
import json
import os

bp = Blueprint('career_coach', __name__, url_prefix='/api/career-coach')

ML_SERVICE_URL = "http://localhost:5006"
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load_roles():
    roles = []
    for fname, cat in (("technical.json", "technical"), ("non_technical.json", "non-technical")):
        fpath = os.path.join(PROJECT_ROOT, "data", "job_roles", fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                for r in json.load(f).get("roles", []):
                    r_copy = dict(r)
                    r_copy.setdefault("category", cat)
                    roles.append(r_copy)
        except Exception:
            pass
    return roles


def _fallback_analyze_job_role(job_role):
    roles = _load_roles()
    q = job_role.strip().lower()
    matched = [r for r in roles if q in r.get("job_role_name", "").lower() or r.get("job_role_name", "").lower() in q]
    exact = next((r for r in roles if r.get("job_role_name", "").lower() == q), matched[0] if matched else None)

    if not exact:
        is_nontech = any(k in q for k in ("manager", "hr", "marketing", "sales", "business", "finance", "operations", "recruiter"))
        req = ["Communication", "Leadership", "Problem Solving", "Strategic Planning"] if is_nontech else ["Python", "SQL", "System Design", "Algorithms"]
        return {
            "success": True,
            "job_role": job_role,
            "category": "non-technical" if is_nontech else "technical",
            "required_skills": req,
            "total_skills": len(req),
            "suggested_track": "Non-Technical" if is_nontech else "Technical",
            "job_matches": [
                {"role": job_role, "match_percentage": 85, "missing_skills": req[:3]},
                {"role": f"Senior {job_role}", "match_percentage": 75, "missing_skills": ["Leadership", "Architecture"] if not is_nontech else ["Executive Strategy", "Stakeholder Management"]},
            ],
            "message": f"Key skills recommended for {job_role}: {', '.join(req)}."
        }

    req_pretty = [s.replace("_", " ").title() for s in exact.get("required_skills", [])]
    job_matches = []
    for r in matched[:5]:
        r_skills = [s.replace("_", " ").title() for s in r.get("required_skills", [])]
        pct = 90 if r["job_role_name"].lower() == q else 75
        job_matches.append({
            "role": r["job_role_name"],
            "match_percentage": pct,
            "missing_skills": r_skills[:4],
        })

    return {
        "success": True,
        "job_role": exact["job_role_name"],
        "category": exact.get("category", "technical"),
        "required_skills": req_pretty,
        "total_skills": len(req_pretty),
        "suggested_track": "Non-Technical" if exact.get("category") == "non-technical" else "Technical",
        "job_matches": job_matches,
        "message": f"{exact['job_role_name']} requires {len(req_pretty)} core skills including {', '.join(req_pretty[:5])}."
    }


def _fallback_analyze_skills(skills):
    if isinstance(skills, str):
        skills = [s.strip() for s in skills.split(",") if s.strip()]
    user_norm = {str(s).strip().lower().replace(" ", "_") for s in skills if str(s).strip()}
    roles = _load_roles()

    summary = {}
    for sk in skills:
        sk_norm = str(sk).strip().lower().replace(" ", "_")
        matching_jobs = [r["job_role_name"] for r in roles if sk_norm in [x.lower() for x in r.get("required_skills", [])]]
        summary[sk.strip()] = {"job_count": len(matching_jobs), "jobs": matching_jobs[:5]}

    job_matches = []
    for r in roles:
        req = [x.lower() for x in r.get("required_skills", [])]
        if not req:
            continue
        inter = [x for x in req if x in user_norm]
        if inter:
            pct = int(round((len(inter) / len(req)) * 100))
            missing = [x.replace("_", " ").title() for x in req if x not in user_norm]
            job_matches.append({
                "role": r["job_role_name"],
                "match_percentage": pct,
                "missing_skills": missing[:4],
            })
    job_matches.sort(key=lambda x: x["match_percentage"], reverse=True)

    return {
        "success": True,
        "skill_analysis": {"summary": summary},
        "job_matches": job_matches[:8],
        "message": f"Analyzed {len(skills)} skill(s) across {len(roles)} job roles."
    }


def _fallback_chat(message, context):
    from .chatbot_api import get_chatbot_response, get_skill_gap_analysis
    msg_lower = (message or "").lower()
    if "skill gap" in msg_lower or "gap" in msg_lower:
        gap = get_skill_gap_analysis("user", (context or {}).get("assessmentId"), context)
        oa = gap["overall_analysis"]
        text = f"Skill Gap Summary for {gap['target_role']}:\n"
        if oa.get("overall_score"):
            text += f"• Assessment Score: {oa['overall_score']}%\n"
        if oa.get("strong_skills"):
            text += f"• Strong Skills: {', '.join(oa['strong_skills'])}\n"
        if oa.get("skills_needing_improvement"):
            text += f"• Needs Improvement: {', '.join(oa['skills_needing_improvement'])}\n"
        for g in gap.get("detailed_gaps", []):
            text += f"• Missing for {g['job_role']}: {', '.join(g['missing_skills']) or 'None'}\n"
        return {"success": True, "response": text, "message": text}

    # Incorporate assessmentResults summary if passed from CareerCoachDashboardChatbot
    ar = (context or {}).get("assessmentResults")
    if ar and any(w in msg_lower for w in ("score", "did i do", "performance", "improve", "result", "weak", "strong")):
        text = (
            f"Assessment Performance ({ar.get('jobRole') or 'Your Assessment'}):\n"
            f"• Overall Score: {ar.get('overallScore', 0)}% ({ar.get('correctAnswers', 0)}/{ar.get('totalQuestions', 0)} correct)\n"
        )
        if ar.get("strongAreas"):
            text += f"• Strong Levels: {', '.join(ar['strongAreas'])}\n"
        if ar.get("weakAreas"):
            text += f"• Focus Areas: {', '.join(ar['weakAreas'])}\n"
        text += "\nTip: Review missed questions in 'View My Answers' and follow your Technical Upskilling Plan!"
        return {"success": True, "response": text, "message": text}

    reply = get_chatbot_response(message, context)
    return {"success": True, "response": reply, "message": reply}


@bp.route('/analyze-job-role', methods=['POST'])
def analyze_job_role():
    """Analyze a job role and return required skills"""
    data = request.get_json(force=True, silent=True) or {}
    job_role = data.get('job_role')
    if not job_role:
        return jsonify({"error": "job_role is required"}), 400

    try:
        ml_response = requests.post(f"{ML_SERVICE_URL}/analyze_job_role", json={"job_role": job_role}, timeout=1.5)
        if ml_response.status_code == 200:
            return jsonify(ml_response.json())
    except Exception:
        pass

    return jsonify(_fallback_analyze_job_role(job_role))


@bp.route('/analyze-skills', methods=['POST'])
def analyze_skills():
    """Analyze skills and find related job roles"""
    data = request.get_json(force=True, silent=True) or {}
    skills = data.get('skills')
    if not skills:
        return jsonify({"error": "skills is required"}), 400

    try:
        ml_response = requests.post(f"{ML_SERVICE_URL}/analyze_skills", json={"skills": skills}, timeout=1.5)
        if ml_response.status_code == 200:
            return jsonify(ml_response.json())
    except Exception:
        pass

    return jsonify(_fallback_analyze_skills(skills))


@bp.route('/analyze-resume', methods=['POST'])
def analyze_resume():
    """Analyze a resume text and extract skills/jobs"""
    data = request.get_json(force=True, silent=True) or {}
    resume_text = data.get('resume_text')
    if not resume_text:
        return jsonify({"error": "resume_text is required"}), 400

    try:
        ml_response = requests.post(f"{ML_SERVICE_URL}/analyze_resume", json={"resume_text": resume_text}, timeout=1.5)
        if ml_response.status_code == 200:
            return jsonify(ml_response.json())
    except Exception:
        pass

    from .resume_api import extract_skills_from_text, match_job_roles
    skills = extract_skills_from_text(resume_text)
    matches = match_job_roles(skills)
    return jsonify({
        "success": True,
        "extracted_skills": skills,
        "skill_count": len(skills),
        "potential_jobs": [{"job_role_name": m["role"], "match_percentage": m["match_percentage"]} for m in matches],
    })


@bp.route('/chat', methods=['POST'])
def chat():
    """Chat with the career coach"""
    data = request.get_json(force=True, silent=True) or {}
    message = data.get('message')
    session_id = data.get('session_id')
    context = data.get('context', {})

    if not message:
        return jsonify({"error": "message is required"}), 400

    try:
        ml_response = requests.post(
            f"{ML_SERVICE_URL}/chat",
            json={"message": message, "session_id": session_id, "context": context},
            timeout=1.5
        )
        if ml_response.status_code == 200:
            res = ml_response.json()
            if "response" not in res and "message" in res:
                res["response"] = res["message"]
            return jsonify(res)
    except Exception:
        pass

    return jsonify(_fallback_chat(message, context))


@bp.route('/health', methods=['GET'])
def health():
    """Health check for the career coach API"""
    try:
        response = requests.get(f"{ML_SERVICE_URL}/health", timeout=1.5)
        if response.status_code == 200:
            return jsonify({"status": "healthy", "ml_service_status": "reachable"})
    except Exception:
        pass
    return jsonify({"status": "healthy", "ml_service_status": "in-process-fallback"})
