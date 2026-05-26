"""
Create Schedule Node — Generates a Day-by-Day Study Schedule

=== LangGraph Concept: Sequential Edges ===

This node demonstrates SEQUENTIAL FLOW in LangGraph. After the
generate_topics node creates the syllabus, this node is ALWAYS
called next (via a normal edge, not conditional).

A "normal edge" means: "always go to this node next"
    generate_topics ──(normal edge)──> THIS NODE

=== Flow Position ===
    generate_topics → [THIS NODE] → analyze_progress → ...

=== State Changes ===
    Reads:  exam_name, syllabus, hours_per_day, study_intensity
    Writes: generated_schedule, current_step
"""

from app.graphs.state import StudyPlannerState
from app.services.ai_service import AIService
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def create_schedule_node(state: StudyPlannerState) -> dict:
    """
    Create an optimized day-by-day study schedule using AI.
    
    This node takes the syllabus (from the previous node) and creates
    a detailed schedule that:
    
        1. Distributes topics across days evenly
        2. Alternates between subjects for variety
        3. Allocates more time to harder topics
        4. Respects the student's available hours
        5. Includes revision and break days
    
    The schedule adapts based on study intensity:
        - Low: Relaxed pace with more break days
        - Medium: Balanced schedule
        - High: Intensive with longer study sessions
    
    Args:
        state: Graph state with syllabus from previous node.
    
    Returns:
        Partial state update with the generated schedule.
    
    Example Schedule Entry:
        {
            "day": 1,
            "subject": "Mathematics",
            "topic": "Linear Algebra Basics",
            "hours": 1.5,
            "priority": "high",
            "tips": "Start with matrix operations fundamentals"
        }
    """
    logger.info("📅 Creating study schedule...")
    
    syllabus = state.get("syllabus", {})
    
    if not syllabus:
        logger.warning("⚠️ No syllabus found — cannot create schedule")
        return {
            "generated_schedule": [],
            "current_step": "create_schedule",
            "error": "No syllabus available to create schedule from",
        }

    # Log what we're working with
    total_topics = sum(len(topics) for topics in syllabus.values())
    logger.info(f"   Scheduling {total_topics} topics across {len(syllabus)} subjects")
    logger.info(f"   Hours/day: {state['hours_per_day']}, Intensity: {state['study_intensity']}")

    try:
        ai_service = AIService()

        # Call AI to generate the optimal schedule
        schedule = await ai_service.generate_schedule(
            exam_name=state["exam_name"],
            syllabus=syllabus,
            hours_per_day=state["hours_per_day"],
            intensity=state["study_intensity"],
        )

        logger.info(f"✅ Created schedule with {len(schedule)} entries")

        return {
            "generated_schedule": schedule,
            "current_step": "create_schedule",
        }

    except Exception as e:
        logger.error(f"❌ Failed to create schedule: {e}")
        return {
            "generated_schedule": [],
            "current_step": "create_schedule",
            "error": f"Schedule creation failed: {str(e)}",
        }
