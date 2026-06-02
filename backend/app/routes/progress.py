"""
Progress Routes — Track Study Progress and Streaks

These endpoints handle:
    POST /api/progress/update          → Log a completed topic
    GET  /api/progress/{plan_id}       → Get progress details for a plan
    GET  /api/progress/{plan_id}/streak → Get study streak information
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import crud
from app.schemas.schemas import (
    ProgressUpdate,
    ProgressResponse,
    ProgressDetailResponse,
    StreakResponse,
)
from app.services.study_plan_service import StudyPlanService
from app.services.auth_service import get_current_user
from app.models.database_models import User
from app.utils.helpers import calculate_study_streak
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api/progress",
    tags=["Progress Tracking"],
)


@router.post(
    "/update",
    response_model=ProgressResponse,
    summary="Log study progress",
    description=(
        "Record that a student has studied a topic. "
        "Updates progress metrics and study streak."
    ),
)
async def update_progress(
    progress: ProgressUpdate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    """
    Log progress for a specific topic.

    When a student finishes studying a topic, this endpoint:
    1. Creates a progress log entry with score and time
    2. Updates the plan's completion count and percentage
    3. Updates the user's study streak (if authenticated)

    Example request:
        POST /api/progress/update
        {
            "plan_id": 1,
            "subject": "Mathematics",
            "topic": "Quadratic Equations",
            "completed": true,
            "score": 75.0,
            "time_spent_minutes": 45,
            "difficulty_rating": 3
        }
    """
    logger.info(
        f"📝 Logging progress: {progress.topic} (plan={progress.plan_id})")

    try:
        service = StudyPlanService(db)
        result = await service.update_progress(
            plan_id=progress.plan_id,
            subject=progress.subject,
            topic=progress.topic,
            completed=progress.completed,
            score=progress.score,
            time_spent_minutes=progress.time_spent_minutes,
            notes=progress.notes,
            difficulty_rating=progress.difficulty_rating,
            user_id=current_user.id if current_user else None,
        )

        return ProgressResponse(
            message=f"Progress logged for '{progress.topic}' ✅",
            plan_id=result["plan_id"],
            progress_percentage=result["progress_percentage"],
            completed_count=result["completed_count"],
            total_topics=result["total_topics"],
            study_streak=result.get("study_streak"),
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"❌ Failed to log progress: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log progress: {str(e)}",
        )


@router.get(
    "/{plan_id}",
    response_model=ProgressDetailResponse,
    summary="Get progress details",
    description="Get detailed progress information for a study plan.",
)
async def get_progress_details(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """
    Get comprehensive progress details for a plan.

    Returns:
    - Overall progress percentage
    - List of completed topics
    - Identified weak subjects
    - Full progress log history
    """
    plan = crud.get_study_plan_by_id(db, plan_id)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Study plan {plan_id} not found.",
        )

    completed_topics = crud.get_completed_topics(db, plan_id)
    weak_subjects = crud.get_weak_subjects(db, plan_id)
    logs = crud.get_progress_logs(db, plan_id)

    return ProgressDetailResponse(
        plan_id=plan.id,
        progress_percentage=plan.progress_percentage,
        completed_count=plan.completed_count,
        total_topics=plan.total_topics,
        completed_topics=completed_topics,
        weak_subjects=weak_subjects,
        logs=[
            {
                "id": log.id,
                "subject": log.subject,
                "topic": log.topic,
                "completed": log.completed,
                "score": log.score,
                "time_spent_minutes": log.time_spent_minutes,
                "difficulty_rating": log.difficulty_rating,
                "logged_at": str(log.logged_at),
            }
            for log in logs
        ],
    )


@router.get(
    "/{plan_id}/streak",
    response_model=StreakResponse,
    summary="Get study streak info",
    description="Get the current study streak status for the plan's user.",
)
async def get_study_streak(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    """
    Get study streak information.

    The streak tracks consecutive days of study activity.
    Returns the current streak count and status:
    - "active": Studied today
    - "at_risk": Didn't study today, but streak is still saveable
    - "broken": Streak was broken
    """
    # Check if user is authenticated for streak data
    if current_user:
        streak_data = calculate_study_streak(
            last_study_date=current_user.last_study_date,
            current_streak=current_user.study_streak,
        )
        return StreakResponse(
            current_streak=streak_data["current_streak"],
            longest_streak=current_user.longest_streak,
            last_study_date=str(
                current_user.last_study_date) if current_user.last_study_date else None,
            streak_status=streak_data["streak_status"],
        )

    # For unauthenticated users, return minimal info
    return StreakResponse(
        current_streak=0,
        longest_streak=0,
        last_study_date=None,
        streak_status="broken",
    )
