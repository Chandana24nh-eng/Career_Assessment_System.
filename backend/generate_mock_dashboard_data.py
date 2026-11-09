"""
Mock data generator for testing real-time dashboard
"""
import pymongo
import random
from datetime import datetime

def connect_to_mongodb():
    try:
        # Use MongoDB connection string from environment or default
        mongo_uri = 'mongodb://localhost:27017/'
        client = pymongo.MongoClient(mongo_uri)
        db = client['career_assessment']
        return db
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        return None

def generate_mock_responses(user_id, num_responses=50):
    """Generate mock responses for testing the dashboard"""
    db = connect_to_mongodb()
    if db is None:
        return False

    responses_collection = db['responses']

    # Clear existing responses for this user
    responses_collection.delete_many({'userId': user_id})

    # Define some sample skills
    skills = [
        'python', 'java', 'sql', 'javascript', 'react', 'communication',
        'problem_solving', 'aptitude', 'html', 'css', 'nodejs', 'angular'
    ]

    responses = []
    for i in range(num_responses):
        skill = random.choice(skills)

        # Generate different types of scores based on skill type
        if skill in ['communication', 'aptitude', 'problem_solving']:
            # HR skills - scored 0-10
            score = round(random.uniform(4, 9), 2)
            is_correct = None
        else:
            # Technical skills - binary or score
            if random.choice([True, False]):
                is_correct = random.choice([True, False])
                score = 10 if is_correct else 0
            else:
                score = round(random.uniform(3, 10), 2)
                is_correct = None

        response_doc = {
            'userId': user_id,
            'skill': skill,
            'questionId': f'Q{i+1:03d}',
            'isCorrect': is_correct,
            'score': score,
            'timestamp': datetime.utcnow().isoformat()
        }

        responses.append(response_doc)

    # Insert all responses
    responses_collection.insert_many(responses)
    print(f"Generated {len(responses)} mock responses for user {user_id}")
    return True

if __name__ == "__main__":
    # Generate mock data for testing
    user_id = "test_user_001"
    success = generate_mock_responses(user_id, 50)

    if success:
        print("Mock data generated successfully!")
        print(f"Run the backend server and visit http://localhost:5000/api/dashboard/refresh-dashboard/{user_id} to see the dashboard data")
    else:
        print("Failed to generate mock data")