"""
Nodes package — Individual LangGraph node implementations.

Each file in this package contains one node function. Nodes are the
"workers" of the LangGraph workflow — each one performs a specific task.

=== LangGraph Node Rules ===

1. A node receives the FULL current state as input
2. A node returns a PARTIAL dict with only the fields it updated
3. LangGraph merges the returned dict into the full state
4. Nodes should be focused on a single responsibility
5. Nodes can be async (for API calls) or sync

=== Node Naming Convention ===
    - File: <verb>_<noun>_node.py
    - Function: <verb>_<noun>_node (same as filename)
"""

from app.nodes.generate_topics_node import generate_topics_node
from app.nodes.create_schedule_node import create_schedule_node
from app.nodes.analyze_progress_node import analyze_progress_node
from app.nodes.generate_insights_node import generate_insights_node
from app.nodes.adjust_schedule_node import adjust_schedule_node
from app.nodes.recovery_schedule_node import recovery_schedule_node
from app.nodes.revision_strategy_node import revision_strategy_node

__all__ = [
    "generate_topics_node",
    "create_schedule_node",
    "analyze_progress_node",
    "generate_insights_node",
    "adjust_schedule_node",
    "recovery_schedule_node",
    "revision_strategy_node",
]
