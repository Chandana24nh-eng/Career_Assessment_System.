import json
import os
import sys
import uuid
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from models.database import db_manager
from models.question_model import Question
from sqlalchemy.orm import Session

def load_questions_from_file(file_path):
    """Load questions from a JSON file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def seed_questions():
    """Seed the database with questions from JSON files"""
    # Get the base directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    questions_dir = os.path.join(base_dir, '..', 'data', 'questions')

    # List of question files to seed
    question_files = [
        'technical_easy.json',
        'technical_medium.json',
        'nontechnical_personality.json',
        'nontechnical_situational.json'
    ]

    db = db_manager.get_db_session()

    try:
        for filename in question_files:
            file_path = os.path.join(questions_dir, filename)
            if os.path.exists(file_path):
                print(f"Loading questions from {filename}...")
                questions_data = load_questions_from_file(file_path)
                track = questions_data.get('track', 'technical')
                difficulty = questions_data.get('difficulty', 'medium')

                for i, q in enumerate(questions_data.get('questions', [])):
                    # Create a new question record
                    question = Question(
                        id=uuid.uuid4(),
                        role='general',  # Default role
                        track=track,
                        round=1 if 'easy' in filename else 2 if 'medium' in filename else 3,
                        type=q.get('type', 'mcq'),
                        difficulty=difficulty,
                        question_text=q.get('question', ''),
                        options=q.get('options', []),
                        canonical_answer={
                            'correct_answer': q.get('correct_answer'),
                            'expected_keywords': q.get('expected_keywords', []),
                            'sample_input': q.get('sample_input'),
                            'sample_output': q.get('sample_output')
                        },
                        eval_strategy='auto' if q.get('type') == 'mcq' else 'hybrid',
                        tags=[q.get('topic', ''), track, difficulty]
                    )

                    db.add(question)

                print(f"Loaded {len(questions_data.get('questions', []))} questions from {filename}")

        # Commit all changes
        db.commit()
        print("Successfully seeded the database with questions!")

    except Exception as e:
        print(f"Error seeding questions: {e}")
        db.rollback()
    finally:
        db_manager.close_db_session(db)

if __name__ == "__main__":
    print("Seeding database with questions...")
    seed_questions()