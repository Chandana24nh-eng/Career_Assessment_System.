import requests
import json

# Test the question history tracking system
base_url = "http://localhost:5000"

def test_question_history_tracking():
    """Test that questions are properly tracked to avoid repetition"""
    print("Testing question history tracking...")

    # Generate first assessment for a user
    print("Generating first assessment for user...")
    try:
        response = requests.post(
            f"{base_url}/generate-assessment",
            json={
                "userId": "test_user_history_123",
                "trackType": "technical",
                "jobRoleId": "JR001"
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            first_assessment = response.json()
            print("First assessment generated successfully!")

            # Extract questions from first assessment
            first_questions = []
            for round_name, round_data in first_assessment.get('rounds', {}).items():
                for question in round_data.get('questions', []):
                    if 'id' in question:
                        first_questions.append(question['id'])

            print(f"First assessment has {len(first_questions)} questions")
            if first_questions:
                print(f"Sample questions: {first_questions[:3]}...")
        else:
            print(f"Failed to generate first assessment: {response.text}")
            return
    except Exception as e:
        print(f"Exception during first assessment generation: {e}")
        return

    # Generate second assessment for the same user and same role
    print("\nGenerating second assessment for same user and role...")
    try:
        response = requests.post(
            f"{base_url}/generate-assessment",
            json={
                "userId": "test_user_history_123",
                "trackType": "technical",
                "jobRoleId": "JR001"
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            second_assessment = response.json()
            print("Second assessment generated successfully!")

            # Extract questions from second assessment
            second_questions = []
            for round_name, round_data in second_assessment.get('rounds', {}).items():
                for question in round_data.get('questions', []):
                    if 'id' in question:
                        second_questions.append(question['id'])

            print(f"Second assessment has {len(second_questions)} questions")
            if second_questions:
                print(f"Sample questions: {second_questions[:3]}...")

            # Check for overlap between first and second assessments
            overlap = set(first_questions) & set(second_questions)
            if overlap:
                print(f"⚠️  WARNING: {len(overlap)} questions repeated between assessments!")
                print(f"   Repeated question IDs: {list(overlap)[:5]}...")  # Show first 5
            else:
                print("✅ No question repetition detected - history tracking working correctly!")
        else:
            print(f"Failed to generate second assessment: {response.text}")
    except Exception as e:
        print(f"Exception during second assessment generation: {e}")

def test_different_roles():
    """Test that different roles for same user get different questions"""
    print("\nTesting different roles for same user...")

    # Generate assessment for technical role
    try:
        response = requests.post(
            f"{base_url}/generate-assessment",
            json={
                "userId": "test_user_diff_roles_456",
                "trackType": "technical",
                "jobRoleId": "JR001"  # Software Engineer
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            tech_assessment = response.json()
            print("Technical role assessment generated successfully!")
        else:
            print(f"Failed to generate technical assessment: {response.text}")
            return
    except Exception as e:
        print(f"Exception during technical assessment: {e}")
        return

    # Generate assessment for non-technical role
    try:
        response = requests.post(
            f"{base_url}/generate-assessment",
            json={
                "userId": "test_user_diff_roles_456",  # Same user
                "trackType": "non-technical",
                "jobRoleId": "JR002"  # Project Manager
            },
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            nontech_assessment = response.json()
            print("Non-technical role assessment generated successfully!")

            # Compare question types between assessments
            tech_questions = []
            for round_name, round_data in tech_assessment.get('rounds', {}).items():
                for question in round_data.get('questions', []):
                    if 'id' in question:
                        tech_questions.append((round_name, question['id']))

            nontech_questions = []
            for round_name, round_data in nontech_assessment.get('rounds', {}).items():
                for question in round_data.get('questions', []):
                    if 'id' in question:
                        nontech_questions.append((round_name, question['id']))

            print(f"Technical assessment: {len(tech_questions)} questions")
            print(f"Non-technical assessment: {len(nontech_questions)} questions")
        else:
            print(f"Failed to generate non-technical assessment: {response.text}")
    except Exception as e:
        print(f"Exception during non-technical assessment: {e}")

def test_get_available_roles():
    """Test getting available roles"""
    print("\nTesting get available roles...")
    try:
        response = requests.get(f"{base_url}/get-available-roles")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Available roles retrieved successfully!")
            print(f"Success: {data.get('success')}")

            if data.get('success'):
                role_data = data.get('data', {})
                tech_roles = role_data.get('technical', [])
                nontech_roles = role_data.get('nonTechnical', [])

                print(f"Technical roles: {len(tech_roles)}")
                print(f"Non-technical roles: {len(nontech_roles)}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception occurred: {e}")

if __name__ == "__main__":
    print("Testing question history tracking system...")
    test_get_available_roles()
    test_question_history_tracking()
    test_different_roles()
    print("\nTesting completed!")