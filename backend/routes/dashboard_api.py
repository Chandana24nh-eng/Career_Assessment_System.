from flask import Blueprint, request, jsonify
from datetime import datetime
import pymongo
import os
import json

bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')

# MongoDB connection
mongo_client = None
db = None

def connect_to_mongodb():
    global mongo_client, db
    try:
        # Use MongoDB connection string from environment or default with short timeout
        mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        mongo_client = pymongo.MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=1500,
            connectTimeoutMS=1500,
        )
        mongo_client.admin.command('ping')
        db = mongo_client['career_assessment']
        return True
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        mongo_client = None
        db = None
        return False

@bp.route('/connect', methods=['POST'])
def connect_db():
    """Test MongoDB connection"""
    success = connect_to_mongodb()
    if success:
        return jsonify({'message': 'Connected to MongoDB successfully'})
    else:
        return jsonify({'error': 'Failed to connect to MongoDB'}), 500

def get_skill_performance_data(user_id):
    """Internal function to get skill performance data without Flask response wrapper"""
    global db
    if db is None:
        connect_to_mongodb()
        if db is None:
            return None, {'error': 'Database connection failed'}

    try:
        # Get user responses
        responses_collection = db['responses']
        user_responses = list(responses_collection.find({'userId': user_id}))

        # Calculate skill performance
        skill_performance = []

        # Group responses by skill
        skill_data = {}
        for response in user_responses:
            skill = response.get('skill', 'unknown')
            if skill not in skill_data:
                skill_data[skill] = {'attempts': 0, 'correct': 0, 'total_score': 0, 'count': 0}

            skill_data[skill]['attempts'] += 1

            # Determine if correct or calculate score
            if 'isCorrect' in response:
                if response['isCorrect']:
                    skill_data[skill]['correct'] += 1
            elif 'score' in response:
                skill_data[skill]['total_score'] += response['score']
                skill_data[skill]['count'] += 1

        # Calculate performance for each skill
        for skill, data in skill_data.items():
            if data['attempts'] > 0:
                if data['count'] > 0:  # Has scores
                    avg_score = data['total_score'] / data['count']
                    percentage = min(100, (avg_score / 10) * 100) if avg_score <= 10 else avg_score
                else:  # Has correct/incorrect
                    percentage = (data['correct'] / data['attempts']) * 100

                # Determine status
                if percentage >= 75:
                    status = "Strength"
                    action = "Maintain"
                elif percentage >= 50:
                    status = "Needs Improvement"
                    action = "Targeted practice"
                else:
                    status = "Weakness"
                    action = "Improve fundamentals"

                # Determine type based on skill name
                skill_type = "Technical" if any(tech in skill.lower() for tech in ['python', 'java', 'sql', 'javascript', 'c++', 'html', 'css', 'react', 'node', 'angular', 'vue', 'spring', 'api', 'database', 'algorithm', 'data']) else "Non-Tech"
                if any(hr in skill.lower() for hr in ['communication', 'leadership', 'aptitude', 'behavioral', 'hr', 'interview', 'scenario', 'voice']):
                    skill_type = "HR"

                skill_performance.append({
                    'skill': skill,
                    'type': skill_type,
                    'attempted': data['attempts'],
                    'correct': data['correct'] if data['count'] == 0 else round(data['total_score'] / data['count'], 2) if data['count'] > 0 else data['correct'],
                    'percentage': round(percentage, 2),
                    'status': status,
                    'action': action
                })

        return {
            'user_id': user_id,
            'skill_performance': skill_performance,
            'last_updated': datetime.utcnow().isoformat()
        }, None
    except Exception as e:
        return None, {'error': str(e)}

@bp.route('/skill-performance/<user_id>', methods=['GET'])
def get_skill_performance(user_id):
    """Get real-time skill performance data (Flask endpoint)"""
    data, error = get_skill_performance_data(user_id)
    if error:
        return jsonify(error), 500
    return jsonify(data)

