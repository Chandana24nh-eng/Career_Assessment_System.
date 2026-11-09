import joblib
import json
import numpy as np
import pandas as pd

def demo_job_role_prediction():
    """Demonstrate job role prediction based on skills"""
    print("=== Job Role Prediction Demo ===")

    # Load model and encoder
    try:
        model = joblib.load('ml_models/job_role_predictor_model.pkl')
        encoder = joblib.load('ml_models/job_role_label_encoder.pkl')
        print("✓ Models loaded successfully")
    except Exception as e:
        print(f"✗ Error loading models: {e}")
        return

    # Example: User with Python, JavaScript, and SQL skills
    # This is a simplified example - in reality, you'd have a vector of 300 skills
    print("\nExample: User with Python, JavaScript, and SQL skills")
    print("Note: This is a simplified demo. Real implementation would use 300-element vectors.")

    # For demo purposes, we'll just show how to use the model
    print("To predict a job role:")
    print("1. Create a binary vector of 300 elements (1 = user has skill, 0 = doesn't)")
    print("2. Pass it to model.predict()")
    print("3. Use encoder.inverse_transform() to get the job role name")

def demo_skill_recommendation():
    """Demonstrate skill recommendation based on job role"""
    print("\n=== Skill Recommendation Demo ===")

    # Load job role to skills mapping
    try:
        with open('ml_models/job_role_to_skills.json', 'r') as f:
            job_role_skills = json.load(f)
        print("✓ Skill recommendation mapping loaded successfully")
    except Exception as e:
        print(f"✗ Error loading skill mapping: {e}")
        return

    # Example: Get skills for Software Engineer
    job_role = "Software Engineer"
    if job_role in job_role_skills:
        skills = job_role_skills[job_role]
        print(f"\nSkills required for {job_role}:")
        for i, skill in enumerate(skills[:10], 1):  # Show first 10 skills
            print(f"  {i}. {skill}")
        if len(skills) > 10:
            print(f"  ... and {len(skills) - 10} more skills")
    else:
        print(f"Job role '{job_role}' not found in mapping")

def demo_career_transition():
    """Demonstrate career transition assessment"""
    print("\n=== Career Transition Demo ===")

    # Load model
    try:
        model = joblib.load('ml_models/career_transition_model.pkl')
        print("✓ Career transition model loaded successfully")
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        return

    # Example: Assess transition from Software Engineer to Data Scientist
    print("\nExample: Assessing transition viability")
    similarity_score = 0.65  # 65% skill overlap
    common_skills_count = 12  # 12 shared skills

    try:
        prediction = model.predict([[similarity_score, common_skills_count]])
        probability = model.predict_proba([[similarity_score, common_skills_count]])

        is_viable = bool(prediction[0])
        confidence = probability[0][1] if is_viable else probability[0][0]

        print(f"Transition viability: {'VIABLE' if is_viable else 'NOT RECOMMENDED'}")
        print(f"Confidence level: {confidence:.2%}")
        print(f"Similarity score: {similarity_score}")
        print(f"Common skills: {common_skills_count}")
    except Exception as e:
        print(f"Error making prediction: {e}")

def show_dataset_info():
    """Show information about the datasets"""
    print("=== Dataset Information ===")

    try:
        # Load metadata
        with open('ml_datasets/dataset_metadata.json', 'r') as f:
            metadata = json.load(f)

        print(f"Total Job Roles: {metadata['total_job_roles']}")
        print(f"Total Skills: {metadata['total_skills']}")
        print(f"Job Role-Skill Matrix Shape: {metadata['job_role_skill_matrix_shape']}")
        print(f"Skill Recommendation Records: {metadata['skill_recommendation_rows']}")
        print(f"User Proficiency Records: {metadata['user_proficiency_rows']}")
        print(f"Career Transition Records: {metadata['career_transition_rows']}")
    except Exception as e:
        print(f"Error loading metadata: {e}")

def main():
    """Main demo function"""
    print("Career Assessment System - ML Models Demo")
    print("=" * 50)

    show_dataset_info()
    demo_job_role_prediction()
    demo_skill_recommendation()
    demo_career_transition()

    print("\n" + "=" * 50)
    print("Demo completed!")
    print("\nTo use these models in your application:")
    print("1. Import joblib and json libraries")
    print("2. Load the required models using joblib.load()")
    print("3. Prepare your input data in the correct format")
    print("4. Call model.predict() to get predictions")
    print("5. Use encoders to convert predictions to readable formats")

if __name__ == "__main__":
    main()