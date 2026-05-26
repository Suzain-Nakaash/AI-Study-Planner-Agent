"""
Revision Strategy Node — Consolidation Plan for On-Track Students

=== LangGraph Concept: Alternative Conditional Path ===

This node is the ALTERNATIVE path in the conditional routing.
It executes when the student's progress is AT or ABOVE 50%.

    analyze_progress → {progress < 50%?}
                          ├── YES → recovery_schedule → generate_insights
                          └── NO  → [THIS NODE] → generate_insights

Both paths (recovery and revision) converge at the generate_insights
node, demonstrating that conditional routing can create "diamond"
patterns in the graph — diverge and then reconverge.

=== Flow Position ===
    analyze_progress → (conditional: progress >= 50%) → [THIS NODE] → generate_insights

=== State Changes ===
    Reads:  exam_name, subjects, completed_topics, weak_subjects, hours_per_day
    Writes: revision_strategy, generated_schedule, current_step
"""

from app.graphs.state import StudyPlannerState
from app.services.ai_service import AIService
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def revision_strategy_node(state: StudyPlannerState) -> dict:
    """
    Generate a revision and consolidation strategy for on-track students.
    
    When progress is 50% or above, the student doesn't need to panic.
    Instead, this node creates a strategy that:
    
        1. Reviews and consolidates already-learned material
        2. Uses spaced repetition for long-term retention
        3. Focuses practice on weak areas without neglecting strengths
        4. Includes mock tests and self-assessment activities
        5. Builds confidence for the exam
    
    The revision strategy supplements the existing schedule rather
    than replacing it entirely.
    
    Args:
        state: Graph state with progress data.
    
    Returns:
        Partial state update with revision strategy.
    """
    logger.info("📝 Generating REVISION strategy (progress >= 50%)...")
    logger.info(f"   Current progress: {state.get('progress_percentage', 0)}%")

    try:
        ai_service = AIService()

        revision_data = await ai_service.generate_revision_strategy(
            exam_name=state["exam_name"],
            subjects=state.get("subjects", []),
            completed_topics=state.get("completed_topics", []),
            weak_subjects=state.get("weak_subjects", []),
            hours_per_day=state["hours_per_day"],
        )

        # Extract revision schedule (if any)
        revision_schedule = revision_data.get("revision_schedule", [])

        logger.info(f"✅ Revision strategy created with {len(revision_schedule)} entries")
        logger.info(f"   Strategy: {revision_data.get('strategy', 'N/A')}")

        # Merge revision schedule with existing schedule
        existing_schedule = state.get("generated_schedule", [])
        combined_schedule = existing_schedule + revision_schedule

        return {
            "revision_strategy": revision_data,
            "generated_schedule": combined_schedule,
            "current_step": "revision_strategy",
        }

    except Exception as e:
        logger.error(f"❌ Failed to generate revision strategy: {e}")
        return {
            "revision_strategy": {"error": str(e)},
            "current_step": "revision_strategy",
            "error": f"Revision strategy generation failed: {str(e)}",
        }
