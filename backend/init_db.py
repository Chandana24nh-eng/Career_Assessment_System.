import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models.database import db_manager

def init_database():
    """Initialize the database tables"""
    print("Initializing database tables...")
    try:
        db_manager.init_db()
        print("Database tables created successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")

if __name__ == "__main__":
    init_database()