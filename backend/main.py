import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    # Configure CORS to allow all origins for development
    CORS(app, origins="*",
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization"],
         supports_credentials=True)

    # Load configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key')

    # Register blueprints
    from routes import categories_api, jobroles_api, skills_api, questions_api
    from routes import submit_api, analysis_api, recommendation_api, chatbot_api, auth_api
    from routes import coding_tasks_api, soft_skills_api, questions_assessment
    from routes import code_execution_api, interview_api, interview_service, voice_assessment
    from routes import resume_api, ml_services_api, dashboard_api, hr_api, assessment_api, career_coach_api  # Add assessment API import

    app.register_blueprint(categories_api.bp)
    app.register_blueprint(jobroles_api.bp)
    app.register_blueprint(skills_api.bp)
    app.register_blueprint(questions_api.bp)
    app.register_blueprint(submit_api.bp)
    app.register_blueprint(analysis_api.bp)
    app.register_blueprint(recommendation_api.bp)
    app.register_blueprint(chatbot_api.bp)
    app.register_blueprint(auth_api.bp)
    app.register_blueprint(coding_tasks_api.bp)
    app.register_blueprint(soft_skills_api.bp)
    app.register_blueprint(questions_assessment.bp)
    app.register_blueprint(code_execution_api.bp)
    app.register_blueprint(interview_api.bp)
    app.register_blueprint(interview_service.bp)
    app.register_blueprint(resume_api.bp)  # Add resume API blueprint
    app.register_blueprint(ml_services_api.bp)  # Add ML services API blueprint
    app.register_blueprint(dashboard_api.bp)  # Add dashboard API blueprint
    app.register_blueprint(hr_api.bp)  # Add HR API blueprint
    app.register_blueprint(assessment_api.bp)  # Add assessment API blueprint
    app.register_blueprint(voice_assessment.bp)  # Add voice assessment API blueprint
    app.register_blueprint(career_coach_api.bp)  # Add career coach API blueprint


    @app.route('/')
    def index():
        return {'message': 'Career Assessment System API'}

    return app

if __name__ == '__main__':
    app = create_app()
    print("Starting Career Assessment System backend server...")
    print("Server will run on http://localhost:5000")
    print("Note: MongoDB connection might fail if MongoDB is not installed")
    app.run(debug=True, port=5000, host='0.0.0.0')