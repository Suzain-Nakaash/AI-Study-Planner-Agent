"""
Recovery Schedule Node — Intensive Catch-Up Plan for Struggling Students

=== LangGraph Concept: Conditional Routing Target ===

This node is only executed when the conditional router determines
that the student's progress is BELOW 50%. It's one of two possible
paths after the analyze_progress node:

    analyze_progress → {progress < 50%?}
                          ├── YES → [THIS NODE] → generate_insights
                          └── NO  → revision_strategy → generate_insights

This demonstrates how LangGraph enables different execution paths
based on runtime data, making the workflow adaptive and intelligent.

=== Flow Position ===
    analyze_progress → (conditional: progress < 50%) → [THIS NODE] → generate_insights

=== State Changes ===
    Reads:  exam_name, weak_subjects, completed_topics, syllabus, hours_per_day
    Writes: recovery_plan, generated_schedule, current_step
"""

from app.graphs.state import StudyPlannerState
from app.services.ai_service import AIService
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def recovery_schedule_node(state: StudyPlannerState) -> dict:
    """
    Generate an intensive recovery schedule for behind-schedule students.
    
    When a student's progress is below 50%, they need a focused catch-up plan.
    This node creates a recovery schedule that:
    
        1. Prioritizes weak subjects for immediate improvement
        2. Focuses on high-weight/high-probability exam topics
        3. Suggests topics that can be safely deprioritized
        4. Creates shorter, more focused study sessions
        5. Includes daily progress checkpoints
    
    The recovery plan is more intensive than the original schedule
    but realistic about what can be achieved in limited time.
    
    Args:
        state: Graph state with progress analysis data.
    
    Returns:
        Partial state update with recovery plan and adjusted schedule.
    """
    logger.info("🚨 Generating RECOVERY schedule (progress < 50%)...")
    logger.info(f"   Current progress: {state.get('progress_percentage', 0)}%")
    logger.info(f"   Weak subjects: {state.get('weak_subjects', [])}")

    try:
        ai_service = AIService()

        # Generate an intensive recovery plan via AI
        recovery_data = await ai_service.generate_recovery_plan(
            exam_name=state["exam_name"],
            weak_subjects=state.get("weak_subjects", []),
            completed_topics=state.get("completed_topics", []),
            syllabus=state.get("syllabus", {}),
            hours_per_day=state["hours_per_day"],
        )

        # Extract the recovery schedule
        recovery_schedule = recovery_data.get("recovery_schedule", [])
        
        logger.info(f"✅ Recovery plan created with {len(recovery_schedule)} entries")
        logger.info(f"   Strategy: {recovery_data.get('strategy', 'N/A')}")
        logger.info(f"   Focus areas: {recovery_data.get('focus_areas', [])}")

        return {
            "recovery_plan": recovery_data,
            "generated_schedule": recovery_schedule,  # Replace original schedule
            "current_step": "recovery_schedule",
        }

    except Exception as e:
        logger.error(f"❌ Failed to generate recovery plan: {e}")
        return {
            "recovery_plan": {"error": str(e)},
            "current_step": "recovery_schedule",
            "error": f"Recovery plan generation failed: {str(e)}",
        }
