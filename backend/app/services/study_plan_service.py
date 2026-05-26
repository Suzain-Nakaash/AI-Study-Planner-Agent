"""
Study Plan Service — Business Logic Orchestration

This service layer sits between the API routes and the data/AI layers.
It orchestrates:
    - Running the LangGraph workflow
    - Saving results to the database
    - Loading and formatting data for API responses
    - Coordinating progress updates across models

Design Pattern: Service Layer
    Routes handle HTTP concerns (requests, responses, status codes)
    Services handle business logic (validation, orchestration, data flow)
    This separation makes both layers easier to test and maintain.

Usage:
    from app.services.study_plan_service import StudyPlanService
    
    service = StudyPlanService(db)
    plan = await service.create_plan(request_data)
"""

from typing import Optional

from sqlalchemy.orm import Session

from app.database import crud
from app.graphs.study_planner_graph import run_study_planner_graph
from app.models.database_models import StudyPlan
from app.services.ai_service import AIService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class StudyPlanService:
    """
    Orchestrates study plan operations.
    
    This service connects the FastAPI routes to the LangGraph workflow
    and database, handling the complete lifecycle of a study plan:
    
        1. Create: Run AI workflow → Save to DB
        2. Read: Load from DB → Format for response
        3. Update: Log progress → Recalculate metrics
        4. Delete: Remove plan and related data
    """

    def __init__(self, db: Session):
        """
        Initialize with a database session.
        
        Args:
            db: SQLAlchemy session (injected by FastAPI).
        """
        self.db = db

    async def create_plan(
        self,
        exam_name: str,
        subjects: list[str],
        hours_per_day: float,
        study_intensity: str,
        user_id: Optional[int] = None,
    ) -> StudyPlan:
        """
        Create a new study plan by running the full LangGraph workflow.
        
        Steps:
            1. Run the AI workflow (generate topics → schedule → insights)
            2. Save the generated plan to the database
            3. Save AI insights to the database
            4. Return the complete plan object
        
        Args:
            exam_name: Name of the exam.
            subjects: List of subjects.
            hours_per_day: Daily study hours.
            study_intensity: "low", "medium", or "high".
            user_id: Optional user ID for authenticated users.
        
        Returns:
            The created StudyPlan database object.
        """
        logger.info(f"Creating study plan for: {exam_name}")

        # ---- Step 1: Run the LangGraph workflow ----
        # This executes the full AI pipeline:
        # generate_topics → create_schedule → analyze_progress → 
        # recovery/revision → generate_insights → adjust_schedule
        result = await run_study_planner_graph(
            exam_name=exam_name,
            subjects=subjects,
            hours_per_day=hours_per_day,
            study_intensity=study_intensity,
        )

        # ---- Step 2: Save the plan to the database ----
        plan = crud.create_study_plan(
            db=self.db,
            exam_name=exam_name,
            subjects=subjects,
            hours_per_day=hours_per_day,
            study_intensity=study_intensity,
            syllabus=result.get("syllabus", {}),
            schedule=result.get("generated_schedule", []),
            user_id=user_id,
        )

        # ---- Step 3: Save AI insights ----
        if result.get("ai_insights"):
            crud.save_ai_insight(
                db=self.db,
                plan_id=plan.id,
                insight_type="initial",
                content=result.get("ai_insights", ""),
                weak_subjects=result.get("weak_subjects", []),
                recommendations=result.get("recommendations", []),
                study_tips=result.get("study_tips", []),
                progress_snapshot=result.get("progress_percentage", 0),
            )

        logger.info(f"✅ Study plan created successfully (id={plan.id})")
        return plan

    def get_plan(self, plan_id: int) -> Optional[StudyPlan]:
        """
        Get a study plan by ID.
        
        Args:
            plan_id: The plan's database ID.
        
        Returns:
            StudyPlan object or None if not found.
        """
        return crud.get_study_plan_by_id(self.db, plan_id)

    def get_all_plans(self, user_id: Optional[int] = None) -> list[StudyPlan]:
        """
        Get all study plans, optionally filtered by user.
        
        Args:
            user_id: Optional user filter.
        
        Returns:
            List of StudyPlan objects.
        """
        return crud.get_all_study_plans(self.db, user_id)

    async def update_progress(
        self,
        plan_id: int,
        subject: str,
        topic: str,
        completed: bool = True,
        score: Optional[float] = None,
        time_spent_minutes: int = 0,
        notes: Optional[str] = None,
        difficulty_rating: Optional[int] = None,
        user_id: Optional[int] = None,
    ) -> dict:
        """
        Log study progress for a topic.
        
        This method:
        1. Creates a progress log entry
        2. Updates the plan's completion metrics
        3. Updates the user's study streak (if authenticated)
        4. Returns the updated progress summary
        """
        # Verify plan exists
        plan = crud.get_study_plan_by_id(self.db, plan_id)
        if not plan:
            raise ValueError(f"Study plan {plan_id} not found")

        # Create progress log
        log = crud.create_progress_log(
            db=self.db,
            plan_id=plan_id,
            subject=subject,
            topic=topic,
            completed=completed,
            score=score,
            time_spent_minutes=time_spent_minutes,
            notes=notes,
            difficulty_rating=difficulty_rating,
        )

        # Update study streak if user is authenticated
        streak = None
        if user_id:
            user = crud.update_study_streak(self.db, user_id)
            streak = user.study_streak

        # Refresh plan to get updated counts
        self.db.refresh(plan)

        return {
            "plan_id": plan.id,
            "progress_percentage": plan.progress_percentage,
            "completed_count": plan.completed_count,
            "total_topics": plan.total_topics,
            "study_streak": streak,
        }

    async def generate_insights(self, plan_id: int) -> dict:
        """
        Generate fresh AI insights for an existing plan.
        
        Runs a partial workflow (just the analysis and insights nodes)
        and saves the results.
        """
        plan = crud.get_study_plan_by_id(self.db, plan_id)
        if not plan:
            raise ValueError(f"Study plan {plan_id} not found")

        # Get current progress data
        completed_topics = crud.get_completed_topics(self.db, plan_id)
        weak_subjects = crud.get_weak_subjects(self.db, plan_id)

        # Use AI service directly (not full graph) for targeted analysis
        ai_service = AIService()
        analysis = await ai_service.analyze_performance(
            exam_name=plan.exam_name,
            subjects=plan.subjects,
            completed_topics=completed_topics,
            weak_subjects=weak_subjects,
            progress_percentage=plan.progress_percentage,
            syllabus=plan.syllabus or {},
        )

        # Save insights to database
        insight = crud.save_ai_insight(
            db=self.db,
            plan_id=plan_id,
            insight_type="progress",
            content=analysis.get("overall_analysis", ""),
            weak_subjects=analysis.get("weak_subjects", []),
            recommendations=analysis.get("recommendations", []),
            study_tips=analysis.get("study_tips", []),
            progress_snapshot=plan.progress_percentage,
        )

        return {
            "plan_id": plan_id,
            "insight_type": "progress",
            "content": analysis.get("overall_analysis", ""),
            "weak_subjects": analysis.get("weak_subjects", []),
            "recommendations": analysis.get("recommendations", []),
            "study_tips": analysis.get("study_tips", []),
            "progress_snapshot": plan.progress_percentage,
        }

    async def regenerate_schedule(self, plan_id: int) -> Optional[StudyPlan]:
        """
        Regenerate the study schedule for an existing plan.
        
        Re-runs the full LangGraph workflow with current progress data,
        allowing the AI to create an updated schedule that accounts for
        completed topics and identified weak areas.
        """
        plan = crud.get_study_plan_by_id(self.db, plan_id)
        if not plan:
            return None

        # Get current progress data
        completed_topics = crud.get_completed_topics(self.db, plan_id)
        weak_subjects = crud.get_weak_subjects(self.db, plan_id)

        # Build subject scores from progress logs
        logs = crud.get_progress_logs(self.db, plan_id)
        subject_scores: dict[str, list[float]] = {}
        for log in logs:
            if log.score is not None:
                if log.subject not in subject_scores:
                    subject_scores[log.subject] = []
                subject_scores[log.subject].append(log.score)

        # Re-run the full workflow with progress data
        result = await run_study_planner_graph(
            exam_name=plan.exam_name,
            subjects=plan.subjects,
            hours_per_day=plan.hours_per_day,
            study_intensity=plan.study_intensity,
            completed_topics=completed_topics,
            subject_scores=subject_scores,
        )

        # Update the plan in the database
        updated_plan = crud.update_study_plan(
            db=self.db,
            plan_id=plan_id,
            syllabus=result.get("syllabus"),
            schedule=result.get("generated_schedule"),
        )

        # Save new insights
        if result.get("ai_insights"):
            crud.save_ai_insight(
                db=self.db,
                plan_id=plan_id,
                insight_type="regeneration",
                content=result.get("ai_insights", ""),
                weak_subjects=result.get("weak_subjects", []),
                recommendations=result.get("recommendations", []),
                study_tips=result.get("study_tips", []),
                progress_snapshot=plan.progress_percentage,
            )

        logger.info(f"✅ Schedule regenerated for plan {plan_id}")
        return updated_plan

    def delete_plan(self, plan_id: int) -> bool:
        """
        Delete a study plan and all related data.
        
        Returns:
            True if deleted, False if plan not found.
        """
        return crud.delete_study_plan(self.db, plan_id)
