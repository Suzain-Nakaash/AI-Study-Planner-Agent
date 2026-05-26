"""
AI Insights Routes — Generate and Retrieve AI Analysis

These endpoints handle:
    POST /api/insights/{plan_id}/generate → Generate fresh AI insights
    GET  /api/insights/{plan_id}          → Get stored insights for a plan
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import crud
from app.schemas.schemas import AIInsightsResponse, AIInsightsListResponse
from app.services.study_plan_service import StudyPlanService
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api/insights",
    tags=["AI Insights"],
)


@router.post(
    "/{plan_id}/generate",
    response_model=AIInsightsResponse,
    summary="Generate AI insights",
    description=(
        "Generate fresh AI-powered insights for a study plan based on "
        "current progress data. Uses OpenAI to analyze performance and "
        "provide personalized recommendations."
    ),
)
async def generate_insights(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """
    Generate new AI insights for a study plan.
    
    The AI analyzes:
    - Overall progress percentage
    - Completed vs remaining topics
    - Weak subject patterns
    - Score trends
    
    And produces:
    - Detailed performance analysis
    - Weak subject identification
    - Personalized recommendations
    - Study technique tips
    
    This endpoint can be called multiple times — each call
    generates fresh insights and saves them to the database.
    Historical insights are preserved for trend tracking.
    """
    logger.info(f"🧠 Generating AI insights for plan {plan_id}")
    
    try:
        service = StudyPlanService(db)
        result = await service.generate_insights(plan_id)

        return AIInsightsResponse(
            plan_id=result["plan_id"],
            insight_type=result["insight_type"],
            content=result["content"],
            weak_subjects=result.get("weak_subjects", []),
            recommendations=result.get("recommendations", []),
            study_tips=result.get("study_tips", []),
            progress_snapshot=result.get("progress_snapshot"),
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"❌ Failed to generate insights: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate insights: {str(e)}",
        )


@router.get(
    "/{plan_id}",
    response_model=AIInsightsListResponse,
    summary="Get stored insights",
    description="Retrieve all AI insights generated for a specific study plan.",
)
async def get_insights(
    plan_id: int,
    db: Session = Depends(get_db),
):
    """
    Get all stored AI insights for a plan.
    
    Returns insights in reverse chronological order (newest first).
    Each insight includes the progress snapshot at the time it was
    generated, allowing users to see how their analysis has evolved.
    """
    # Verify plan exists
    plan = crud.get_study_plan_by_id(db, plan_id)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Study plan {plan_id} not found.",
        )

    insights = crud.get_ai_insights(db, plan_id)

    return AIInsightsListResponse(
        insights=[
            AIInsightsResponse(
                id=insight.id,
                plan_id=insight.plan_id,
                insight_type=insight.insight_type,
                content=insight.content or "",
                weak_subjects=insight.weak_subjects or [],
                recommendations=insight.recommendations or [],
                study_tips=insight.study_tips or [],
                progress_snapshot=insight.progress_snapshot,
                generated_at=insight.generated_at,
            )
            for insight in insights
        ],
        total_count=len(insights),
    )
