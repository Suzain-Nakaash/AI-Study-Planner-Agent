"""
Database Models — SQLAlchemy ORM Definitions

This module defines all database tables as Python classes using SQLAlchemy's
ORM (Object-Relational Mapping). Each class maps to a database table, and
each attribute maps to a column.

Tables:
    - User: Stores user accounts and study streak data
    - StudyPlan: Stores generated study plans with schedules
    - ProgressLog: Tracks completed topics and scores
    - AIInsight: Stores AI-generated analysis and recommendations

Relationships:
    User ──1:N──> StudyPlan ──1:N──> ProgressLog
                            ──1:N──> AIInsight
"""

import json
from datetime import datetime, date
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime, Date,
    ForeignKey, JSON
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


class User(Base):
    """
    User account model.
    
    Stores authentication info and tracks the user's daily study streak.
    The streak is a gamification feature that encourages consistent studying.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Gamification: Study streak tracking
    study_streak = Column(Integer, default=0)          # Current consecutive days
    longest_streak = Column(Integer, default=0)         # All-time best streak
    last_study_date = Column(Date, nullable=True)       # For streak calculation
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships — a user can have many study plans
    study_plans = relationship("StudyPlan", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', streak={self.study_streak})>"


class StudyPlan(Base):
    """
    Study Plan model.
    
    Stores all data for a generated study plan including:
    - User inputs (exam name, subjects, hours, intensity)
    - AI-generated outputs (syllabus, schedule)
    - Current status tracking
    
    The 'subjects', 'syllabus', and 'schedule' columns use JSON type
    to store complex nested data structures directly in SQLite.
    """
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    # ---- User Inputs ----
    exam_name = Column(String(200), nullable=False)
    subjects = Column(JSON, nullable=False)                # ["Math", "Physics", ...]
    hours_per_day = Column(Float, nullable=False)
    study_intensity = Column(String(20), nullable=False)   # "low", "medium", "high"
    
    # ---- AI-Generated Content ----
    syllabus = Column(JSON, nullable=True)                 # {"Math": ["Algebra", ...], ...}
    schedule = Column(JSON, nullable=True)                 # [{day, subject, topic, hours}, ...]
    
    # ---- Progress Tracking ----
    total_topics = Column(Integer, default=0)
    completed_count = Column(Integer, default=0)
    progress_percentage = Column(Float, default=0.0)
    status = Column(String(20), default="active")          # active, completed, paused
    
    # ---- Timestamps ----
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="study_plans")
    progress_logs = relationship("ProgressLog", back_populates="study_plan", cascade="all, delete-orphan")
    ai_insights = relationship("AIInsight", back_populates="study_plan", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<StudyPlan(id={self.id}, exam='{self.exam_name}', progress={self.progress_percentage}%)>"


class ProgressLog(Base):
    """
    Progress Log model.
    
    Tracks individual topic completions. Each time a student finishes
    studying a topic, a new ProgressLog entry is created with:
    - Which topic was completed
    - How well they understood it (score)
    - How long they spent studying
    
    This data feeds into the AI's progress analysis and weak subject detection.
    """
    __tablename__ = "progress_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id"), nullable=False, index=True)
    
    # ---- Progress Details ----
    subject = Column(String(100), nullable=False)
    topic = Column(String(200), nullable=False)
    completed = Column(Boolean, default=False)
    score = Column(Float, nullable=True)                   # 0-100 self-assessed score
    time_spent_minutes = Column(Integer, default=0)
    
    # ---- Notes ----
    notes = Column(Text, nullable=True)                    # Optional study notes
    difficulty_rating = Column(Integer, nullable=True)     # 1-5 difficulty rating
    
    # ---- Timestamp ----
    logged_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    study_plan = relationship("StudyPlan", back_populates="progress_logs")

    def __repr__(self) -> str:
        return f"<ProgressLog(id={self.id}, topic='{self.topic}', completed={self.completed})>"


class AIInsight(Base):
    """
    AI Insight model.
    
    Stores AI-generated analysis results. Each time the AI analyzes
    a student's progress, it generates insights including:
    - Overall analysis text
    - Identified weak subjects
    - Personalized recommendations
    - Study tips and motivation
    
    Historical insights are preserved to show progress trends over time.
    """
    __tablename__ = "ai_insights"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey("study_plans.id"), nullable=False, index=True)
    
    # ---- Insight Content ----
    insight_type = Column(String(50), nullable=False)      # "progress", "weakness", "revision", "recovery"
    content = Column(Text, nullable=True)                  # Main analysis text
    weak_subjects = Column(JSON, nullable=True)            # ["Physics", "Chemistry"]
    recommendations = Column(JSON, nullable=True)          # ["Focus on ...", ...]
    study_tips = Column(JSON, nullable=True)               # ["Try spaced repetition", ...]
    
    # ---- Metadata ----
    progress_snapshot = Column(Float, nullable=True)       # Progress % at time of insight
    generated_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    study_plan = relationship("StudyPlan", back_populates="ai_insights")

    def __repr__(self) -> str:
        return f"<AIInsight(id={self.id}, type='{self.insight_type}', plan_id={self.plan_id})>"
