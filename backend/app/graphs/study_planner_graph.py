"""
Study Planner Graph — The Complete LangGraph Workflow

=== What is a LangGraph Workflow? ===

A LangGraph workflow is a DIRECTED GRAPH where:
    - NODES are Python functions that process data
    - EDGES define the execution order between nodes
    - STATE flows through the graph, accumulating data at each step
    - CONDITIONAL EDGES enable dynamic routing based on state values

Think of it as a flowchart that your code actually executes:

    ┌─────────────────────────────────────────────────────────────┐
    │                                                             │
    │  START                                                      │
    │    │                                                        │
    │    ▼                                                        │
    │  ┌──────────────────┐                                       │
    │  │ Generate Topics  │  ← AI creates syllabus topics         │
    │  └──────────────────┘                                       │
    │    │                                                        │
    │    ▼                                                        │
    │  ┌──────────────────┐                                       │
    │  │ Create Schedule  │  ← AI creates day-by-day plan         │
    │  └──────────────────┘                                       │
    │    │                                                        │
    │    ▼                                                        │
    │  ┌──────────────────┐                                       │
    │  │ Analyze Progress │  ← Calculates % complete              │
    │  └──────────────────┘                                       │
    │    │                                                        │
    │    ▼                                                        │
    │  ┌──────────────────┐     ┌────────────────────┐            │
    │  │  Progress < 50%? │──Y──│ Recovery Schedule  │            │
    │  └──────────────────┘     └────────────────────┘            │
    │    │ N                          │                           │
    │    ▼                            │                           │
    │  ┌──────────────────┐           │                           │
    │  │ Revision Strategy│           │                           │
    │  └──────────────────┘           │                           │
    │    │                            │                           │
    │    ▼                            │                           │
    │  ┌──────────────────────────────▼─┐                         │
    │  │     Generate Insights          │  ← AI analysis          │
    │  └────────────────────────────────┘                         │
    │    │                                                        │
    │    ▼                                                        │
    │  ┌──────────────────┐                                       │
    │  │ Adjust Schedule  │  ← Final optimization                 │
    │  └──────────────────┘                                       │
    │    │                                                        │
    │    ▼                                                        │
    │   END                                                       │
    │                                                             │
    └─────────────────────────────────────────────────────────────┘

=== Key LangGraph Concepts Demonstrated ===

1. StateGraph:      Typed graph with explicit state schema
2. add_node():      Register processing functions
3. add_edge():      Static "always go here next" connections
4. add_conditional_edges():  Dynamic routing based on state
5. START/END:       Special constants for entry/exit points
6. compile():       Finalize the graph for execution
7. get_graph():     Introspection for visualization

Usage:
    from app.graphs.study_planner_graph import run_study_planner_graph
    
    result = await run_study_planner_graph({
        "exam_name": "Final Exam",
        "subjects": ["Math", "Physics"],
        "hours_per_day": 4.0,
        "study_intensity": "medium",
    })
"""

from langgraph.graph import StateGraph, START, END

from app.graphs.state import StudyPlannerState
from app.nodes.generate_topics_node import generate_topics_node
from app.nodes.create_schedule_node import create_schedule_node
from app.nodes.analyze_progress_node import analyze_progress_node
from app.nodes.recovery_schedule_node import recovery_schedule_node
from app.nodes.revision_strategy_node import revision_strategy_node
from app.nodes.generate_insights_node import generate_insights_node
from app.nodes.adjust_schedule_node import adjust_schedule_node
from app.utils.logger import get_logger

logger = get_logger(__name__)


# ============================================================
# ROUTING FUNCTION — Decides which path to take after progress analysis
# ============================================================

