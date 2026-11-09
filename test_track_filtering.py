import requests
import json

# Test the assessment generation API with track filtering
base_url = "http://localhost:5000"

def test_technical_track():
    """Test generating assessment for technical track"""
    print("Testing technical track assessment generation...")
    try:
        response = requests.post(
            f"{base_url}/generate-assessment",
            json={
                "userId": "test_user_tech_123",
                "trackType": "technical",
                "jobRoleId": "JR001"
            },
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Technical track assessment generated successfully!")
            print(f"Assessment ID: {data.get('assessment_id')}")
            print(f"Track Type: {data.get('track_type')}")
            print(f"Job Role: {data.get('job_role_name')}")

            rounds = data.get('rounds', {})
            for round_name, round_data in rounds.items():
                question_count = round_data.get('question_count', 0)
                print(f"  {round_name} round: {question_count} questions")

                # Check if coding round has questions for technical track
                if round_name == 'coding':
                    if question_count > 0:
                        print(f"    ✓ Coding round has {question_count} questions (expected for technical track)")
                    else:
                        print(f"    ⚠ Coding round has 0 questions (unexpected for technical track)")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception occurred: {e}")

def test_non_technical_track():
    """Test generating assessment for non-technical track"""
    print("\nTesting non-technical track assessment generation...")
    try:
        response = requests.post(
            f"{base_url}/generate-assessment",
            json={
                "userId": "test_user_nontech_456",
                "trackType": "non-technical",
                "jobRoleId": "JR002"
            },
            headers={"Content-Type": "application/json"}
        )
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print("Non-technical track assessment generated successfully!")
            print(f"Assessment ID: {data.get('assessment_id')}")
            print(f"Track Type: {data.get('track_type')}")
            print(f"Job Role: {data.get('job_role_name')}")

            rounds = data.get('rounds', {})
            for round_name, round_data in rounds.items():
                question_count = round_data.get('question_count', 0)
                print(f"  {round_name} round: {question_count} questions")

                # Check if coding round has no questions for non-technical track
                if round_name == 'coding':
                    if question_count == 0:
                        print(f"    ✓ Coding round has 0 questions (expected for non-technical track)")
                    else:
                        print(f"    ✗ Coding round has {question_count} questions (should be 0 for non-technical track)")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception occurred: {e}")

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
    print("Testing track-based filtering in assessment system...")
    test_get_available_roles()
    test_technical_track()
    test_non_technical_track()
    print("\nTesting completed!")