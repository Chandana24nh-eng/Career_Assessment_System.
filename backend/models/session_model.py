from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from .question_model import Base
import uuid


class InterviewSession(Base):
    __tablename__ = 'interview_sessions'

    session_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)
    role = Column(String(100), nullable=False)  # e.g. "backend_engineer", "product_manager"
    track = Column(String(50), nullable=False)  # "technical" | "non-technical"
    current_round = Column(Integer, default=1)
    scores = Column(JSONB)  # {"round1": 8, "round2": 7.5, ...}
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {
            'session_id': str(self.session_id),
            'user_id': str(self.user_id),
            'role': self.role,
            'track': self.track,
            'current_round': self.current_round,
            'scores': self.scores,
            'created_at': self.created_at.isoformat() if self.created_at is not None else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at is not None else None
        }

class SessionAnswer(Base):
    __tablename__ = 'session_answers'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey('interview_sessions.session_id'), nullable=False)
    question_id = Column(UUID(as_uuid=True), ForeignKey('questions.id'), nullable=False)
    answer = Column(Text)  # The candidate's answer
    answer_metadata = Column(JSONB)  # Additional metadata like time taken, code language, etc.
    created_at = Column(DateTime, default=func.now())

    def to_dict(self):
        return {
            'id': str(self.id),
            'session_id': str(self.session_id),
            'question_id': str(self.question_id),
            'answer': self.answer,
            'answer_metadata': self.answer_metadata,
            'created_at': self.created_at.isoformat() if self.created_at is not None else None
        }

class UserQuestionHistory(Base):
    __tablename__ = 'user_question_history'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=False)  # Store as string for compatibility with assessment system
    question_id = Column(String(100), nullable=False)  # Store question ID as string to match JSON files
    job_role_id = Column(String(100), nullable=False)  # Store job role ID as string
    attempt_id = Column(UUID(as_uuid=True), nullable=False)  # Assessment ID from assessment generation
    timestamp = Column(DateTime, default=func.now())
    reuse_allowed_after_days = Column(Integer, default=90)  # Default 90-day cooldown period

    def to_dict(self):
        return {
            'id': str(self.id),
            'user_id': str(self.user_id),
            'question_id': self.question_id,
            'job_role_id': self.job_role_id,
            'attempt_id': str(self.attempt_id),
            'timestamp': self.timestamp.isoformat() if self.timestamp is not None else None,
            'reuse_allowed_after_days': self.reuse_allowed_after_days
        }