def route_by_progress(state: StudyPlannerState) -> str:
    """
    Conditional routing function based on student progress.
    
    === LangGraph Concept: Conditional Routing ===
    
    This function is called by LangGraph after the analyze_progress node.
    It examines the state and returns the NAME of the next node to execute.
    
    The routing logic:
        - If progress < 50%  → "recovery_schedule"  (student is behind)
        - If progress >= 50% → "revision_strategy"   (student is on track)
    
    This is one of LangGraph's most powerful features — it allows the
    workflow to ADAPT dynamically based on runtime data.
    
    Args:
        state: The current graph state (after progress analysis).
    
    Returns:
        The name of the next node to execute.
    """
    progress = state.get("progress_percentage", 0)
    
    if progress < 50:
        logger.info(f"🔀 Routing to RECOVERY path (progress={progress}% < 50%)")
        return "recovery_schedule"
    else:
        logger.info(f"🔀 Routing to REVISION path (progress={progress}% >= 50%)")
        return "revision_strategy"


# ============================================================
# BUILD THE GRAPH — Assemble nodes and edges
# ============================================================

def build_study_planner_graph() -> StateGraph:
    """
    Build and return the compiled LangGraph workflow.
    
    This function assembles all the pieces:
    1. Creates a StateGraph with our typed state schema
    2. Registers all node functions
    3. Connects nodes with edges (both normal and conditional)
    4. Compiles the graph for execution
    
    Returns:
        A compiled StateGraph ready for execution.
    """
    logger.info("🔨 Building Study Planner graph...")

    # ---- Step 1: Create the graph with our state schema ----
    # StateGraph is the main class in LangGraph. It takes a TypedDict
    # that defines the shape of the data flowing through the graph.
    workflow = StateGraph(StudyPlannerState)

    # ---- Step 2: Add nodes (register processing functions) ----
    # Each add_node() call registers a function with a name.
    # The name is used to reference the node in edge definitions.
    workflow.add_node("generate_topics", generate_topics_node)
    workflow.add_node("create_schedule", create_schedule_node)
    workflow.add_node("analyze_progress", analyze_progress_node)
    workflow.add_node("recovery_schedule", recovery_schedule_node)
    workflow.add_node("revision_strategy", revision_strategy_node)
    workflow.add_node("generate_insights", generate_insights_node)
    workflow.add_node("adjust_schedule", adjust_schedule_node)

    # ---- Step 3: Add edges (define execution flow) ----

    # Normal edges: "always go from A to B"
    workflow.add_edge(START, "generate_topics")          # Entry point
    workflow.add_edge("generate_topics", "create_schedule")
    workflow.add_edge("create_schedule", "analyze_progress")

    # Conditional edge: "decide at runtime which node to go to"
    # This is where the magic happens! After analyzing progress,
    # the route_by_progress function decides the next step.
    workflow.add_conditional_edges(
        "analyze_progress",          # Source node
        route_by_progress,           # Routing function
        {
            # Map return values to node names
            "recovery_schedule": "recovery_schedule",
            "revision_strategy": "revision_strategy",
        }
    )

    # Both conditional paths converge at generate_insights
    workflow.add_edge("recovery_schedule", "generate_insights")
    workflow.add_edge("revision_strategy", "generate_insights")

    # Final linear flow
    workflow.add_edge("generate_insights", "adjust_schedule")
    workflow.add_edge("adjust_schedule", END)             # Exit point

    # ---- Step 4: Compile the graph ----
    # compile() finalizes the graph structure and returns a runnable object.
    # After compilation, you cannot add more nodes or edges.
    compiled_graph = workflow.compile()

    logger.info("✅ Study Planner graph compiled successfully!")
    logger.info(f"   Nodes: 7 | Edges: 8 (including 1 conditional)")

    return compiled_graph


# ============================================================
# RUN THE GRAPH — Execute the workflow with initial state
# ============================================================

