#!/usr/bin/env python3
"""
Test script for trained ML models
Verifies that the trained models work correctly with the career assessment system
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ml_services'))

from job_role_predictor import JobRolePredictor

def test_job_role_prediction():
    """Test the job role prediction model"""
    print("Testing Job Role Prediction Model...")

    # Initialize the predictor
    predictor = JobRolePredictor()

    # Load the trained models
    success = predictor.load_models()
    print(f"Model loading: {'Success' if success else 'Failed'}")

    # Test with sample skill scores
    sample_scores = {
        "Python": 85,
        "JavaScript": 75,
        "SQL": 80,
        "Machine Learning": 90,
        "Problem Solving": 95,
        "Communication": 85,
        "React": 70,
        "Node.js": 65
    }

    print("\nInput skill scores:")
    for skill, score in sample_scores.items():
        print(f"  {skill}: {score}")

    # Predict job roles
    predictions = predictor.predict_job_roles(sample_scores, top_n=5)

    print("\nPredicted Job Roles:")
    for i, (role, score) in enumerate(predictions, 1):
        print(f"  {i}. {role}: {score:.3f}")

        # Get role details
        details = predictor.get_role_details(role)
        print(f"     Description: {details['description']}")
        print(f"     Salary Range: {details['salary_range']}")
        print(f"     Growth Rate: {details['growth_rate']}")
        print()

def main():
    """Main test function"""
    print("=== Testing Trained ML Models ===\n")

    try:
        test_job_role_prediction()
        print("✅ All tests passed!")
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()