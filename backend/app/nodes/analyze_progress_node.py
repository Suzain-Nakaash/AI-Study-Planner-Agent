"""
Analyze Progress Node — Calculates Progress and Identifies Weak Areas

=== LangGraph Concept: Conditional Routing Setup ===

This node is CRITICAL for the conditional routing that follows it.
After this node executes, a ROUTING FUNCTION checks the progress_percentage
to decide which node runs next:

    if progress_percentage < 50 → recovery_schedule_node (intensive catch-up)
    if progress_percentage >= 50 → revision_strategy_node (consolidation)

This demonstrates one of LangGraph's most powerful features:
DYNAMIC GRAPH EXECUTION based on runtime state.

=== Flow Position ===
    create_schedule → [THIS NODE] → {conditional} → recovery OR revision

=== State Changes ===
    Reads:  syllabus, completed_topics, subject_scores
    Writes: progress_percentage, weak_subjects, current_step
"""

from app.graphs.state import StudyPlannerState
from app.utils.helpers import calculate_progress_percentage, identify_weak_subjects
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def analyze_progress_node(state: StudyPlannerState) -> dict:
    """
    Analyze the student's progress and identify weak areas.
    
    This node performs TWO key calculations:
    
    1. PROGRESS PERCENTAGE:
       How far through the syllabus has the student progressed?
       Formula: (completed_topics / total_topics) × 100
    
    2. WEAK SUBJECTS:
       Which subjects have consistently low scores?
       A subject is "weak" if average score < 60%
    
    These results are used by the conditional router to decide
    whether to send the student to the recovery path or revision path.
    
    NOTE: For new plans (no progress yet), this node sets defaults:
    - progress: 0%
    - weak_subjects: empty list
    
    Args:
        state: Graph state with syllabus and progress data.
    
    Returns:
        Partial state update with progress analysis.
    """
    logger.info("📊 Analyzing student progress...")

    # Get data from state (with safe defaults for new plans)
    syllabus = state.get("syllabus", {})
    completed_topics = state.get("completed_topics", [])
    subject_scores = state.get("subject_scores", {})

    # ---- Calculate total topics in the syllabus ----
    total_topics = sum(len(topics) for topics in syllabus.values())
    completed_count = len(completed_topics)

    # ---- Calculate progress percentage ----
    progress = calculate_progress_percentage(completed_count, total_topics)
    logger.info(f"   Progress: {completed_count}/{total_topics} topics ({progress}%)")

    # ---- Identify weak subjects ----
    weak = identify_weak_subjects(subject_scores, threshold=60.0)
    if weak:
        logger.info(f"   Weak subjects identified: {weak}")
    else:
        logger.info("   No weak subjects detected 🎉")

    # ---- Determine which path to take (for logging) ----
    if progress < 50:
        logger.info(f"   ⚠️ Progress below 50% → Will route to RECOVERY path")
    else:
        logger.info(f"   ✅ Progress at/above 50% → Will route to REVISION path")

    return {
        "progress_percentage": progress,
        "weak_subjects": weak,
        "completed_topics": completed_topics,
        "current_step": "analyze_progress",
    }