async def run_study_planner_graph(
    exam_name: str,
    subjects: list[str],
    hours_per_day: float,
    study_intensity: str,
    completed_topics: list[str] | None = None,
    subject_scores: dict[str, list[float]] | None = None,
) -> dict:
    """
    Execute the full Study Planner workflow.
    
    This is the main entry point for running the AI agent.
    It creates the initial state, runs the graph, and returns
    the final result.
    
    Args:
        exam_name: Name of the exam.
        subjects: List of subjects.
        hours_per_day: Available study hours per day.
        study_intensity: "low", "medium", or "high".
        completed_topics: Already completed topics (for re-runs).
        subject_scores: Previous scores per subject (for re-runs).
    
    Returns:
        The final state dict with all generated data.
    
    Example:
        result = await run_study_planner_graph(
            exam_name="Final Exam",
            subjects=["Math", "Physics"],
            hours_per_day=4.0,
            study_intensity="medium",
        )
        print(result["syllabus"])       # AI-generated topics
        print(result["schedule"])       # Day-by-day plan
        print(result["ai_insights"])    # Performance analysis
    """
    logger.info("🚀 Starting Study Planner workflow...")
    logger.info(f"   Exam: {exam_name}")
    logger.info(f"   Subjects: {subjects}")
    logger.info(f"   Hours/day: {hours_per_day}")
    logger.info(f"   Intensity: {study_intensity}")

    # Build and compile the graph
    graph = build_study_planner_graph()

    # Create the initial state with user inputs
    initial_state: StudyPlannerState = {
        "exam_name": exam_name,
        "subjects": subjects,
        "hours_per_day": hours_per_day,
        "study_intensity": study_intensity,
        "completed_topics": completed_topics or [],
        "subject_scores": subject_scores or {},
        "syllabus": {},
        "generated_schedule": [],
        "weak_subjects": [],
        "progress_percentage": 0.0,
        "ai_insights": "",
        "recommendations": [],
        "study_tips": [],
        "current_step": "start",
        "error": None,
    }

    # Execute the graph — this runs all nodes in order,
    # following edges and conditional routing automatically
    logger.info("⏳ Executing graph workflow...")
    
    # ainvoke() runs the graph asynchronously and returns the final state
    final_state = await graph.ainvoke(initial_state)

    logger.info("🎉 Workflow completed successfully!")
    logger.info(f"   Final step: {final_state.get('current_step')}")
    logger.info(f"   Topics generated: {sum(len(t) for t in final_state.get('syllabus', {}).values())}")
    logger.info(f"   Schedule entries: {len(final_state.get('generated_schedule', []))}")

    return dict(final_state)


# ============================================================
# GRAPH VISUALIZATION — Generate Mermaid diagram
# ============================================================

def get_graph_mermaid() -> str:
    """
    Generate a Mermaid diagram of the workflow graph.
    
    Mermaid is a text-based diagramming language that can be
    rendered as a visual flowchart. This function exports the
    graph structure as a Mermaid string.
    
    The output can be:
    - Rendered in Markdown viewers (GitHub, VS Code)
    - Pasted into https://mermaid.live for visualization
    - Embedded in the README
    
    Returns:
        Mermaid diagram string.
    """
    try:
        graph = build_study_planner_graph()
        return graph.get_graph().draw_mermaid()
    except Exception as e:
        logger.warning(f"Could not generate Mermaid diagram: {e}")
        # Return a manually crafted diagram as fallback
        return """graph TD
    __start__([START]) --> generate_topics
    generate_topics --> create_schedule
    create_schedule --> analyze_progress
    analyze_progress -->|progress < 50%| recovery_schedule
    analyze_progress -->|progress >= 50%| revision_strategy
    recovery_schedule --> generate_insights
    revision_strategy --> generate_insights
    generate_insights --> adjust_schedule
    adjust_schedule --> __end__([END])"""


def get_graph_info() -> dict:
    """
    Get metadata about the graph structure.
    
    Returns:
        Dict with node count, edge count, and node names.
    """
    return {
        "nodes": [
            "generate_topics",
            "create_schedule",
            "analyze_progress",
            "recovery_schedule",
            "revision_strategy",
            "generate_insights",
            "adjust_schedule",
        ],
        "node_count": 7,
        "edge_count": 8,
        "conditional_edges": 1,
        "description": (
            "AI Study Planner workflow: generates syllabus topics, "
            "creates a schedule, analyzes progress, conditionally routes "
            "to recovery or revision, generates insights, and optimizes "
            "the final schedule."
        ),
    }
