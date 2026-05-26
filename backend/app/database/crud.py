"""
CRUD Operations — Database Create, Read, Update, Delete Functions

This module provides reusable database operations for all models.
Each function handles a specific database operation and can be
used by any service or route handler.

Design Pattern:
    - Each function takes a `db: Session` parameter (injected by FastAPI)
    - Functions return ORM model instances or None
    - All writes require explicit `db.commit()` for transaction control
    - Functions are organized by model (User, StudyPlan, etc.)

Usage:
    from app.database.crud import create_study_plan
    
    plan = create_study_plan(db, plan_data)
"""

from datetime import datetime, date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.database_models import User, StudyPlan, ProgressLog, AIInsight
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ============================================================
# USER CRUD OPERATIONS
# ============================================================

def create_user(db: Session, username: str, email: str, hashed_password: str) -> User:
    """Create a new user account."""
    user = User(
        username=username,
        email=email,
        hashed_password=hashed_password,
    )
    db.add(user)
    db.commit()
    db.refresh(user)  # Reload from DB to get auto-generated fields (id, created_at)
    logger.info(f"Created new user: {username} (id={user.id})")
    return user


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Find a user by their username."""
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Find a user by their email address."""
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Find a user by their ID."""
    return db.query(User).filter(User.id == user_id).first()


def update_study_streak(db: Session, user_id: int) -> User:
    """
    Update the user's study streak.
    
    Logic:
    - If last_study_date is yesterday → increment streak
    - If last_study_date is today → no change (already studied today)
    - If last_study_date is older → reset streak to 1
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")
    
    today = date.today()
    
    if user.last_study_date is None:
        # First time studying
        user.study_streak = 1
    elif user.last_study_date == today:
        # Already studied today — no change
        pass
    elif (today - user.last_study_date).days == 1:
        # Studied yesterday — increment streak! 🔥
        user.study_streak += 1
    else:
        # Missed a day — reset streak
        user.study_streak = 1
    
    # Update longest streak record
    if user.study_streak > user.longest_streak:
        user.longest_streak = user.study_streak
    
    user.last_study_date = today
    db.commit()
    db.refresh(user)
    logger.info(f"Updated streak for user {user_id}: {user.study_streak} days")
    return user


# ============================================================
# STUDY PLAN CRUD OPERATIONS
# ============================================================

