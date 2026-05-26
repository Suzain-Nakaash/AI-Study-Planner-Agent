"""
Helper Functions — Reusable Utility Functions

This module contains pure utility functions used across the application.
These functions are stateless (no database or API calls) and focus on
data transformation and calculation.

Usage:
    from app.utils.helpers import calculate_progress_percentage
    
    progress = calculate_progress_percentage(completed=15, total=50)
"""

from datetime import date, timedelta
from typing import Optional


def calculate_progress_percentage(completed: int, total: int) -> float:
    """
    Calculate progress as a percentage.
    
    Args:
        completed: Number of completed items.
        total: Total number of items.
    
    Returns:
        Progress percentage rounded to 1 decimal place.
        Returns 0.0 if total is 0 (avoid division by zero).
    
    Example:
        >>> calculate_progress_percentage(15, 50)
        30.0
    """
    if total <= 0:
        return 0.0
    return round((completed / total) * 100, 1)


def identify_weak_subjects(
    subject_scores: dict[str, list[float]],
    threshold: float = 60.0,
) -> list[str]:
    """
    Identify subjects where the average score is below the threshold.
    
    Args:
        subject_scores: Dict mapping subject names to lists of scores.
                       Example: {"Math": [80, 70, 90], "Physics": [40, 50]}
        threshold: Score below which a subject is considered "weak".
    
    Returns:
        List of weak subject names sorted by average score (worst first).
    
    Example:
        >>> scores = {"Math": [80, 70], "Physics": [40, 50], "Chemistry": [90]}
        >>> identify_weak_subjects(scores, threshold=60)
        ['Physics']
    """
    weak = []
    for subject, scores in subject_scores.items():
        if scores:
            avg = sum(scores) / len(scores)
            if avg < threshold:
                weak.append((subject, avg))
    
    # Sort by average score ascending (weakest first)
    weak.sort(key=lambda x: x[1])
    return [subject for subject, _ in weak]


def format_schedule_for_display(schedule: list[dict]) -> list[dict]:
    """
    Format a raw schedule into a display-friendly structure.
    
    Adds human-readable labels and organizes by day.
    
    Args:
        schedule: List of schedule entries from the AI.
    
    Returns:
        Formatted schedule entries with additional display fields.
    """
    formatted = []
    for i, entry in enumerate(schedule):
        formatted_entry = {
            "day_number": entry.get("day", i + 1),
            "day_label": f"Day {entry.get('day', i + 1)}",
            "subject": entry.get("subject", ""),
            "topic": entry.get("topic", ""),
            "hours": entry.get("hours", 0),
            "priority": entry.get("priority", "normal"),
            "status": entry.get("status", "pending"),
            "tips": entry.get("tips", ""),
        }
        formatted.append(formatted_entry)
    return formatted


def calculate_study_streak(
    last_study_date: Optional[date],
    current_streak: int,
) -> dict:
    """
    Calculate study streak status and metadata.
    
    Args:
        last_study_date: Date of last study session.
        current_streak: Current streak count.
    
    Returns:
        Dict with streak info including status:
        - "active": Studied today
        - "at_risk": Didn't study today but streak is still alive
        - "broken": Streak is broken (missed more than 1 day)
    """
    today = date.today()
    
    if last_study_date is None:
        return {
            "current_streak": 0,
            "streak_status": "broken",
            "days_since_last_study": None,
            "message": "Start studying to build your streak! 🚀",
        }
    
    days_since = (today - last_study_date).days
    
    if days_since == 0:
        status = "active"
        message = f"🔥 {current_streak}-day streak! You studied today!"
    elif days_since == 1:
        status = "at_risk"
        message = f"⚡ {current_streak}-day streak! Study today to keep it going!"
    else:
        status = "broken"
        message = f"💪 Your streak was reset. Start a new one today!"
    
    return {
        "current_streak": current_streak if days_since <= 1 else 0,
        "streak_status": status,
        "days_since_last_study": days_since,
        "message": message,
    }


def count_topics_in_syllabus(syllabus: dict[str, list[str]]) -> int:
    """
    Count total number of topics across all subjects in a syllabus.
    
    Args:
        syllabus: Dict mapping subjects to topic lists.
    
    Returns:
        Total topic count.
    
    Example:
        >>> syllabus = {"Math": ["Algebra", "Calculus"], "Physics": ["Mechanics"]}
        >>> count_topics_in_syllabus(syllabus)
        3
    """
    return sum(len(topics) for topics in syllabus.values())


def distribute_hours(
    hours_per_day: float,
    subjects: list[str],
    intensity: str,
    weak_subjects: list[str] | None = None,
) -> dict[str, float]:
    """
    Distribute daily study hours across subjects based on intensity.
    
    Weak subjects get more time allocation:
    - Normal subjects: base hours
    - Weak subjects: base hours * 1.5

    Args:
        hours_per_day: Total hours available per day.
        subjects: List of all subjects.
        intensity: Study intensity (low/medium/high).
        weak_subjects: Subjects that need extra attention.
    
    Returns:
        Dict mapping subject names to hours per day.
    """
    weak = weak_subjects or []
    
    # Intensity multipliers for focus sessions
    intensity_multiplier = {"low": 0.8, "medium": 1.0, "high": 1.2}
    multiplier = intensity_multiplier.get(intensity, 1.0)
    
    # Calculate weights (weak subjects get 1.5x weight)
    weights = {}
    for subject in subjects:
        weights[subject] = 1.5 if subject in weak else 1.0
    
    total_weight = sum(weights.values())
    
    # Distribute hours proportionally
    distribution = {}
    for subject in subjects:
        base_hours = (weights[subject] / total_weight) * hours_per_day
        distribution[subject] = round(base_hours * multiplier, 1)
    
    return distribution


def generate_day_schedule(
    day_number: int,
    subject: str,
    topics: list[str],
    hours: float,
    intensity: str,
) -> list[dict]:
    """
    Generate a single day's schedule entries.
    
    Creates time blocks for each topic based on available hours
    and study intensity.
    """
    if not topics:
        return []
    
    hours_per_topic = round(hours / len(topics), 1) if topics else 0
    
    entries = []
    for topic in topics:
        entries.append({
            "day": day_number,
            "subject": subject,
            "topic": topic,
            "hours": hours_per_topic,
            "priority": "high" if intensity == "high" else "normal",
            "status": "pending",
            "tips": f"Focus on understanding core concepts of {topic}",
        })
    
    return entries
