"""
Graph Debug Routes — Workflow Visualization and Debugging

These endpoints expose the LangGraph workflow structure for
debugging and documentation purposes:

    GET /api/graph/visualize    → Get Mermaid diagram of the workflow
    GET /api/graph/state-schema → Get the state schema as JSON

These are useful for:
    - Understanding the workflow visually
    - Debugging graph execution issues
    - Including diagrams in documentation
    - Portfolio demonstrations
"""

from fastapi import APIRouter
from app.graphs.study_planner_graph import get_graph_mermaid, get_graph_info
from app.graphs.state import StudyPlannerState
from app.schemas.schemas import GraphVisualizationResponse
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/api/graph",
    tags=["Graph Debug"],
)


@router.get(
    "/visualize",
    response_model=GraphVisualizationResponse,
    summary="Visualize the workflow graph",
    description=(
        "Returns a Mermaid diagram representation of the LangGraph workflow. "
        "Paste the diagram into https://mermaid.live to visualize it."
    ),
)
async def visualize_graph():
    """
    Get a Mermaid diagram of the LangGraph workflow.
    
    The returned Mermaid string can be rendered as a visual flowchart.
    It shows:
    - All nodes in the graph
    - Normal edges (sequential connections)
    - Conditional edges (decision points)
    - START and END points
    
    To visualize:
    1. Copy the mermaid_diagram string
    2. Go to https://mermaid.live
    3. Paste it in the editor
    4. See the flowchart!
    """
    mermaid = get_graph_mermaid()
    info = get_graph_info()

    return GraphVisualizationResponse(
        mermaid_diagram=mermaid,
        node_count=info["node_count"],
        edge_count=info["edge_count"],
        description=info["description"],
    )


@router.get(
    "/state-schema",
    summary="Get the LangGraph state schema",
    description="Returns the structure of the state object that flows through the graph.",
)
async def get_state_schema():
    """
    Get the schema of the LangGraph state object.
    
    This shows all the fields in the state, their types,
    and documentation about what each field contains.
    
    This is useful for understanding what data flows through
    the graph and what each node reads/writes.
    """
    # Extract type hints from the TypedDict
    annotations = StudyPlannerState.__annotations__

    schema = {}
    for field_name, field_type in annotations.items():
        schema[field_name] = {
            "type": str(field_type),
            "description": _get_field_description(field_name),
        }

    return {
        "state_name": "StudyPlannerState",
        "total_fields": len(schema),
        "fields": schema,
        "groups": {
            "inputs": ["exam_name", "subjects", "hours_per_day", "study_intensity"],
            "generated": ["syllabus", "generated_schedule"],
            "tracking": ["completed_topics", "weak_subjects", "progress_percentage", "subject_scores"],
            "ai_output": ["ai_insights", "recommendations", "study_tips", "recovery_plan", "revision_strategy"],
            "control": ["current_step", "error", "plan_id"],
        },
    }


def _get_field_description(field_name: str) -> str:
    """Get a human-readable description for each state field."""
    descriptions = {
        "exam_name": "Name of the exam being prepared for",
        "subjects": "List of subjects to study",
        "hours_per_day": "Available study hours per day",
        "study_intensity": "Study intensity level (low/medium/high)",
        "syllabus": "AI-generated syllabus mapping subjects to topic lists",
        "generated_schedule": "Day-by-day study schedule",
        "completed_topics": "List of topics the student has completed",
        "weak_subjects": "Subjects where the student scored poorly",
        "progress_percentage": "Overall completion percentage (0-100)",
        "subject_scores": "Score history per subject",
        "ai_insights": "AI-generated performance analysis text",
        "recommendations": "Personalized study recommendations",
        "study_tips": "Practical study technique tips",
        "recovery_plan": "Intensive catch-up plan (when progress < 50%)",
        "revision_strategy": "Consolidation strategy (when progress >= 50%)",
        "current_step": "Name of the currently executing workflow node",
        "error": "Error message if something went wrong",
        "plan_id": "Database ID of the saved study plan",
    }
    return descriptions.get(field_name, "No description available")
