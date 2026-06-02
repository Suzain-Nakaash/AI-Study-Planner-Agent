"""
Pydantic Schemas — Request/Response Validation Models

Pydantic schemas serve as the "contract" between the API and its clients.
They validate incoming data (requests) and structure outgoing data (responses).

Key Benefits:
    - Automatic validation: Invalid data is rejected with clear error messages
    - Documentation: FastAPI auto-generates OpenAPI docs from these schemas
    - Type safety: Your IDE provides autocomplete and type checking
    - Serialization: Automatic conversion between JSON and Python objects

Naming Convention:
    - *Request: Incoming data from the client
    - *Response: Outgoing data to the client
    - *Base: Shared fields between request and response
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ============================================================
# STUDY PLAN SCHEMAS
# ============================================================

class StudyPlanRequest(BaseModel):
    """
    Request schema for creating a new study plan.

    This is what the client sends when requesting a new AI-generated plan.
    All fields are validated — for example, hours_per_day must be between
    0.5 and 16 hours, and study_intensity must be one of the allowed values.
    """
    exam_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Name of the exam to prepare for",
        examples=["Final Semester Exam 2025"],
    )
    subjects: list[str] = Field(
        ...,
        min_length=1,
        max_length=20,
        description="List of subjects to study",
        examples=[["Mathematics", "Physics", "Chemistry"]],
    )
    hours_per_day: float = Field(
        ...,
        gt=0,
        le=16,
        description="Available study hours per day (0.5 - 16)",
        examples=[4.0],
    )
    study_intensity: str = Field(
        ...,
        description="Study intensity level: low, medium, or high",
        examples=["medium"],
    )

    @field_validator('study_intensity', mode='before')
    @classmethod
    def normalize_intensity(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        v = v.lower()
        mapping = {
            "light": "low",
            "moderate": "medium",
            "intensive": "high"
        }
        mapped = mapping.get(v, v)
        if mapped not in ["low", "medium", "high"]:
            raise ValueError(
                "String should match pattern '^(low|medium|high)$'")
        return mapped

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "exam_name": "Final Semester Exam 2025",
                    "subjects": ["Mathematics", "Physics", "Chemistry"],
                    "hours_per_day": 4.0,
                    "study_intensity": "medium",
                }
            ]
        }
    }


class StudyPlanResponse(BaseModel):
    """
    Response schema for a study plan.

    Returns the complete plan including AI-generated syllabus and schedule.
    """
    id: int
    exam_name: str
    subjects: list[str]
    hours_per_day: float
    study_intensity: str
    syllabus: Optional[dict] = None
    schedule: Optional[list[dict]] = None
    total_topics: int = 0
    completed_count: int = 0
    progress_percentage: float = 0.0
    status: str = "active"
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}  # Allows creating from ORM model


class StudyPlanListResponse(BaseModel):
    """Response schema for listing multiple study plans."""
    plans: list[StudyPlanResponse]
    total_count: int


# ============================================================
# PROGRESS SCHEMAS
# ============================================================

class ProgressUpdate(BaseModel):
    """
    Request schema for logging study progress.

    Sent when a student completes studying a topic.
    """
    plan_id: int = Field(..., description="ID of the study plan")
    subject: str = Field(..., min_length=1, description="Subject name")
    topic: str = Field(..., min_length=1,
                       description="Topic name that was studied")
    completed: bool = Field(
        True, description="Whether the topic was completed")
    score: Optional[float] = Field(
        None,
        ge=0,
        le=100,
        description="Self-assessed understanding score (0-100)",
    )
    time_spent_minutes: int = Field(
        0,
        ge=0,
        description="Time spent studying this topic in minutes",
    )
    notes: Optional[str] = Field(None, description="Optional study notes")
    difficulty_rating: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="Difficulty rating (1=easy, 5=very hard)",
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "plan_id": 1,
                    "subject": "Mathematics",
                    "topic": "Quadratic Equations",
                    "completed": True,
                    "score": 75.0,
                    "time_spent_minutes": 45,
                    "difficulty_rating": 3,
                }
            ]
        }
    }


class ProgressResponse(BaseModel):
    """Response schema after logging progress."""
    message: str
    plan_id: int
    progress_percentage: float
    completed_count: int
    total_topics: int
    study_streak: Optional[int] = None


class ProgressDetailResponse(BaseModel):
    """Detailed progress response with log history."""
    plan_id: int
    progress_percentage: float
    completed_count: int
    total_topics: int
    completed_topics: list[str]
    weak_subjects: list[str]
    logs: list[dict]


class StreakResponse(BaseModel):
    """Response schema for study streak information."""
    current_streak: int
    longest_streak: int
    last_study_date: Optional[str] = None
    streak_status: str  # "active", "at_risk", "broken"


# ============================================================
# AI INSIGHTS SCHEMAS
# ============================================================

class AIInsightsResponse(BaseModel):
    """
    Response schema for AI-generated insights.

    Contains the full AI analysis including identified weaknesses,
    personalized recommendations, and study tips.
    """
    id: Optional[int] = None
    plan_id: int
    insight_type: str
    content: str
    weak_subjects: list[str] = []
    recommendations: list[str] = []
    study_tips: list[str] = []
    progress_snapshot: Optional[float] = None
    generated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AIInsightsListResponse(BaseModel):
    """Response schema for listing multiple insights."""
    insights: list[AIInsightsResponse]
    total_count: int


# ============================================================
# AUTHENTICATION SCHEMAS (Bonus Feature)
# ============================================================

class UserCreate(BaseModel):
    """Request schema for user registration."""
    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="Unique username",
        examples=["john_doe"],
    )
    email: str = Field(
        ...,
        description="Valid email address",
        examples=["john@example.com"],
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=100,
        description="Password (min 6 characters)",
    )


class UserLogin(BaseModel):
    """Request schema for user login."""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


class UserResponse(BaseModel):
    """Response schema for user profile."""
    id: int
    username: str
    email: str
    study_streak: int = 0
    longest_streak: int = 0
    last_study_date: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """Response schema for JWT authentication token."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============================================================
# GRAPH DEBUG SCHEMAS
# ============================================================

class GraphVisualizationResponse(BaseModel):
    """Response schema for graph visualization."""
    mermaid_diagram: str
    node_count: int
    edge_count: int
    description: str


class HealthCheckResponse(BaseModel):
    """Response schema for health check endpoint."""
    status: str = "healthy"
    app_name: str
    version: str
    database: str = "connected"


# ============================================================
# GENERIC RESPONSE SCHEMAS
# ============================================================

class MessageResponse(BaseModel):
    """Generic message response."""
    message: str
    success: bool = True
