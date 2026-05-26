"""
AI Service — OpenAI API Integration

This module wraps the OpenAI API client and provides high-level methods
for generating AI completions. It handles:

    - Client initialization with API key
    - System/user prompt construction
    - JSON mode for structured outputs
    - Error handling and retries
    - Token usage logging

The service uses the modern OpenAI Python SDK (v1+) with async support.

Usage:
    from app.services.ai_service import AIService
    
    ai = AIService()
    response = await ai.generate_completion("Generate 5 math topics")
"""

import json
from typing import Optional

from openai import AsyncOpenAI

from app.config.settings import get_settings
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


class AIService:
    """
    Async wrapper around the OpenAI API.
    
    This service centralizes all AI interactions so that:
    1. API key management is in one place
    2. Error handling is consistent
    3. All calls are logged
    4. It's easy to swap models or providers later
    """

    def __init__(self, model: Optional[str] = None):
        """
        Initialize the AI service.
        
        Args:
            model: Override the default model from settings.
        """
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = model or settings.MODEL_NAME
        logger.info(f"AI Service initialized with model: {self.model}")

    async def generate_completion(
        self,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """
        Generate a text completion from OpenAI.
        
        This is the core method — it sends a prompt to the AI and returns
        the text response. All other methods in this class build on this one.
        
        Args:
            user_prompt: The main prompt/question to send.
            system_prompt: Optional system instructions that set the AI's behavior.
            temperature: Creativity level (0=deterministic, 1=creative).
            max_tokens: Maximum response length.
        
        Returns:
            The AI's text response.
        
        Raises:
            Exception: If the OpenAI API call fails.
        """
        # Build the message array (system + user)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        try:
            logger.debug(f"Sending prompt to OpenAI ({self.model})...")
            
            # Call the OpenAI API using the modern SDK syntax
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            # Extract the response text
            result = response.choices[0].message.content
            
            # Log token usage for monitoring costs
            usage = response.usage
            logger.info(
                f"OpenAI response received — "
                f"prompt_tokens={usage.prompt_tokens}, "
                f"completion_tokens={usage.completion_tokens}, "
                f"total_tokens={usage.total_tokens}"
            )

            return result.strip()

        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}", exc_info=True)
            raise

    async def generate_json_completion(
        self,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.5,
        max_tokens: int = 3000,
    ) -> dict:
        """
        Generate a structured JSON response from OpenAI.
        
        Uses OpenAI's JSON mode to ensure the response is valid JSON.
        This is perfect for generating structured data like syllabi and schedules.
        
        Args:
            user_prompt: The prompt (should ask for JSON output).
            system_prompt: System instructions (should mention JSON format).
            temperature: Lower is better for structured output.
            max_tokens: Maximum response length.
        
        Returns:
            Parsed JSON as a Python dict.
        """
        # Always include JSON instruction in system prompt
        json_system = (system_prompt or "") + (
            "\n\nIMPORTANT: You must respond with valid JSON only. "
            "No markdown, no explanations — just the JSON object."
        )

        messages = [
            {"role": "system", "content": json_system},
            {"role": "user", "content": user_prompt},
        ]

        try:
            logger.debug(f"Sending JSON request to OpenAI ({self.model})...")

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},  # Force JSON output
            )

            result = response.choices[0].message.content
            
            # Log usage
            usage = response.usage
            logger.info(
                f"OpenAI JSON response — "
                f"tokens={usage.total_tokens}"
            )

            # Parse the JSON response
            parsed = json.loads(result)
            return parsed

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.error(f"Raw response: {result}")
            raise ValueError(f"AI returned invalid JSON: {e}")
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}", exc_info=True)
            raise

    async def generate_topics(
        self,
        exam_name: str,
        subjects: list[str],
        intensity: str,
    ) -> dict[str, list[str]]:
        """
        Generate syllabus topics for each subject.
        
        Args:
            exam_name: Name of the exam.
            subjects: List of subject names.
            intensity: Study intensity (affects topic count).
        
        Returns:
            Dict mapping subjects to topic lists.
            Example: {"Math": ["Algebra", "Calculus", ...]}
        """
        topic_counts = {"low": "5-7", "medium": "8-12", "high": "12-15"}
        count_range = topic_counts.get(intensity, "8-12")

        system_prompt = (
            "You are an expert academic curriculum designer. Generate comprehensive "
            "syllabus topics for exam preparation. Each topic should be specific and "
            "actionable for study purposes."
        )

        user_prompt = f"""Generate a detailed syllabus for the following exam preparation:

Exam: {exam_name}
Subjects: {', '.join(subjects)}
Study Intensity: {intensity}

For each subject, generate {count_range} key topics that a student must study.
Topics should be ordered from fundamental to advanced.

Return as JSON in this exact format:
{{
    "syllabus": {{
        "Subject Name": ["Topic 1", "Topic 2", "Topic 3", ...]
    }}
}}

Generate topics for ALL subjects listed above."""

        result = await self.generate_json_completion(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
        )
        
        return result.get("syllabus", result)

    async def generate_schedule(
        self,
        exam_name: str,
        syllabus: dict[str, list[str]],
        hours_per_day: float,
        intensity: str,
    ) -> list[dict]:
        """
        Generate a day-by-day study schedule.
        
        Takes the syllabus and creates an optimized schedule that:
        - Distributes topics across available days
        - Alternates between subjects for variety
        - Includes breaks and revision days
        """
        system_prompt = (
            "You are an expert study planner. Create an optimal day-by-day "
            "study schedule that maximizes learning efficiency through "
            "spaced repetition and interleaved practice."
        )

        user_prompt = f"""Create a detailed study schedule:

Exam: {exam_name}
Hours per day: {hours_per_day}
Intensity: {intensity}

Syllabus:
{json.dumps(syllabus, indent=2)}

Create a day-by-day schedule. For each day, specify:
- day (number)
- subject
- topic  
- hours (study time for this topic)
- priority (high/medium/low)
- tips (brief study tip for this topic)

Return JSON in this format:
{{
    "schedule": [
        {{"day": 1, "subject": "Math", "topic": "Algebra Basics", "hours": 1.5, "priority": "high", "tips": "Start with fundamentals"}},
        ...
    ],
    "total_days": 30,
    "revision_days": [25, 26, 27, 28, 29, 30]
}}"""

        result = await self.generate_json_completion(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=4000,
        )

        return result.get("schedule", [])

    async def analyze_performance(
        self,
        exam_name: str,
        subjects: list[str],
        completed_topics: list[str],
        weak_subjects: list[str],
        progress_percentage: float,
        syllabus: dict[str, list[str]],
    ) -> dict:
        """
        Analyze student performance and generate insights.
        
        The AI examines the student's progress and identifies:
        - Strengths and weaknesses
        - Areas needing more attention
        - Personalized recommendations
        - Motivational insights
        """
        system_prompt = (
            "You are an expert educational psychologist and study coach. "
            "Analyze the student's performance data and provide actionable, "
            "encouraging insights. Be specific and practical."
        )

        user_prompt = f"""Analyze this student's study progress:

Exam: {exam_name}
Subjects: {', '.join(subjects)}
Overall Progress: {progress_percentage}%
Completed Topics: {', '.join(completed_topics) if completed_topics else 'None yet'}
Weak Subjects: {', '.join(weak_subjects) if weak_subjects else 'None identified'}

Full Syllabus:
{json.dumps(syllabus, indent=2)}

Provide a comprehensive analysis in JSON format:
{{
    "overall_analysis": "A detailed paragraph analyzing the student's current position",
    "weak_subjects": ["subject1", "subject2"],
    "recommendations": ["Specific actionable recommendation 1", "..."],
    "study_tips": ["Study tip 1", "..."],
    "motivation": "An encouraging message for the student",
    "risk_level": "low/medium/high",
    "estimated_readiness": "percentage estimate of exam readiness"
}}"""

        return await self.generate_json_completion(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
        )

    async def generate_recovery_plan(
        self,
        exam_name: str,
        weak_subjects: list[str],
        completed_topics: list[str],
        syllabus: dict[str, list[str]],
        hours_per_day: float,
    ) -> dict:
        """
        Generate an intensive recovery schedule for struggling students.
        
        Triggered when progress is below 50%. Focuses on:
        - Catching up on weak subjects
        - Prioritizing high-impact topics
        - Intensive study sessions
        """
        system_prompt = (
            "You are a crisis study coach. The student is behind schedule. "
            "Create an intensive but realistic recovery plan that prioritizes "
            "the most important topics for exam success."
        )

        user_prompt = f"""URGENT: Student is behind schedule and needs a recovery plan.

Exam: {exam_name}
Available hours/day: {hours_per_day}
Weak Subjects: {', '.join(weak_subjects)}
Already Completed: {', '.join(completed_topics) if completed_topics else 'Very few topics'}

Remaining Syllabus:
{json.dumps(syllabus, indent=2)}

Create an intensive recovery schedule in JSON format:
{{
    "recovery_schedule": [
        {{"day": 1, "subject": "...", "topic": "...", "hours": 2.0, "priority": "critical", "tips": "..."}},
        ...
    ],
    "focus_areas": ["Most important area 1", "..."],
    "dropped_topics": ["Topics that can be skipped if time is short"],
    "strategy": "Brief description of the recovery strategy"
}}"""

        return await self.generate_json_completion(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=4000,
        )

    async def generate_revision_strategy(
        self,
        exam_name: str,
        subjects: list[str],
        completed_topics: list[str],
        weak_subjects: list[str],
        hours_per_day: float,
    ) -> dict:
        """
        Generate a revision strategy for students on track.
        
        Triggered when progress is 50% or above. Focuses on:
        - Consolidating learned material
        - Spaced repetition
        - Practice problems
        - Weak area reinforcement
        """
        system_prompt = (
            "You are an expert study strategist specializing in revision techniques. "
            "The student is on track. Create an effective revision strategy that "
            "consolidates learning and builds exam confidence."
        )

        user_prompt = f"""Student is on track and needs a revision strategy:

Exam: {exam_name}
Available hours/day: {hours_per_day}
Completed Topics: {', '.join(completed_topics)}
Subjects needing reinforcement: {', '.join(weak_subjects) if weak_subjects else 'None'}
All subjects: {', '.join(subjects)}

Create a revision strategy in JSON format:
{{
    "revision_schedule": [
        {{"day": 1, "subject": "...", "topic": "...", "hours": 1.5, "activity": "review/practice/test", "tips": "..."}},
        ...
    ],
    "spaced_repetition_plan": ["Topic to review on day X", "..."],
    "practice_recommendations": ["Practice problem set 1", "..."],
    "strategy": "Brief description of the revision strategy"
}}"""

        return await self.generate_json_completion(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=4000,
        )


# ============================================================
# Singleton instance for convenience
# ============================================================
def get_ai_service() -> AIService:
    """Get a singleton AIService instance."""
    return AIService()
