"""
Study Plan Routes — CRUD API for Study Plans

These endpoints handle the complete lifecycle of study plans:
    POST   /api/plans/generate       → Generate a new AI study plan
    GET    /api/plans                → List all study plans
    GET    /api/plans/{plan_id}      → Get a specific plan
    PUT    /api/plans/{plan_id}/regenerate → Regenerate schedule
    DELETE /api/plans/{plan_id}      → Delete a plan

=== FastAPI Concepts Demonstrated ===

1. APIRouter:    Groups related endpoints under a common prefix
2. Depends():    Dependency injection (DB sessions, auth)
3. Path params:  Dynamic URL segments like {plan_id}
4. Query params: Optional filters like ?user_id=1
5. Status codes: Proper HTTP status codes for each operation
6. Response models: Pydantic schemas for response validation
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.schemas import (
    StudyPlanRequest,
    StudyPlanResponse,
    StudyPlanListResponse,
    MessageResponse,
)
from app.services.study_plan_service import StudyPlanService
from app.services.auth_service import get_current_user
from app.models.database_models import User
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api/plans",
    tags=["Study Plans"],
)


@router.post(
    "/generate",
    response_model=StudyPlanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate a new AI study plan",
    description=(
        "Runs the full LangGraph AI workflow to generate a personalized study plan. "
        "This includes: topic generation, schedule creation, progress analysis, "
        "conditional routing (recovery vs revision), AI insights, and schedule optimization."
    ),
)
async def generate_study_plan(
    request: StudyPlanRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user),
):
    """
    Generate a new study plan using the AI agent.
    
    This endpoint triggers the complete LangGraph workflow:
    1. Generate syllabus topics for each subject
    2. Create an optimized day-by-day schedule
    3. Analyze progress (0% for new plans)
    4. Route to recovery or revision path
    5. Generate AI insights and recommendations
    6. Apply final schedule adjustments
    
    The entire workflow runs asynchronously and typically
    takes 15-30 seconds depending on the number of subjects.
    
    Authentication is OPTIONAL — unauthenticated users can
    still generate plans, but they won't be linked to an account.
    """
    logger.info(f"📝 Generating study plan: {request.exam_name}")
    
    try:
        service = StudyPlanService(db)
        plan = await service.create_plan(
            exam_name=request.exam_name,
            subjects=request.subjects,
            hours_per_day=request.hours_per_day,
            study_intensity=request.study_intensity,
            user_id=current_user.id if current_user else None,
        )

        logger.info(f"✅ Study plan generated successfully (id={plan.id})")
        return StudyPlanResponse.model_validate(plan)

    except Exception as e:
        logger.error(f"❌ Failed to generate study plan: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate study plan: {str(e)}",
        )


@router.get(
    "",
    response_model=StudyPlanListResponse,
    summary="Get all study plans",
    description="Retrieve all study plans. Optionally filter by user_id.",
)
async def get_all_plans(
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """
    List all study plans.
    
    Supports optional filtering by user_id query parameter:
        GET /api/plans?user_id=1
    """
    service = StudyPlanService(db)
    plans = service.get_all_plans(user_id=user_id)

    return StudyPlanListResponse(
        plans=[StudyPlanResponse.model_validate(p) for p in plans],
        total_count=len(plans),
    )


@router.get(
    "/{plan_id}",
    response_model=StudyPlanResponse,
    summary="Get a study plan by ID",
    description="Retrieve a specific study plan with all its details.",
)
async def get_plan_by_id(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """
    Get a single study plan by its ID.
    
    Returns 404 if the plan doesn't exist.
    """
    service = StudyPlanService(db)
    plan = service.get_plan(plan_id)

    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Study plan with ID {plan_id} not found.",
        )

    return StudyPlanResponse.model_validate(plan)


@router.put(
    "/{plan_id}/regenerate",
    response_model=StudyPlanResponse,
    summary="Regenerate study schedule",
    description=(
        "Re-runs the LangGraph workflow for an existing plan, "
        "incorporating current progress data to create an updated schedule."
    ),
)
async def regenerate_schedule(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """
    Regenerate the schedule for an existing plan.
    
    This re-runs the full AI workflow but with current progress data,
    allowing the schedule to adapt to the student's actual performance.
    Useful when:
    - Student wants to adjust their pace
    - Significant progress has been made
    - Weak subjects have been identified
    """
    logger.info(f"🔄 Regenerating schedule for plan {plan_id}")
    
    try:
        service = StudyPlanService(db)
        plan = await service.regenerate_schedule(plan_id)

        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Study plan with ID {plan_id} not found.",
            )

        return StudyPlanResponse.model_validate(plan)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"❌ Failed to regenerate schedule: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to regenerate schedule: {str(e)}",
        )


@router.delete(
    "/{plan_id}",
    response_model=MessageResponse,
    summary="Delete a study plan",
    description="Delete a study plan and all associated progress logs and insights.",
)
async def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """
    Delete a study plan.
    
    This also deletes all related:
    - Progress logs
    - AI insights
    
    This action is IRREVERSIBLE.
    """
    service = StudyPlanService(db)
    deleted = service.delete_plan(plan_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Study plan with ID {plan_id} not found.",
        )

    logger.info(f"🗑️ Deleted study plan {plan_id}")
    return MessageResponse(
        message=f"Study plan {plan_id} has been deleted successfully.",
        success=True,
    )
