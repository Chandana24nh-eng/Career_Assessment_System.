"""
Training Data Generator
This script creates initial training datasets for ML models
"""
import pymongo
import random
from datetime import datetime

def connect_to_mongodb():
    """Connect to MongoDB"""
    try:
        # Use MongoDB connection string from environment or default
        mongo_uri = 'mongodb://localhost:27017/'
        client = pymongo.MongoClient(mongo_uri)
        db = client['career_assessment']
        return db
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        return None

def generate_hr_answers_dataset(db):
    """Generate a dataset for HR answer scoring"""
    collection = db['hr_answers_ml']

    # Clear existing data
    collection.delete_many({})

    # Sample HR questions
    questions = [
        "Describe a time when you had to resolve a conflict with a colleague.",
        "How do you handle working under pressure?",
        "Tell me about a time you demonstrated leadership.",
        "Describe a situation where you had to adapt to a significant change.",
        "How do you prioritize your work when facing multiple deadlines?",
        "Tell me about a time you made a mistake and how you handled it.",
        "How do you approach working with a difficult team member?",
        "Describe a time when you went above and beyond in your job.",
        "How do you handle constructive criticism?",
        "Tell me about a time you had to learn a new skill quickly."
    ]

    # Sample good answers (scored higher)
    good_answers = [
        "I handled conflict by first scheduling a private meeting with my colleague to understand their perspective. I actively listened to their concerns and acknowledged their points. Then I shared my viewpoint and we collaboratively developed a solution that addressed both our needs. This approach not only resolved the immediate issue but also strengthened our working relationship going forward.",
        "When working under pressure, I prioritize tasks by urgency and importance. I create a structured plan with clear milestones and deadlines. I also maintain open communication with my team and stakeholders about progress and any potential roadblocks. Additionally, I take short breaks to maintain focus and prevent burnout.",
        "I demonstrated leadership when our team was falling behind on a critical project. I organized a team meeting to identify the main challenges and facilitated a brainstorming session to generate solutions. I delegated tasks based on team members' strengths and established clear accountability measures. Through regular check-ins and support, we successfully completed the project on time.",
        "When my company implemented a new customer management system, I quickly adapted by attending all training sessions and practicing with the system during my own time. I also created a reference guide for my team and offered to help colleagues who were struggling with the transition. This proactive approach helped ensure a smooth transition for our entire team.",
        "I prioritize work by using the Eisenhower Matrix, categorizing tasks by urgency and importance. I tackle urgent and important tasks first, then schedule important but not urgent tasks. I also communicate with my manager about shifting priorities and ensure that stakeholders are aware of realistic timelines for deliverables."
    ]

    # Sample average answers (medium scores)
    average_answers = [
        "I resolved the conflict by talking to the person directly. We discussed the issue and came up with a solution that worked for both of us. It wasn't too difficult to handle.",
        "I manage pressure by staying organized and making to-do lists. I focus on one task at a time and try to stay calm. Sometimes I take a short walk to clear my head.",
        "I've shown leadership by managing a small project at work. I assigned tasks to team members and made sure everything was completed on time. The project was successful.",
        "When there was a change at work, I just adapted to it like everyone else. I attended the training sessions and learned the new procedures. It was manageable.",
        "I prioritize by doing the most important things first. I look at deadlines and work on whatever is due soonest. I try to stay organized."
    ]

    # Sample poor answers (lower scores)
    poor_answers = [
        "I don't really know how to handle conflicts. I usually just try to avoid them if possible.",
        "Pressure is difficult for me. I get stressed easily and sometimes miss deadlines.",
        "I haven't really had leadership opportunities at my current job.",
        "Change is hard for me. I prefer things to stay the same and it takes me time to adjust.",
        "I'm not sure how I prioritize work. I just do whatever I feel like doing first."
    ]

    # Generate sample data
    documents = []

    for i in range(1000):  # Generate 1000 samples
        question_id = f"Q{random.randint(1, len(questions))}"
        category = "Leadership"  # Simplified for this example

        # Randomly select answer quality
        rand = random.random()
        if rand < 0.5:  # 50% chance of good answer
            answer = random.choice(good_answers)
            score = random.randint(7, 10)
            label = "Good"
        elif rand < 0.8:  # 30% chance of average answer
            answer = random.choice(average_answers)
            score = random.randint(5, 6)
            label = "Average"
        else:  # 20% chance of poor answer
            answer = random.choice(poor_answers)
            score = random.randint(1, 4)
            label = "Poor"

        document = {
            "questionId": question_id,
            "answerText": answer,
            "score": score,
            "label": label,
            "difficulty": random.choice(["Easy", "Medium", "Hard"]),
            "category": category,
            "createdAt": datetime.utcnow()
        }

        documents.append(document)

    # Insert documents
    collection.insert_many(documents)
    print(f"Inserted {len(documents)} HR answer samples into hr_answers_ml collection")

