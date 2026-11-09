import uuid
import json
import logging
import os
from datetime import datetime
from typing import Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InterviewController:

    def __init__(self):
        # Initialize fallback storage
        self.sessions = {}

        # Try to import database models
        try:
            from models.database import db_manager
            from models.question_model import Question
            from models.session_model import InterviewSession, SessionAnswer

            self.db_manager = db_manager
            self.Question = Question
            self.InterviewSession = InterviewSession
            self.SessionAnswer = SessionAnswer

            self.db_available = True

            logger.info("Database connection established")

        except Exception as e:
            logger.warning(
                f"Database not available: {e}, using fallback data"
            )
            self.db_available = False

    # ============================================================
    # START INTERVIEW
    # ============================================================

    def start_interview(
        self,
        user_id: str,
        role: str,
        track: str
    ) -> dict:

        if self.db_available:

            db = None

            try:

                db = self.db_manager.get_db_session()

                # Create new session
                session = self.InterviewSession(
                    user_id=uuid.uuid4(),
                    role=role,
                    track=track,
                    current_round=1,
                    scores={}
                )

                db.add(session)
                db.commit()
                db.refresh(session)

                logger.info(
                    f"Started new interview session "
                    f"{session.session_id} for user {user_id}"
                )

                return {
                    "session_id": str(session.session_id),
                    "user_id": str(session.user_id),
                    "role": session.role,
                    "track": session.track,
                    "current_round": session.current_round,
                    "message": "Interview session started successfully"
                }

            except Exception as e:

                logger.error(
                    f"Error starting interview: {e}"
                )

                if db:
                    db.rollback()

                raise

            finally:

                if db:
                    self.db_manager.close_db_session(db)

        else:

            # Fallback implementation
            session_id = str(uuid.uuid4())

            logger.info(
                f"Started new interview session "
                f"{session_id} for user {user_id} "
                f"(fallback mode)"
            )

            self.sessions[session_id] = {
                "session_id": session_id,
                "user_id": user_id,
                "role": role,
                "track": track,
                "current_round": 1,
                "scores": {},
                "answers": {}
            }

            return {
                "session_id": session_id,
                "user_id": user_id,
                "role": role,
                "track": track,
                "current_round": 1,
                "message": "Interview session started successfully (fallback mode)"
            }

    # ============================================================
    # GET QUESTION
    # ============================================================

    def get_question(
        self,
        session_id: str,
        round_num: Optional[int] = None
    ) -> dict:

        if self.db_available:

            db = None

            try:

                from sqlalchemy import and_, func

                db = self.db_manager.get_db_session()

                # Get session
                session = db.query(
                    self.InterviewSession
                ).filter(
                    self.InterviewSession.session_id
                    == uuid.UUID(session_id)
                ).first()

                if not session:
                    raise ValueError("Session not found")

                # Determine round
                target_round = (
                    round_num
                    if round_num is not None
                    else session.current_round
                )

                # ------------------------------------------------
                # FIRST: Search by role + track + round
                # ------------------------------------------------

                question = db.query(
                    self.Question
                ).filter(
                    and_(
                        self.Question.role == session.role,
                        self.Question.track == session.track,
                        self.Question.round == target_round
                    )
                ).order_by(
                    func.random()
                ).first()

                # ------------------------------------------------
                # SECOND: Search by track + round
                # ------------------------------------------------

                if not question:

                    question = db.query(
                        self.Question
                    ).filter(
                        and_(
                            self.Question.track == session.track,
                            self.Question.round == target_round
                        )
                    ).order_by(
                        func.random()
                    ).first()

                # ------------------------------------------------
                # QUESTION NOT FOUND
                # ------------------------------------------------

                if not question:

                    logger.warning(
                        f"No database question found for "
                        f"role={session.role}, "
                        f"track={session.track}, "
                        f"round={target_round}"
                    )

                    return {
                        "message": "No questions available for this round"
                    }

                logger.info(
                    f"Retrieved question {question.id} "
                    f"for session {session_id}"
                )

                return question.to_dict()

            except Exception as e:

                logger.error(
                    f"Error getting question: {e}"
                )

                raise

            finally:

                if db:
                    self.db_manager.close_db_session(db)

        else:

            # ====================================================
            # FALLBACK JSON IMPLEMENTATION
            # ====================================================

            try:

                if session_id not in self.sessions:
                    raise ValueError("Session not found")

                session = self.sessions[session_id]

                target_round = (
                    round_num
                    if round_num is not None
                    else session["current_round"]
                )

                base_path = os.path.dirname(
                    os.path.dirname(
                        os.path.abspath(__file__)
                    )
                )

                questions_file = None

                # ------------------------------------------------
                # TECHNICAL TRACK
                # ------------------------------------------------

                if session["track"] == "technical":

                    if target_round == 1:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "technical_easy.json"
                        )

                    elif target_round == 2:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "technical_medium.json"
                        )

                    elif target_round == 3:

                        # Coding round
                        import random

                        coding_languages = [
                            "python",
                            "javascript",
                            "java"
                        ]

                        language = random.choice(
                            coding_languages
                        )

                        coding_file = os.path.join(
                            base_path,
                            "data",
                            "coding_tasks",
                            f"{language}.json"
                        )

                        if os.path.exists(coding_file):

                            with open(
                                coding_file,
                                "r",
                                encoding="utf-8"
                            ) as f:

                                data = json.load(f)

                            tasks = data.get(
                                "tasks",
                                []
                            )

                            if tasks:

                                task = random.choice(
                                    tasks
                                )

                                return {
                                    "id": str(uuid.uuid4()),
                                    "role": session["role"],
                                    "track": session["track"],
                                    "round": target_round,
                                    "type": "coding",
                                    "difficulty": task.get(
                                        "difficulty",
                                        "medium"
                                    ),
                                    "question_text": task.get(
                                        "description",
                                        ""
                                    ),
                                    "title": task.get(
                                        "title",
                                        ""
                                    ),
                                    "function_template": task.get(
                                        "function_template",
                                        ""
                                    ),
                                    "test_cases": task.get(
                                        "testCases",
                                        {}
                                    ),
                                    "language": language,
                                    "canonical_answer": {},
                                    "eval_strategy": "auto",
                                    "tags": [
                                        language,
                                        session["track"],
                                        task.get(
                                            "difficulty",
                                            "medium"
                                        )
                                    ],
                                    "created_by": None,
                                    "created_at": datetime.now().isoformat()
                                }

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "technical_medium.json"
                        )

                    elif target_round == 4:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "technical_hr.json"
                        )

                    else:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "technical_hr.json"
                        )

                # ------------------------------------------------
                # NON-TECHNICAL TRACK
                # ------------------------------------------------

                else:

                    if target_round == 1:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "nontechnical_personality.json"
                        )

                    elif target_round == 2:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "nontechnical_situational.json"
                        )

                    elif target_round == 3:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "hr_round.json"
                        )

                    else:

                        questions_file = os.path.join(
                            base_path,
                            "data",
                            "questions",
                            "hr_round.json"
                        )

                # ------------------------------------------------
                # LOAD JSON
                # ------------------------------------------------

                if os.path.exists(questions_file):

                    with open(
                        questions_file,
                        "r",
                        encoding="utf-8"
                    ) as f:

                        data = json.load(f)

                    questions = data.get(
                        "questions",
                        []
                    )

                    if questions:

                        import random

                        question = random.choice(
                            questions
                        )

                        return {
                            "id": str(uuid.uuid4()),
                            "role": session["role"],
                            "track": session["track"],
                            "round": target_round,
                            "type": question.get(
                                "type",
                                "mcq"
                            ),
                            "difficulty": data.get(
                                "difficulty",
                                "medium"
                            ),
                            "question_text": question.get(
                                "question",
                                ""
                            ),
                            "options": question.get(
                                "options",
                                []
                            ),
                            "canonical_answer": {
                                "correct_answer": question.get(
                                    "correct_answer"
                                ),
                                "expected_keywords": question.get(
                                    "expected_keywords",
                                    []
                                ),
                                "sample_input": question.get(
                                    "sample_input"
                                ),
                                "sample_output": question.get(
                                    "sample_output"
                                )
                            },
                            "eval_strategy": (
                                "auto"
                                if question.get("type") == "mcq"
                                else "hybrid"
                            ),
                            "tags": [
                                question.get(
                                    "topic",
                                    ""
                                ),
                                session["track"],
                                data.get(
                                    "difficulty",
                                    "medium"
                                )
                            ],
                            "created_by": None,
                            "created_at": datetime.now().isoformat()
                        }

                return {
                    "message": "No questions available for this round"
                }

            except Exception as e:

                logger.error(
                    f"Error getting question in fallback mode: {e}"
                )

                return {
                    "message": "No questions available for this round"
                }

    # ============================================================
    # SUBMIT ANSWER
    # ============================================================

    def submit_answer(
        self,
        session_id: str,
        question_id: str,
        answer: str,
        metadata: Optional[dict] = None
    ) -> dict:

        if self.db_available:

            db = None

            try:

                db = self.db_manager.get_db_session()

                # IMPORTANT:
                # Use the REAL session_id and question_id.
                # Do NOT generate new UUIDs here.

                answer_record = self.SessionAnswer(
                    session_id=uuid.UUID(session_id),
                    question_id=uuid.UUID(question_id),
                    answer=answer,
                    answer_metadata=metadata or {}
                )

                db.add(answer_record)
                db.commit()
                db.refresh(answer_record)

                logger.info(
                    f"Submitted answer for question "
                    f"{question_id} in session {session_id}"
                )

                return {
                    "answer_id": str(answer_record.id),
                    "message": "Answer submitted successfully"
                }

            except Exception as e:

                logger.error(
                    f"Error submitting answer: {e}"
                )

                if db:
                    db.rollback()

                raise

            finally:

                if db:
                    self.db_manager.close_db_session(db)

        else:

            # Fallback implementation

            if session_id not in self.sessions:
                raise ValueError("Session not found")

            if "answers" not in self.sessions[session_id]:
                self.sessions[session_id]["answers"] = {}

            answer_id = str(uuid.uuid4())

            self.sessions[session_id]["answers"][answer_id] = {
                "question_id": question_id,
                "answer": answer,
                "metadata": metadata or {}
            }

            logger.info(
                f"Submitted answer for question "
                f"{question_id} in session {session_id} "
                f"(fallback mode)"
            )

            return {
                "answer_id": answer_id,
                "message": "Answer submitted successfully (fallback mode)"
            }

    # ============================================================
    # SUBMIT HR ANSWER
    # ============================================================

    def submit_hr_answer(
        self,
        session_id: str,
        question_id: str,
        answer_text: str,
        word_count: int,
        time_taken: int,
        audio_url: Optional[str] = None,
        audio_duration: Optional[int] = None
    ) -> dict:

        metadata = {
            "word_count": word_count,
            "time_taken": time_taken,
            "answer_type": "hr"
        }

        if audio_url:

            metadata["audio_url"] = audio_url
            metadata["audio_duration"] = audio_duration

        return self.submit_answer(
            session_id,
            question_id,
            answer_text,
            metadata
        )

    # ============================================================
    # EVALUATE ROUND
    # ============================================================

    def evaluate_round(
        self,
        session_id: str,
        round_num: int
    ) -> dict:

        if self.db_available:

            db = None

            try:

                from sqlalchemy import and_, update

                db = self.db_manager.get_db_session()

                # ------------------------------------------------
                # GET SESSION
                # ------------------------------------------------

                session = db.query(
                    self.InterviewSession
                ).filter(
                    self.InterviewSession.session_id
                    == uuid.UUID(session_id)
                ).first()

                if not session:
                    raise ValueError(
                        "Session not found"
                    )

                # ------------------------------------------------
                # GET ANSWERS FOR THIS ROUND
                # ------------------------------------------------

                answers = db.query(
                    self.SessionAnswer
                ).join(
                    self.Question
                ).filter(
                    and_(
                        self.SessionAnswer.session_id
                        == uuid.UUID(session_id),

                        self.Question.round
                        == round_num
                    )
                ).all()

                # ------------------------------------------------
                # CALCULATE ACTUAL SCORE
                # ------------------------------------------------

                total_score = 0
                attempted = 0
                correct = 0
                incorrect = 0

                for answer_record in answers:

                    question = db.query(
                        self.Question
                    ).filter(
                        self.Question.id
                        == answer_record.question_id
                    ).first()

                    if not question:
                        continue

                    attempted += 1

                    # --------------------------------------------
                    # MCQ EVALUATION
                    # --------------------------------------------

                    if question.type == "mcq":

                        canonical = (
                            question.canonical_answer
                            or {}
                        )

                        correct_answer = canonical.get(
                            "correct_answer"
                        )

                        user_answer = (
                            answer_record.answer
                            if answer_record.answer
                            is not None
                            else ""
                        )

                        correct_text = str(
                            correct_answer
                            or ""
                        ).strip().lower()

                        user_text = str(
                            user_answer
                        ).strip().lower()

                        if (
                            correct_text
                            and user_text
                            == correct_text
                        ):

                            correct += 1
                            total_score += 100

                        else:

                            incorrect += 1

                    # --------------------------------------------
                    # CODING / OTHER QUESTIONS
                    # --------------------------------------------

                    else:

                        # Current implementation does not
                        # automatically grade these questions.
                        # They are counted as attempted.

                        incorrect += 1

                # ------------------------------------------------
                # FINAL ROUND SCORE
                # ------------------------------------------------

                if attempted > 0:

                    round_score = (
                        correct / attempted
                    ) * 100

                else:

                    round_score = 0

                # ------------------------------------------------
                # SAVE SCORE
                # ------------------------------------------------

                scores = session.scores or {}

                # Convert SQLAlchemy JSON value to dict
                if not isinstance(scores, dict):
                    scores = dict(scores)

                scores[
                    f"round{round_num}"
                ] = round(
                    round_score,
                    2
                )

                # ------------------------------------------------
                # UPDATE DATABASE
                # ------------------------------------------------

                stmt = update(
                    self.InterviewSession
                ).where(
                    self.InterviewSession.session_id
                    == uuid.UUID(session_id)
                ).values(
                    current_round=round_num + 1,
                    scores=scores
                )

                db.execute(stmt)

                db.commit()

                logger.info(
                    f"Evaluated round {round_num} "
                    f"for session {session_id}: "
                    f"{correct}/{attempted} correct "
                    f"({round_score:.2f}%)"
                )

                return {
                    "session_id": str(
                        session.session_id
                    ),
                    "round": round_num,
                    "score": round(
                        round_score,
                        2
                    ),
                    "total_questions": len(answers),
                    "attempted": attempted,
                    "correct": correct,
                    "incorrect": incorrect,
                    "message": "Round evaluated successfully"
                }

            except Exception as e:

                logger.error(
                    f"Error evaluating round: {e}"
                )

                if db:
                    db.rollback()

                raise

            finally:

                if db:
                    self.db_manager.close_db_session(db)

        else:

            # ====================================================
            # FALLBACK EVALUATION
            # ====================================================

            if session_id not in self.sessions:
                raise ValueError(
                    "Session not found"
                )

            session = self.sessions[session_id]

            answers = session.get(
                "answers",
                {}
            )

            attempted = len(answers)

            # Fallback cannot reliably evaluate
            # JSON-generated questions because the
            # question objects are not persisted.

            round_score = 0

            session["scores"][
                f"round{round_num}"
            ] = round_score

            session[
                "current_round"
            ] = round_num + 1

            logger.info(
                f"Evaluated round {round_num} "
                f"for session {session_id} "
                f"(fallback mode)"
            )

            return {
                "session_id": session_id,
                "round": round_num,
                "score": round_score,
                "total_questions": attempted,
                "attempted": attempted,
                "correct": 0,
                "incorrect": attempted,
                "message": (
                    "Round evaluated successfully "
                    "(fallback mode)"
                )
            }

    # ============================================================
    # GET RESULTS
    # ============================================================

    def get_results(
        self,
        session_id: str
    ) -> dict:

        if self.db_available:

            db = None

            try:

                db = self.db_manager.get_db_session()

                # ------------------------------------------------
                # GET SESSION
                # ------------------------------------------------

                session = db.query(
                    self.InterviewSession
                ).filter(
                    self.InterviewSession.session_id
                    == uuid.UUID(session_id)
                ).first()

                if not session:
                    raise ValueError(
                        "Session not found"
                    )

                # ------------------------------------------------
                # GET SCORES
                # ------------------------------------------------

                scores = session.scores

                if (
                    scores is None
                    or not isinstance(scores, dict)
                ):

                    scores = {}

                else:

                    scores = dict(scores)

                # ------------------------------------------------
                # CALCULATE OVERALL SCORE
                # ------------------------------------------------

                valid_scores = []

                for score in scores.values():

                    try:

                        valid_scores.append(
                            float(score)
                        )

                    except (
                        TypeError,
                        ValueError
                    ):

                        continue

                if valid_scores:

                    overall_score = (
                        sum(valid_scores)
                        / len(valid_scores)
                    )

                else:

                    overall_score = 0

                # ------------------------------------------------
                # GET TRACK
                # ------------------------------------------------

                track = (
                    str(session.track)
                    if session.track
                    else "technical"
                )

                # ------------------------------------------------
                # STRENGTHS / WEAKNESSES
                # ------------------------------------------------

                if track == "technical":

                    strengths = [
                        "Problem Solving",
                        "Technical Knowledge"
                    ]

                    weaknesses = [
                        "Communication",
                        "Time Management"
                    ]

                else:

                    strengths = [
                        "Communication",
                        "Teamwork"
                    ]

                    weaknesses = [
                        "Technical Depth",
                        "Problem Solving"
                    ]

                # ------------------------------------------------
                # CREATED DATE
                # ------------------------------------------------

                try:

                    created_at = (
                        session.created_at.isoformat()
                        if session.created_at
                        else datetime.now().isoformat()
                    )

                except Exception:

                    created_at = (
                        datetime.now().isoformat()
                    )

                # ------------------------------------------------
                # FINAL RESPONSE
                # ------------------------------------------------

                return {
                    "session_id": str(
                        session.session_id
                    ),

                    "user_id": (
                        str(session.user_id)
                        if hasattr(
                            session,
                            "user_id"
                        )
                        and session.user_id
                        else session_id
                    ),

                    "role": (
                        str(session.role)
                        if hasattr(
                            session,
                            "role"
                        )
                        and session.role
                        else "general"
                    ),

                    "track": track,

                    "scores": scores,

                    "overall_score": round(
                        overall_score,
                        2
                    ),

                    "strengths": strengths[:3],

                    "weaknesses": weaknesses[:3],

                    "recommendation": (
                        f"You are well-suited for "
                        f"{session.role if session.role else 'general'} "
                        f"roles."
                    ),

                    "created_at": created_at
                }

            except Exception as e:

                logger.error(
                    f"Error getting results: {e}"
                )

                raise

            finally:

                if db:
                    self.db_manager.close_db_session(db)

        else:

            # ====================================================
            # FALLBACK RESULTS
            # ====================================================

            if session_id not in self.sessions:

                raise ValueError(
                    "Session not found"
                )

            session = self.sessions[session_id]

            scores = session.get(
                "scores",
                {}
            )

            valid_scores = []

            for score in scores.values():

                try:

                    valid_scores.append(
                        float(score)
                    )

                except (
                    TypeError,
                    ValueError
                ):

                    continue

            if valid_scores:

                overall_score = (
                    sum(valid_scores)
                    / len(valid_scores)
                )

            else:

                overall_score = 0

            if session["track"] == "technical":

                strengths = [
                    "Problem Solving",
                    "Technical Knowledge"
                ]

                weaknesses = [
                    "Communication",
                    "Time Management"
                ]

            else:

                strengths = [
                    "Communication",
                    "Teamwork"
                ]

                weaknesses = [
                    "Technical Depth",
                    "Problem Solving"
                ]

            return {
                "session_id": session_id,
                "user_id": session["user_id"],
                "role": session["role"],
                "track": session["track"],
                "scores": scores,
                "overall_score": round(
                    overall_score,
                    2
                ),
                "strengths": strengths[:3],
                "weaknesses": weaknesses[:3],
                "recommendation": (
                    f"You are well-suited for "
                    f"{session['role']} roles."
                ),
                "created_at": (
                    datetime.now().isoformat()
                )
            }


# ================================================================
# GLOBAL CONTROLLER INSTANCE
# ================================================================

interview_controller = InterviewController()