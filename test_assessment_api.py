import requests
import json

# Test the assessment generation API
base_url = "http://localhost:5000"

def test_get_available_roles():
    """Test getting available job roles"""
    try:
        response = requests.get(f"{base_url}/api/assessment/get-available-roles")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"Error Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_generate_assessment():
    """Test generating an assessment"""
    try:
        payload = {
            "userId": "test_user_123",
            "trackType": "technical",
            "jobRoleId": "JR001",
            "difficultyLevel": "intermediate"
        }

        response = requests.post(f"{base_url}/api/assessment/generate-assessment", json=payload)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"Error Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_get_user_history():
    """Test getting user history"""
    try:
        response = requests.get(f"{base_url}/api/assessment/get-user-history/test_user_123")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"Error Response: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("Testing Assessment API...")
    print("\n1. Testing get-available-roles:")
    test_get_available_roles()

    print("\n2. Testing generate-assessment:")
    test_generate_assessment()

    print("\n3. Testing get-user-history:")
    test_get_user_history()