@bp.route('/job-recommendations/<user_id>', methods=['GET'])
def get_job_recommendations(user_id):
    """Get real-time job recommendations based on skills"""
    global db
    if db is None:
        connect_to_mongodb()
        if db is None:
            return jsonify({'error': 'Database connection failed'}), 500

    try:
        # Get user's skill scores by calling the internal function
        skill_data, error = get_skill_performance_data(user_id)
        if error or skill_data is None:
            return jsonify(error or {'error': 'Failed to get skill data'}), 500

        user_skills = {item['skill']: item['percentage'] for item in skill_data['skill_performance']}

        # Get job requirements (in a real system, this would come from a separate collection)
        # For demo purposes, using sample data
        job_requirements = [
            {
                'job_role': 'Junior Java Developer',
                'requirements': {
                    'java': 0.4,
                    'sql': 0.3,
                    'problem_solving': 0.3
                }
            },
            {
                'job_role': 'Backend Developer',
                'requirements': {
                    'python': 0.3,
                    'sql': 0.3,
                    'api_design': 0.4
                }
            },
            {
                'job_role': 'Full Stack Developer',
                'requirements': {
                    'javascript': 0.3,
                    'python': 0.2,
                    'sql': 0.2,
                    'react': 0.3
                }
            },
            {
                'job_role': 'QA Engineer',
                'requirements': {
                    'aptitude': 0.4,
                    'testing': 0.3,
                    'problem_solving': 0.3
                }
            }
        ]

        job_recommendations = []

        for job in job_requirements:
            total_weight = sum(job['requirements'].values())
            match_score = 0
            eligible = True

            for skill, weight in job['requirements'].items():
                user_skill_score = user_skills.get(skill, 0)
                match_score += (user_skill_score / 100) * weight

            match_percentage = min(100, round((match_score / total_weight) * 100, 2))

            if match_percentage >= 70:
                eligible_status = "✅ Yes"
            elif match_percentage >= 50:
                eligible_status = "⚠️ Partial"
            else:
                eligible_status = "❌ No"

            job_recommendations.append({
                'job_role': job['job_role'],
                'match_percentage': match_percentage,
                'eligible': eligible_status,
                'reason': f"Based on {', '.join(job['requirements'].keys())} skills"
            })

        return jsonify({
            'user_id': user_id,
            'job_recommendations': job_recommendations,
            'last_updated': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/skill-job-gap/<user_id>', methods=['GET'])
def get_skill_job_gap(user_id):
    """Get skill-to-job gap analysis"""
    global db
    if db is None:
        connect_to_mongodb()
        if db is None:
            return jsonify({'error': 'Database connection failed'}), 500

    try:
        # Get user's skill scores by calling the internal function
        skill_data, error = get_skill_performance_data(user_id)
        if error or skill_data is None:
            return jsonify(error or {'error': 'Failed to get skill data'}), 500

        user_skills = {item['skill']: item['percentage'] for item in skill_data['skill_performance']}

        # Get job requirements (same as above for demo)
        job_requirements = [
            {
                'job_role': 'Backend Developer',
                'requirements': {
                    'python': 0.3,
                    'sql': 0.3,
                    'api_design': 0.4
                }
            },
            {
                'job_role': 'Full Stack Developer',
                'requirements': {
                    'javascript': 0.3,
                    'python': 0.2,
                    'sql': 0.2,
                    'react': 0.3
                }
            },
            {
                'job_role': 'Data Analyst',
                'requirements': {
                    'sql': 0.4,
                    'statistics': 0.3,
                    'data_analysis': 0.3
                }
            }
        ]

        skill_gaps = []

        for job in job_requirements:
            missing_skills = []
            improvement_needed = []

            for skill, weight in job['requirements'].items():
                user_skill_score = user_skills.get(skill, 0)
                if user_skill_score < 70:  # Threshold for "needs improvement"
                    missing_skills.append(skill)
                    improvement_needed.append(f"Improve {skill} to 70%+")

            if missing_skills:
                skill_gaps.append({
                    'job_role': job['job_role'],
                    'missing_skills': missing_skills,
                    'what_to_improve': improvement_needed
                })
            else:
                # If no missing skills, this job is a good match
                skill_gaps.append({
                    'job_role': job['job_role'],
                    'missing_skills': [],
                    'what_to_improve': 'Maintain current performance'
                })

        return jsonify({
            'user_id': user_id,
            'skill_gaps': skill_gaps,
            'last_updated': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/update-skill-score', methods=['POST'])
def update_skill_score():
    """Update skill score when a question is answered"""
    global db
    if db is None:
        connect_to_mongodb()
        if db is None:
            return jsonify({'error': 'Database connection failed'}), 500

    try:
        data = request.get_json()
        user_id = data.get('userId')
        skill = data.get('skill')
        question_id = data.get('questionId')
        is_correct = data.get('isCorrect', False)
        score = data.get('score', 0)

        if not user_id or not skill:
            return jsonify({'error': 'userId and skill are required'}), 400

        # Store the response
        responses_collection = db['responses']
        response_doc = {
            'userId': user_id,
            'skill': skill,
            'questionId': question_id,
            'isCorrect': is_correct,
            'score': score,
            'timestamp': datetime.utcnow().isoformat()
        }

        responses_collection.insert_one(response_doc)

        # In a real system, this would trigger recalculation of skill scores and job matches
        # For now, we'll just return success

        return jsonify({
            'message': 'Skill score updated successfully',
            'responseId': str(response_doc['_id'])
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/refresh-dashboard/<user_id>', methods=['GET'])
def refresh_dashboard(user_id):
    """Get all dashboard data at once"""
    try:
        # Get each component separately using internal functions
        skill_data, skill_error = get_skill_performance_data(user_id)
        if skill_error:
            return jsonify(skill_error), 500

        # Get job recommendations
        job_data, job_error = get_job_recommendations_internal(user_id)
        if job_error:
            return jsonify(job_error), 500

        # Get skill gaps
        gap_data, gap_error = get_skill_gap_internal(user_id)
        if gap_error:
            return jsonify(gap_error), 500

        return jsonify({
            'skill_performance': skill_data,
            'job_recommendations': job_data,
            'skill_gaps': gap_data,
            'last_updated': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_job_recommendations_internal(user_id):
    """Internal function to get job recommendations data without Flask response wrapper"""
    global db
    if db is None:
        connect_to_mongodb()
        if db is None:
            return None, {'error': 'Database connection failed'}

    try:
        # Get user's skill scores by calling the internal function
        skill_data, error = get_skill_performance_data(user_id)
        if error or skill_data is None:
            return None, error

        user_skills = {item['skill']: item['percentage'] for item in skill_data['skill_performance']}

        # Get job requirements (in a real system, this would come from a separate collection)
        # For demo purposes, using sample data
        job_requirements = [
            {
                'job_role': 'Junior Java Developer',
                'requirements': {
                    'java': 0.4,
                    'sql': 0.3,
                    'problem_solving': 0.3
                }
            },
            {
                'job_role': 'Backend Developer',
                'requirements': {
                    'python': 0.3,
                    'sql': 0.3,
                    'api_design': 0.4
                }
            },
            {
                'job_role': 'Full Stack Developer',
                'requirements': {
                    'javascript': 0.3,
                    'python': 0.2,
                    'sql': 0.2,
                    'react': 0.3
                }
            },
            {
                'job_role': 'QA Engineer',
                'requirements': {
                    'aptitude': 0.4,
                    'testing': 0.3,
                    'problem_solving': 0.3
                }
            }
        ]

        job_recommendations = []

        for job in job_requirements:
            total_weight = sum(job['requirements'].values())
            match_score = 0
            eligible = True

            for skill, weight in job['requirements'].items():
                user_skill_score = user_skills.get(skill, 0)
                match_score += (user_skill_score / 100) * weight

            match_percentage = min(100, round((match_score / total_weight) * 100, 2))

            if match_percentage >= 70:
                eligible_status = "✅ Yes"
            elif match_percentage >= 50:
                eligible_status = "⚠️ Partial"
            else:
                eligible_status = "❌ No"

            job_recommendations.append({
                'job_role': job['job_role'],
                'match_percentage': match_percentage,
                'eligible': eligible_status,
                'reason': f"Based on {', '.join(job['requirements'].keys())} skills"
            })

        return {
            'user_id': user_id,
            'job_recommendations': job_recommendations,
            'last_updated': datetime.utcnow().isoformat()
        }, None
    except Exception as e:
        return None, {'error': str(e)}

def get_skill_gap_internal(user_id):
    """Internal function to get skill gap data without Flask response wrapper"""
    global db
    if db is None:
        connect_to_mongodb()
        if db is None:
            return None, {'error': 'Database connection failed'}

    try:
        # Get user's skill scores by calling the internal function
        skill_data, error = get_skill_performance_data(user_id)
        if error or skill_data is None:
            return None, error

        user_skills = {item['skill']: item['percentage'] for item in skill_data['skill_performance']}

        # Get job requirements (same as above for demo)
        job_requirements = [
            {
                'job_role': 'Backend Developer',
                'requirements': {
                    'python': 0.3,
                    'sql': 0.3,
                    'api_design': 0.4
                }
            },
            {
                'job_role': 'Full Stack Developer',
                'requirements': {
                    'javascript': 0.3,
                    'python': 0.2,
                    'sql': 0.2,
                    'react': 0.3
                }
            },
            {
                'job_role': 'Data Analyst',
                'requirements': {
                    'sql': 0.4,
                    'statistics': 0.3,
                    'data_analysis': 0.3
                }
            }
        ]

        skill_gaps = []

        for job in job_requirements:
            missing_skills = []
            improvement_needed = []

            for skill, weight in job['requirements'].items():
                user_skill_score = user_skills.get(skill, 0)
                if user_skill_score < 70:  # Threshold for "needs improvement"
                    missing_skills.append(skill)
                    improvement_needed.append(f"Improve {skill} to 70%+")

            if missing_skills:
                skill_gaps.append({
                    'job_role': job['job_role'],
                    'missing_skills': missing_skills,
                    'what_to_improve': improvement_needed
                })
            else:
                # If no missing skills, this job is a good match
                skill_gaps.append({
                    'job_role': job['job_role'],
                    'missing_skills': [],
                    'what_to_improve': 'Maintain current performance'
                })

        return {
            'user_id': user_id,
            'skill_gaps': skill_gaps,
            'last_updated': datetime.utcnow().isoformat()
        }, None
    except Exception as e:
        return None, {'error': str(e)}