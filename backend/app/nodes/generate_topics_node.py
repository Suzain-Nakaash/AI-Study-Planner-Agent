"""
Generate Topics Node — Creates Syllabus Topics for Each Subject

=== LangGraph Concept: Node ===

A "node" in LangGraph is a Python function that:
    1. Receives the current graph state
    2. Performs some work (in this case, calling OpenAI)
    3. Returns a partial state update (only the fields it changed)

This is the FIRST node in our workflow. It takes the user's input
(exam name, subjects, intensity) and uses AI to generate a comprehensive
list of topics for each subject.

=== Flow Position ===
    START → [THIS NODE] → create_schedule → analyze_progress → ...

=== State Changes ===
    Reads:  exam_name, subjects, study_intensity
    Writes: syllabus, current_step
"""

from app.graphs.state import StudyPlannerState
from app.services.ai_service import AIService
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_topics_node(state: StudyPlannerState) -> dict:
    """
    Generate syllabus topics for each subject using AI.
    
    This node calls the OpenAI API to create a detailed list of topics
    that a student should study for each subject. The number of topics
    varies based on the study intensity:
    
        - Low:    5-7 topics per subject
        - Medium: 8-12 topics per subject  
        - High:   12-15 topics per subject
    
    Args:
        state: The current graph state containing user inputs.
    
    Returns:
        Partial state update with generated syllabus and current step.
    
    Example Output:
        {
            "syllabus": {
                "Mathematics": ["Linear Algebra", "Calculus I", ...],
                "Physics": ["Classical Mechanics", "Thermodynamics", ...]
            },
            "current_step": "generate_topics"
        }
    """
    logger.info("📚 Generating syllabus topics...")
    logger.info(f"   Exam: {state['exam_name']}")
    logger.info(f"   Subjects: {state['subjects']}")
    logger.info(f"   Intensity: {state['study_intensity']}")

    try:
        # Initialize the AI service
        ai_service = AIService()

        # Call the AI to generate topics for each subject
        syllabus = await ai_service.generate_topics(
            exam_name=state["exam_name"],
            subjects=state["subjects"],
            intensity=state["study_intensity"],
        )

        # Count total topics generated
        total_topics = sum(len(topics) for topics in syllabus.values())
        logger.info(f"✅ Generated {total_topics} topics across {len(syllabus)} subjects")

        # Return PARTIAL state update — LangGraph merges this into the full state
        return {
            "syllabus": syllabus,
            "current_step": "generate_topics",
        }

    except Exception as e:
        logger.error(f"❌ Failed to generate topics: {e}")
        return {
            "syllabus": {},
            "current_step": "generate_topics",
            "error": f"Topic generation failed: {str(e)}",
        }