def generate_job_skills_dataset(db):
    """Generate a dataset for job recommendation"""
    collection = db['job_skill_training']

    # Clear existing data
    collection.delete_many({})

    # Define job roles and typical skill sets
    job_skills_map = {
        "Software Engineer": ["Python", "JavaScript", "SQL", "Git", "Agile", "Problem Solving"],
        "Data Scientist": ["Python", "R", "SQL", "Machine Learning", "Statistics", "Data Visualization"],
        "Project Manager": ["Leadership", "Communication", "Risk Management", "Agile", "Budgeting", "Team Coordination"],
        "UX Designer": ["UI Design", "User Research", "Prototyping", "Figma", "User Testing", "Information Architecture"],
        "Backend Developer": ["Java", "Spring", "SQL", "Hibernate", "REST APIs", "Database Design"],
        "Frontend Developer": ["JavaScript", "React", "HTML", "CSS", "TypeScript", "Responsive Design"],
        "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "CI/CD", "Linux", "Monitoring"],
        "Business Analyst": ["Requirements Analysis", "SQL", "Data Analysis", "Process Improvement", "Stakeholder Management", "Documentation"]
    }

    # Generate sample data
    documents = []

    for i in range(2000):  # Generate 2000 samples
        job_role = random.choice(list(job_skills_map.keys()))
        skills = random.sample(job_skills_map[job_role], random.randint(3, 6))

        # Generate scores based on job role requirements
        if "Engineer" in job_role or "Developer" in job_role:
            # Technical roles have higher technical scores
            technical_score = random.randint(70, 95)
            hr_score = random.randint(50, 80)
        elif "Manager" in job_role or "Analyst" in job_role:
            # Managerial roles have higher HR scores
            technical_score = random.randint(50, 75)
            hr_score = random.randint(70, 90)
        else:
            # Other roles have balanced scores
            technical_score = random.randint(60, 85)
            hr_score = random.randint(60, 85)

        document = {
            "skills": skills,
            "technicalScore": technical_score,
            "hrScore": hr_score,
            "jobRole": job_role,
            "experienceLevel": random.choice(["Fresher", "Junior", "Mid", "Senior"]),
            "createdAt": datetime.utcnow()
        }

        documents.append(document)

    # Insert documents
    collection.insert_many(documents)
    print(f"Inserted {len(documents)} job skill samples into job_skill_training collection")

def generate_interview_results_dataset(db):
    """Generate a dataset for interview results"""
    collection = db['interview_results']

    # Clear existing data
    collection.delete_many({})

    # Generate sample data
    documents = []

    for i in range(1500):  # Generate 1500 samples
        mcq_score = random.randint(40, 100)
        coding_score = random.randint(30, 100) if random.choice([True, False]) else None  # Not all roles have coding
        hr_score = random.randint(40, 100)

        # Determine final decision based on scores
        avg_score = (mcq_score + hr_score + (coding_score if coding_score else 70)) / (3 if coding_score else 2)

        if avg_score >= 80:
            final_decision = "Selected"
        elif avg_score >= 65:
            final_decision = "Waitlisted"
        else:
            final_decision = "Rejected"

        document = {
            "userId": f"user_{i}",
            "jobRole": random.choice(["Software Engineer", "Data Scientist", "Project Manager", "UX Designer", "Business Analyst"]),
            "mcqScore": mcq_score,
            "codingScore": coding_score,
            "hrScore": hr_score,
            "finalDecision": final_decision,
            "interviewDate": datetime.utcnow(),
            "technicalSkills": random.sample([
                "Python", "JavaScript", "Java", "SQL", "React", "Node.js", "Machine Learning",
                "Data Analysis", "Cloud Computing", "DevOps"
            ], random.randint(2, 6))
        }

        documents.append(document)

    # Insert documents
    collection.insert_many(documents)
    print(f"Inserted {len(documents)} interview result samples into interview_results collection")

def main():
    print("Connecting to MongoDB...")
    db = connect_to_mongodb()

    if db is None:
        print("Failed to connect to MongoDB. Please ensure MongoDB is running.")
        return

    print("Generating training datasets...")
    generate_hr_answers_dataset(db)
    generate_job_skills_dataset(db)
    generate_interview_results_dataset(db)

    print("Training datasets generated successfully!")

if __name__ == "__main__":
    main()