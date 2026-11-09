from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from .db_config import DatabaseConfig
from .question_model import Base as QuestionBase
from .session_model import Base as SessionBase
import redis
import logging
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        # Create database engine
        self.engine = create_engine(
            DatabaseConfig.get_postgres_url(),
            echo=False,  # Set to True for SQL debugging
            pool_pre_ping=True,
            pool_recycle=300
        )

        # Create session factory
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

        # Create Redis connection
        try:
            self.redis_client = redis.Redis(
                host=DatabaseConfig.REDIS_HOST,
                port=int(DatabaseConfig.REDIS_PORT),
                db=int(DatabaseConfig.REDIS_DB),
                decode_responses=True
            )
            # Test Redis connection
            self.redis_client.ping()
            logger.info("Connected to Redis successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.redis_client = None

    def init_db(self):
        """Initialize database tables"""
        try:
            # Create all tables
            QuestionBase.metadata.create_all(bind=self.engine)
            SessionBase.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {e}")
            raise

    def get_db_session(self):
        """Get a database session"""
        return self.SessionLocal()

    def close_db_session(self, db):
        """Close a database session"""
        try:
            db.close()
        except Exception as e:
            logger.error(f"Error closing database session: {e}")

    def get_redis_client(self):
        """Get Redis client"""
        return self.redis_client

    def test_connections(self):
        """Test database and Redis connections"""
        try:
            # Test database connection
            db = self.get_db_session()
            result = db.execute(text("SELECT 1"))
            db.close()
            logger.info("Database connection test successful")

            # Test Redis connection
            if self.redis_client:
                self.redis_client.ping()
                logger.info("Redis connection test successful")

            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False

# Global database manager instance
db_manager = DatabaseManager()

# Dependency for FastAPI (if needed)
def get_db():
    db = db_manager.get_db_session()
    try:
        yield db
    finally:
        db_manager.close_db_session(db)