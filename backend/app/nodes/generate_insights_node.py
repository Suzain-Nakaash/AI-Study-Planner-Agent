"""
Generate Insights Node — AI-Powered Performance Analysis

=== LangGraph Concept: Convergence Point ===

This node is a CONVERGENCE point in the graph — both the recovery
and revision paths lead here. In graph theory, this is where
parallel/conditional branches merge back into a single flow.

    recovery_schedule ──┐
                        ├──> [THIS NODE] → adjust_schedule → END
    revision_strategy ──┘

This pattern is common in real-world workflows:
    - Process data differently based on conditions
    - Then converge to a shared post-processing step

=== Flow Position ===
    recovery/revision → [THIS NODE] → adjust_schedule → END

=== State Changes ===
    Reads:  exam_name, subjects, completed_topics, weak_subjects, progress_percentage, syllabus
    Writes: ai_insights, recommendations, study_tips, current_step
"""

from app.graphs.state import StudyPlannerState
from app.services.ai_service import AIService
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_insights_node(state: StudyPlannerState) -> dict:
    """
    Generate comprehensive AI insights about the student's performance.
    
    This node produces the "human-readable" output of the workflow.
    While other nodes generate data structures (schedules, plans),
    this node creates personalized analysis text including:
    
        1. Overall performance summary
        2. Strengths and achievements
        3. Areas needing improvement
        4. Specific actionable recommendations
        5. Study technique tips
        6. Motivational messaging
    
    The insights are designed to be shown directly to the student
    in the frontend application.
    
    Args:
        state: Graph state with all progress and analysis data.
    
    Returns:
        Partial state with AI insights, recommendations, and tips.
    """
    logger.info("🧠 Generating AI insights and recommendations...")

    try:
        ai_service = AIService()

        # Generate comprehensive performance analysis
        analysis = await ai_service.analyze_performance(
            exam_name=state["exam_name"],
            subjects=state.get("subjects", []),
            completed_topics=state.get("completed_topics", []),
            weak_subjects=state.get("weak_subjects", []),
            progress_percentage=state.get("progress_percentage", 0),
            syllabus=state.get("syllabus", {}),
        )

        # Extract components from the AI response
        insights_text = analysis.get("overall_analysis", "No analysis available.")
        recommendations = analysis.get("recommendations", [])
        study_tips = analysis.get("study_tips", [])
        
        logger.info(f"✅ Generated insights:")
        logger.info(f"   Recommendations: {len(recommendations)}")
        logger.info(f"   Study tips: {len(study_tips)}")
        logger.info(f"   Risk level: {analysis.get('risk_level', 'unknown')}")

        return {
            "ai_insights": insights_text,
            "recommendations": recommendations,
            "study_tips": study_tips,
            "current_step": "generate_insights",
        }

    except Exception as e:
        logger.error(f"❌ Failed to generate insights: {e}")
        return {
            "ai_insights": f"Unable to generate insights: {str(e)}",
            "recommendations": ["Continue studying consistently"],
            "study_tips": ["Review your notes regularly"],
            "current_step": "generate_insights",
            "error": f"Insight generation failed: {str(e)}",
        }
