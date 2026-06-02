"""
Memory Persistence — SQLite-Backed Memory for User History

=== What is Memory in AI Agents? ===

"Memory" in AI agent systems refers to the ability to remember
and learn from past interactions. Without memory, every conversation
or request starts from scratch.

This module provides PERSISTENT MEMORY using SQLite:
    - Stores complete plan histories
    - Tracks performance trends over time
    - Remembers weak subjects across sessions
    - Enables the AI to give better recommendations based on history

=== Types of Memory ===

1. SHORT-TERM MEMORY: The LangGraph state (exists during one workflow run)
2. LONG-TERM MEMORY: This module (persists across runs in the database)

Together, they allow the agent to both process current tasks efficiently
AND learn from historical data.

Usage:
    from app.memory.persistence import MemoryManager
    
    memory = MemoryManager(db)
    history = memory.get_user_study_history(user_id=1)
"""

from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.database_models import StudyPlan, ProgressLog
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MemoryManager:
    """
    Manages persistent memory for the AI Study Planner.

    This class provides methods to:
    1. Save and retrieve plan history
    2. Track performance trends over time
    3. Aggregate weak subject data across multiple plans
    4. Build context for AI to make better recommendations
    """

    def __init__(self, db: Session):
        """Initialize with a database session."""
        self.db = db

    def save_plan_to_memory(
        self,
        plan_id: int,
        workflow_result: dict,
    ) -> None:
        """
        Save a completed workflow's results to persistent memory.

        This is called after the LangGraph workflow finishes.
        It stores the AI-generated data for future reference.
        """
        logger.info(f"💾 Saving plan {plan_id} to persistent memory")
        # The plan is already saved by CRUD operations.
        # This method adds any additional memory-specific metadata.
        # Currently, this is a hook for future memory enhancements.

    def get_user_study_history(self, user_id: int) -> dict:
        """
        Get a comprehensive study history for a user.

        Returns:
            Dict containing:
            - total_plans: Number of plans created
            - total_topics_completed: Across all plans
            - average_score: Overall average score
            - most_studied_subjects: Top subjects by time spent
            - historical_weak_subjects: Subjects historically weak in
        """
        # Get all plans for the user
        plans = (
            self.db.query(StudyPlan)
            .filter(StudyPlan.user_id == user_id)
            .all()
        )

        if not plans:
            return {
                "total_plans": 0,
                "total_topics_completed": 0,
                "average_score": 0,
                "most_studied_subjects": [],
                "historical_weak_subjects": [],
            }

        plan_ids = [p.id for p in plans]

        # Count total completed topics
        total_completed = (
            self.db.query(func.count(ProgressLog.id))
            .filter(
                ProgressLog.plan_id.in_(plan_ids),
                ProgressLog.completed.is_(True),
            )
            .scalar() or 0
        )

        # Calculate average score
        avg_score = (
            self.db.query(func.avg(ProgressLog.score))
            .filter(
                ProgressLog.plan_id.in_(plan_ids),
                ProgressLog.score.isnot(None),
            )
            .scalar() or 0
        )

        # Find most studied subjects (by time spent)
        subject_times = (
            self.db.query(
                ProgressLog.subject,
                func.sum(ProgressLog.time_spent_minutes).label("total_time"),
            )
            .filter(ProgressLog.plan_id.in_(plan_ids))
            .group_by(ProgressLog.subject)
            .order_by(func.sum(ProgressLog.time_spent_minutes).desc())
            .limit(5)
            .all()
        )

        # Find historically weak subjects
        weak_subjects = (
            self.db.query(
                ProgressLog.subject,
                func.avg(ProgressLog.score).label("avg_score"),
            )
            .filter(
                ProgressLog.plan_id.in_(plan_ids),
                ProgressLog.score.isnot(None),
            )
            .group_by(ProgressLog.subject)
            .having(func.avg(ProgressLog.score) < 60)
            .all()
        )

        return {
            "total_plans": len(plans),
            "total_topics_completed": total_completed,
            "average_score": round(float(avg_score), 1),
            "most_studied_subjects": [
                {"subject": s.subject, "total_minutes": s.total_time}
                for s in subject_times
            ],
            "historical_weak_subjects": [
                {"subject": s.subject, "avg_score": round(
                    float(s.avg_score), 1)}
                for s in weak_subjects
            ],
        }

    def get_performance_trends(self, user_id: int, plan_id: Optional[int] = None) -> dict:
        """
        Get performance trends over time.

        Analyzes how the student's performance has changed across
        study sessions, useful for the AI to identify improvement
        or decline patterns.

        Returns:
            Dict with daily scores, subject trends, and improvement rate.
        """
        # Build base query
        query = self.db.query(ProgressLog)

        if plan_id:
            query = query.filter(ProgressLog.plan_id == plan_id)
        else:
            # Get all plans for the user
            plan_ids = [
                p.id for p in
                self.db.query(StudyPlan.id).filter(
                    StudyPlan.user_id == user_id).all()
            ]
            if not plan_ids:
                return {"daily_scores": [], "subject_trends": {}, "improvement_rate": 0}
            query = query.filter(ProgressLog.plan_id.in_(plan_ids))

        logs = query.order_by(ProgressLog.logged_at.asc()).all()

        if not logs:
            return {"daily_scores": [], "subject_trends": {}, "improvement_rate": 0}

        # Calculate daily average scores
        daily_scores: dict[str, list[float]] = {}
        for log in logs:
            if log.score is not None:
                day_key = log.logged_at.strftime("%Y-%m-%d")
                if day_key not in daily_scores:
                    daily_scores[day_key] = []
                daily_scores[day_key].append(log.score)

        daily_averages = [
            {"date": day, "avg_score": round(sum(scores) / len(scores), 1)}
            for day, scores in daily_scores.items()
        ]

        # Calculate subject-level trends
        subject_trends: dict[str, list[float]] = {}
        for log in logs:
            if log.score is not None:
                if log.subject not in subject_trends:
                    subject_trends[log.subject] = []
                subject_trends[log.subject].append(log.score)

        # Calculate improvement rate
        scored_logs = [log_entry for log_entry in logs if log_entry.score is not None]
        improvement_rate = 0.0
        if len(scored_logs) >= 2:
            first_half = scored_logs[:len(scored_logs) // 2]
            second_half = scored_logs[len(scored_logs) // 2:]
            first_avg = sum(log_entry.score for log_entry in first_half) / len(first_half)
            second_avg = sum(log_entry.score for log_entry in second_half) / len(second_half)
            improvement_rate = round(second_avg - first_avg, 1)

        return {
            "daily_scores": daily_averages,
            "subject_trends": {
                subject: {
                    "scores": scores,
                    "avg": round(sum(scores) / len(scores), 1),
                    "trend": "improving" if len(scores) > 1 and scores[-1] > scores[0] else "stable",
                }
                for subject, scores in subject_trends.items()
            },
            "improvement_rate": improvement_rate,
        }

    def get_previous_plans_context(self, user_id: int) -> str:
        """
        Build a context string from previous plans for AI prompts.

        This allows the AI to reference historical data when making
        new recommendations, creating a more personalized experience.

        Returns:
            A formatted string summarizing past study history.
        """
        history = self.get_user_study_history(user_id)

        if history["total_plans"] == 0:
            return "This is the student's first study plan. No prior history available."

        context_parts = [
            f"Student has created {history['total_plans']} previous study plans.",
            f"Total topics completed: {history['total_topics_completed']}.",
            f"Overall average score: {history['average_score']}%.",
        ]

        if history["most_studied_subjects"]:
            subjects = ", ".join(s["subject"]
                                 for s in history["most_studied_subjects"])
            context_parts.append(f"Most studied subjects: {subjects}.")

        if history["historical_weak_subjects"]:
            weak = ", ".join(
                f"{s['subject']} (avg: {s['avg_score']}%)"
                for s in history["historical_weak_subjects"]
            )
            context_parts.append(f"Historically weak subjects: {weak}.")

        return " ".join(context_parts)
