from sqlalchemy import create_engine, Column, Integer, String, Text, ARRAY, DateTime, ForeignKey, UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class Question(Base):
    __tablename__ = 'questions'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role = Column(String(100), nullable=False)  # e.g. "backend_engineer", "product_manager"
    track = Column(String(50), nullable=False)  # "technical" | "non-technical"
    round = Column(Integer, nullable=False)
    type = Column(String(50), nullable=False)   # "mcq" | "coding" | "situational" | "personality" | "logical"
    difficulty = Column(String(20), nullable=False)  # "easy"|"medium"|"hard"
    question_text = Column(Text, nullable=False)
    options = Column(JSONB)  # for MCQ [{id:'A', text:'...'}]
    canonical_answer = Column(JSONB)  # expected outputs, test cases, keywords
    eval_strategy = Column(String(20))  # "auto"|"manual"|"hybrid"
    tags = Column(ARRAY(String(100)))  # e.g. ['algorithms','dp']
    created_by = Column(UUID(as_uuid=True))
    created_at = Column(DateTime, default=func.now())

    def to_dict(self):
        return {
            'id': str(self.id),
            'role': self.role,
            'track': self.track,
            'round': self.round,
            'type': self.type,
            'difficulty': self.difficulty,
            'question_text': self.question_text,
            'options': self.options,
            'canonical_answer': self.canonical_answer,
            'eval_strategy': self.eval_strategy,
            'tags': self.tags,
            'created_by': str(self.created_by) if self.created_by else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Example canonical_answer for coding:
# {
#   "language": "python",
#   "tests": [
#     {"input": "5", "output": "120"},
#     {"input": "0", "output": "1"}
#   ],
#   "timeout_sec": 3
# }