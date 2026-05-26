"""
Adjust Schedule Node — Final Schedule Optimization

=== LangGraph Concept: Terminal Node ===

This is the LAST node before the END of the graph. It takes all
the data accumulated by previous nodes and produces the final,
optimized output.

In LangGraph, the last node connects to the special END constant:
    [THIS NODE] ──(edge)──> END

When execution reaches END, the graph returns the final state
to the caller. The state at this point contains ALL the data
generated throughout the workflow.

=== Flow Position ===
    generate_insights → [THIS NODE] → END

=== State Changes ===
    Reads:  generated_schedule, ai_insights, recommendations, weak_subjects,
            recovery_plan, revision_strategy
    Writes: generated_schedule (final), current_step
"""

from app.graphs.state import StudyPlannerState
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def adjust_schedule_node(state: StudyPlannerState) -> dict:
    """
    Apply final adjustments to the study schedule.
    
    This is the FINAL node in the workflow. It takes all the data
    from previous nodes and produces the definitive schedule by:
    
        1. Incorporating insights from the progress analysis
        2. Marking priority levels based on weak subjects
        3. Adding recommendation notes to schedule entries
        4. Ensuring the schedule is well-formatted for the frontend
        5. Adding status field to each entry for progress tracking
    
    This node does NOT call the AI — it's a data transformation step
    that combines and finalizes the outputs from all previous nodes.
    
    Args:
        state: Graph state with all accumulated data.
    
    Returns:
        Partial state with the final optimized schedule.
    """
    logger.info("🔧 Applying final schedule adjustments...")

    schedule = state.get("generated_schedule", [])
    weak_subjects = state.get("weak_subjects", [])
    recommendations = state.get("recommendations", [])

    if not schedule:
        logger.warning("⚠️ No schedule to adjust")
        return {
            "current_step": "adjust_schedule",
        }

    # ---- Apply adjustments to each schedule entry ----
    adjusted_schedule = []
    for entry in schedule:
        adjusted_entry = dict(entry)  # Copy the original entry

        # 1. Boost priority for weak subjects
        subject = adjusted_entry.get("subject", "")
        if subject in weak_subjects:
            adjusted_entry["priority"] = "high"
            adjusted_entry["is_weak_subject"] = True
        else:
            adjusted_entry["is_weak_subject"] = False

        # 2. Ensure all entries have a status field
        if "status" not in adjusted_entry:
            adjusted_entry["status"] = "pending"

        # 3. Add completed flag for frontend tracking
        adjusted_entry["completed"] = False

        adjusted_schedule.append(adjusted_entry)

    # ---- Log summary statistics ----
    total_days = len(set(e.get("day", 0) for e in adjusted_schedule))
    high_priority = sum(1 for e in adjusted_schedule if e.get("priority") == "high")
    total_hours = sum(e.get("hours", 0) for e in adjusted_schedule)

    logger.info(f"✅ Final schedule ready:")
    logger.info(f"   Total entries: {len(adjusted_schedule)}")
    logger.info(f"   Total days: {total_days}")
    logger.info(f"   High priority items: {high_priority}")
    logger.info(f"   Total study hours: {total_hours}")

    return {
        "generated_schedule": adjusted_schedule,
        "current_step": "adjust_schedule",
    }