def create_study_plan(
    db: Session,
    exam_name: str,
    subjects: list[str],
    hours_per_day: float,
    study_intensity: str,
    syllabus: dict | None = None,
    schedule: list[dict] | None = None,
    user_id: int | None = None,
) -> StudyPlan:
    """
    Create a new study plan in the database.
    
    The syllabus and schedule may be None initially and filled in
    after the LangGraph workflow completes.
    """
    # Count total topics from syllabus if available
    total_topics = 0
    if syllabus:
        for subject_topics in syllabus.values():
            total_topics += len(subject_topics)
    
    plan = StudyPlan(
        user_id=user_id,
        exam_name=exam_name,
        subjects=subjects,
        hours_per_day=hours_per_day,
        study_intensity=study_intensity,
        syllabus=syllabus,
        schedule=schedule,
        total_topics=total_topics,
        status="active",
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    logger.info(f"Created study plan: {exam_name} (id={plan.id}, topics={total_topics})")
    return plan


def get_study_plan_by_id(db: Session, plan_id: int) -> Optional[StudyPlan]:
    """Get a single study plan by ID."""
    return db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()


def get_all_study_plans(db: Session, user_id: int | None = None) -> list[StudyPlan]:
    """
    Get all study plans, optionally filtered by user.
    Returns plans ordered by creation date (newest first).
    """
    query = db.query(StudyPlan)
    if user_id is not None:
        query = query.filter(StudyPlan.user_id == user_id)
    return query.order_by(StudyPlan.created_at.desc()).all()


def update_study_plan(
    db: Session,
    plan_id: int,
    syllabus: dict | None = None,
    schedule: list[dict] | None = None,
    progress_percentage: float | None = None,
    status: str | None = None,
) -> Optional[StudyPlan]:
    """Update specific fields of a study plan."""
    plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not plan:
        return None
    
    if syllabus is not None:
        plan.syllabus = syllabus
        # Recalculate total topics
        total = sum(len(topics) for topics in syllabus.values())
        plan.total_topics = total
    
    if schedule is not None:
        plan.schedule = schedule
    
    if progress_percentage is not None:
        plan.progress_percentage = progress_percentage
    
    if status is not None:
        plan.status = status
    
    plan.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(plan)
    logger.info(f"Updated study plan {plan_id}")
    return plan


def delete_study_plan(db: Session, plan_id: int) -> bool:
    """
    Delete a study plan and all related records.
    
    Thanks to cascade="all, delete-orphan" in the model,
    all related ProgressLogs and AIInsights are automatically deleted.
    """
    plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
    if not plan:
        return False
    
    db.delete(plan)
    db.commit()
    logger.info(f"Deleted study plan {plan_id}")
    return True


# ============================================================
# PROGRESS LOG CRUD OPERATIONS
# ============================================================

def create_progress_log(
    db: Session,
    plan_id: int,
    subject: str,
    topic: str,
    completed: bool = True,
    score: float | None = None,
    time_spent_minutes: int = 0,
    notes: str | None = None,
    difficulty_rating: int | None = None,
) -> ProgressLog:
    """Log progress for a specific topic."""
    log = ProgressLog(
        plan_id=plan_id,
        subject=subject,
        topic=topic,
        completed=completed,
        score=score,
        time_spent_minutes=time_spent_minutes,
        notes=notes,
        difficulty_rating=difficulty_rating,
    )
    db.add(log)
    
    # Update the plan's completion count if topic is completed
    if completed:
        plan = db.query(StudyPlan).filter(StudyPlan.id == plan_id).first()
        if plan:
            plan.completed_count += 1
            if plan.total_topics > 0:
                plan.progress_percentage = round(
                    (plan.completed_count / plan.total_topics) * 100, 1
                )
            plan.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(log)
    logger.info(f"Logged progress: {topic} (plan={plan_id}, completed={completed})")
    return log


def get_progress_logs(db: Session, plan_id: int) -> list[ProgressLog]:
    """Get all progress logs for a study plan."""
    return (
        db.query(ProgressLog)
        .filter(ProgressLog.plan_id == plan_id)
        .order_by(ProgressLog.logged_at.desc())
        .all()
    )


def get_completed_topics(db: Session, plan_id: int) -> list[str]:
    """Get a list of all completed topic names for a plan."""
    logs = (
        db.query(ProgressLog.topic)
        .filter(ProgressLog.plan_id == plan_id, ProgressLog.completed == True)
        .all()
    )
    return [log.topic for log in logs]


def get_weak_subjects(db: Session, plan_id: int, threshold: float = 60.0) -> list[str]:
    """
    Identify weak subjects based on average scores below the threshold.
    
    A subject is "weak" if the average score across all its completed
    topics is below the threshold (default: 60%).
    """
    from sqlalchemy import func
    
    results = (
        db.query(
            ProgressLog.subject,
            func.avg(ProgressLog.score).label("avg_score")
        )
        .filter(
            ProgressLog.plan_id == plan_id,
            ProgressLog.completed == True,
            ProgressLog.score.isnot(None)
        )
        .group_by(ProgressLog.subject)
        .all()
    )
    
    weak = [r.subject for r in results if r.avg_score and r.avg_score < threshold]
    logger.info(f"Weak subjects for plan {plan_id}: {weak}")
    return weak


# ============================================================
# AI INSIGHT CRUD OPERATIONS
# ============================================================

def save_ai_insight(
    db: Session,
    plan_id: int,
    insight_type: str,
    content: str,
    weak_subjects: list[str] | None = None,
    recommendations: list[str] | None = None,
    study_tips: list[str] | None = None,
    progress_snapshot: float | None = None,
) -> AIInsight:
    """Save an AI-generated insight to the database."""
    insight = AIInsight(
        plan_id=plan_id,
        insight_type=insight_type,
        content=content,
        weak_subjects=weak_subjects,
        recommendations=recommendations,
        study_tips=study_tips,
        progress_snapshot=progress_snapshot,
    )
    db.add(insight)
    db.commit()
    db.refresh(insight)
    logger.info(f"Saved AI insight: type={insight_type} (plan={plan_id})")
    return insight


def get_ai_insights(db: Session, plan_id: int) -> list[AIInsight]:
    """Get all AI insights for a study plan, newest first."""
    return (
        db.query(AIInsight)
        .filter(AIInsight.plan_id == plan_id)
        .order_by(AIInsight.generated_at.desc())
        .all()
    )


def get_latest_insight(db: Session, plan_id: int) -> Optional[AIInsight]:
    """Get the most recent AI insight for a study plan."""
    return (
        db.query(AIInsight)
        .filter(AIInsight.plan_id == plan_id)
        .order_by(AIInsight.generated_at.desc())
        .first()
    )
