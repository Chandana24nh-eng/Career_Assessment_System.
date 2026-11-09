import requests
import json

def test_backend():
    """Test the backend API endpoints"""
    base_url = "http://localhost:5000/api"

    # Test categories endpoint
    print("Testing categories endpoint...")
    try:
        response = requests.get(f"{base_url}/categories")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

    # Test job roles endpoint
    print("\nTesting job roles endpoint...")
    try:
        response = requests.get(f"{base_url}/jobRoles?category=Technical")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

    # Test skills endpoint
    print("\nTesting skills endpoint...")
    try:
        response = requests.get(f"{base_url}/skills?jobRole=Software Engineer")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_backend()