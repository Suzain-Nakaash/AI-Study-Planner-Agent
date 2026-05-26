# 🎓 AI Study Planner Agent

> An AI-powered study planning backend built with **LangGraph**, **FastAPI**, and **OpenAI** — designed as a portfolio project demonstrating real-world AI agent architecture.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green?logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-purple)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-orange?logo=openai)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [LangGraph Workflow](#-langgraph-workflow)
- [Tech Stack](#-tech-stack)
- [Folder Structure](#-folder-structure)
- [Installation](#-installation)
- [Environment Setup](#-environment-setup)
- [Running the Server](#-running-the-server)
- [API Documentation](#-api-documentation)
- [API Examples](#-api-examples)
- [LangGraph Concepts Explained](#-langgraph-concepts-explained)
- [Database Schema](#-database-schema)
- [Contributing](#-contributing)

---

## 🎯 Overview

This project is a **production-style AI study planner** that demonstrates how to build intelligent agent workflows using **LangGraph**. It takes a student's exam details and uses AI to:

1. 📚 Generate comprehensive syllabus topics
2. 📅 Create an optimized day-by-day study schedule
3. 📊 Track and analyze study progress
4. 🧠 Generate personalized AI insights
5. 🔄 Dynamically adjust schedules based on performance

The backend showcases **core LangGraph concepts**: state management, nodes, edges, conditional routing, and memory — all wrapped in a clean, beginner-friendly FastAPI application.

---

## ✨ Features

### Core Features
- **AI-Generated Study Plans** — GPT-powered syllabus and schedule creation
- **LangGraph Workflow** — Multi-step AI orchestration with conditional routing
- **Progress Tracking** — Log completed topics with scores and time tracking
- **Weak Subject Detection** — Automatic identification of struggling areas
- **Dynamic Schedule Adjustment** — AI regenerates schedules based on progress
- **AI Insights** — Personalized performance analysis and recommendations

### Bonus Features
- 🔐 **JWT Authentication** — User registration and login
- 🔥 **Study Streak System** — Gamification with consecutive day tracking
- 🔌 **WebSocket Support** — Real-time progress updates
- 📈 **Graph Visualization** — Mermaid diagram export of the workflow
- 📊 **Performance Trends** — Historical progress tracking

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Application                    │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │  Routes   │  │  Routes   │  │  Routes   │  │ Routes  │ │
│  │  (Auth)   │  │  (Plans)  │  │(Progress) │  │(Insight)│ │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬────┘ │
│       │              │              │              │      │
│  ┌────▼──────────────▼──────────────▼──────────────▼────┐│
│  │                  Services Layer                       ││
│  │  (StudyPlanService, AIService, AuthService)          ││
│  └────┬──────────────┬──────────────────────────────────┘│
│       │              │                                    │
│  ┌────▼────┐    ┌────▼─────────────────────────┐         │
│  │Database │    │     LangGraph Workflow         │         │
│  │ (CRUD)  │    │  ┌───┐ ┌───┐ ┌───┐ ┌───┐    │         │
│  │         │    │  │ N1├─┤ N2├─┤ N3├─┤ N4│... │         │
│  └────┬────┘    │  └───┘ └───┘ └─┬─┘ └───┘    │         │
│       │         │                │              │         │
│  ┌────▼────┐    │         ┌──────▼──────┐       │         │
│  │ SQLite  │    │         │ Conditional │       │         │
│  │   DB    │    │         │  Routing    │       │         │
│  └─────────┘    │         └─────────────┘       │         │
│                 └───────────────────────────────┘         │
│                                                          │
│  ┌──────────────────────────────────────────────────┐    │
│  │              Memory / Persistence                 │    │
│  │  (User history, performance trends, streaks)     │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 🔄 LangGraph Workflow

The AI agent follows this multi-step workflow:

```mermaid
graph TD
    START([🟢 START]) --> generate_topics[📚 Generate Topics]
    generate_topics --> create_schedule[📅 Create Schedule]
    create_schedule --> analyze_progress[📊 Analyze Progress]
    analyze_progress --> decision{Progress < 50%?}
    decision -->|Yes ⚠️| recovery_schedule[🚨 Recovery Schedule]
    decision -->|No ✅| revision_strategy[📝 Revision Strategy]
    recovery_schedule --> generate_insights[🧠 Generate Insights]
    revision_strategy --> generate_insights
    generate_insights --> adjust_schedule[🔧 Adjust Schedule]
    adjust_schedule --> END([🔴 END])
```

### Workflow Steps

| Step | Node | Description |
|------|------|-------------|
| 1 | **Generate Topics** | AI creates syllabus topics for each subject |
| 2 | **Create Schedule** | AI builds a day-by-day study plan |
| 3 | **Analyze Progress** | Calculates completion % and identifies weak areas |
| 4 | **Conditional Route** | Routes to recovery OR revision based on progress |
| 5 | **Generate Insights** | AI produces personalized recommendations |
| 6 | **Adjust Schedule** | Finalizes and optimizes the schedule |

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| **Python 3.11+** | Core language |
| **FastAPI** | Async web framework |
| **LangGraph** | AI workflow orchestration |
| **LangChain** | LLM integration framework |
| **OpenAI GPT-4o-mini** | AI text generation |
| **SQLAlchemy** | Database ORM |
| **SQLite** | Lightweight database |
| **Pydantic** | Data validation |
| **python-jose** | JWT authentication |
| **passlib** | Password hashing |

---

## 📁 Folder Structure

```
backend/
│
├── app/
│   ├── __init__.py                 # App package initialization
│   ├── main.py                     # FastAPI entry point, routes, middleware
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py             # Environment variables (pydantic-settings)
│   │
│   ├── routes/                     # API endpoint definitions
│   │   ├── auth.py                 # JWT auth: register, login, profile
│   │   ├── study_plans.py          # CRUD: generate, list, get, delete plans
│   │   ├── progress.py             # Progress tracking and streak endpoints
│   │   ├── insights.py             # AI insights generation and retrieval
│   │   └── graph_debug.py          # Graph visualization and debugging
│   │
│   ├── services/                   # Business logic layer
│   │   ├── ai_service.py           # OpenAI API wrapper
│   │   ├── study_plan_service.py   # Plan lifecycle orchestration
│   │   └── auth_service.py         # JWT and password management
│   │
│   ├── graphs/                     # LangGraph workflow definitions
│   │   ├── state.py                # Strongly-typed state (TypedDict)
│   │   └── study_planner_graph.py  # Graph: nodes, edges, routing
│   │
│   ├── nodes/                      # Individual LangGraph nodes
│   │   ├── generate_topics_node.py # AI syllabus generation
│   │   ├── create_schedule_node.py # AI schedule creation
│   │   ├── analyze_progress_node.py# Progress calculation
│   │   ├── recovery_schedule_node.py# Intensive catch-up (progress<50%)
│   │   ├── revision_strategy_node.py# Consolidation (progress>=50%)
│   │   ├── generate_insights_node.py# AI performance analysis
│   │   └── adjust_schedule_node.py # Final schedule optimization
│   │
│   ├── models/
│   │   └── database_models.py      # SQLAlchemy ORM models
│   │
│   ├── database/
│   │   ├── connection.py           # Engine, session, dependencies
│   │   └── crud.py                 # Database CRUD operations
│   │
│   ├── schemas/
│   │   └── schemas.py              # Pydantic request/response models
│   │
│   ├── utils/
│   │   ├── logger.py               # Color-coded structured logging
│   │   └── helpers.py              # Pure utility functions
│   │
│   └── memory/
│       └── persistence.py          # SQLite-backed user history
│
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
└── README.md                       # This file!
```

---

## 🚀 Installation

### Prerequisites

- **Python 3.11+** installed
- **OpenAI API key** ([Get one here](https://platform.openai.com/api-keys))
- **Git** for cloning

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/AI-Study-Planner-Agent.git
cd AI-Study-Planner-Agent
```

### Step 2: Create a Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

---

## ⚙️ Environment Setup

### Step 1: Create your `.env` file

```bash
cp .env.example .env
```

### Step 2: Add your OpenAI API key

Edit the `.env` file and add your key:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
MODEL_NAME=gpt-4o-mini
DATABASE_URL=sqlite:///./study_planner.db
SECRET_KEY=your-secret-key-generate-a-random-one
DEBUG=true
```

### Step 3: Generate a secret key (for JWT)

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and paste it as `SECRET_KEY` in your `.env` file.

---

## ▶️ Running the Server

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO  │ Starting AI Study Planner Agent...
INFO  │ Database tables created/verified
INFO  │ All API routes registered
INFO  │ Uvicorn running on http://0.0.0.0:8000
```

### Access the API

| URL | Description |
|-----|-------------|
| http://localhost:8000 | Health check |
| http://localhost:8000/docs | Swagger UI (interactive API docs) |
| http://localhost:8000/redoc | ReDoc (alternative API docs) |

---

## 📖 API Documentation

### Study Plans

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/plans/generate` | Generate a new AI study plan |
| `GET` | `/api/plans` | List all study plans |
| `GET` | `/api/plans/{id}` | Get a specific plan |
| `PUT` | `/api/plans/{id}/regenerate` | Regenerate schedule |
| `DELETE` | `/api/plans/{id}` | Delete a plan |

### Progress Tracking

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/progress/update` | Log study progress |
| `GET` | `/api/progress/{plan_id}` | Get progress details |
| `GET` | `/api/progress/{plan_id}/streak` | Get study streak |

### AI Insights

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/insights/{plan_id}/generate` | Generate AI insights |
| `GET` | `/api/insights/{plan_id}` | Get stored insights |

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Register new user |
| `POST` | `/api/auth/login` | Login and get JWT |
| `GET` | `/api/auth/me` | Get current user |

### Graph Debug

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/graph/visualize` | Get workflow Mermaid diagram |
| `GET` | `/api/graph/state-schema` | Get state schema |

---

## 📝 API Examples

### Generate a Study Plan

**Request:**
```bash
curl -X POST http://localhost:8000/api/plans/generate \
  -H "Content-Type: application/json" \
  -d '{
    "exam_name": "Final Semester Exam 2025",
    "subjects": ["Mathematics", "Physics", "Chemistry"],
    "hours_per_day": 4.0,
    "study_intensity": "medium"
  }'
```

**Response:**
```json
{
  "id": 1,
  "exam_name": "Final Semester Exam 2025",
  "subjects": ["Mathematics", "Physics", "Chemistry"],
  "hours_per_day": 4.0,
  "study_intensity": "medium",
  "syllabus": {
    "Mathematics": ["Linear Algebra", "Calculus", "Probability", "..."],
    "Physics": ["Classical Mechanics", "Thermodynamics", "..."],
    "Chemistry": ["Organic Chemistry", "Chemical Bonding", "..."]
  },
  "schedule": [
    {
      "day": 1,
      "subject": "Mathematics",
      "topic": "Linear Algebra Basics",
      "hours": 1.5,
      "priority": "high",
      "tips": "Start with matrix operations"
    }
  ],
  "total_topics": 30,
  "progress_percentage": 0.0,
  "status": "active",
  "created_at": "2025-01-15T10:30:00"
}
```

### Log Study Progress

**Request:**
```bash
curl -X POST http://localhost:8000/api/progress/update \
  -H "Content-Type: application/json" \
  -d '{
    "plan_id": 1,
    "subject": "Mathematics",
    "topic": "Linear Algebra Basics",
    "completed": true,
    "score": 85.0,
    "time_spent_minutes": 60,
    "difficulty_rating": 3
  }'
```

**Response:**
```json
{
  "message": "Progress logged for 'Linear Algebra Basics' ✅",
  "plan_id": 1,
  "progress_percentage": 3.3,
  "completed_count": 1,
  "total_topics": 30,
  "study_streak": 1
}
```

### Generate AI Insights

**Request:**
```bash
curl -X POST http://localhost:8000/api/insights/1/generate
```

**Response:**
```json
{
  "plan_id": 1,
  "insight_type": "progress",
  "content": "You've made a great start with Mathematics! Your score of 85% on Linear Algebra shows strong foundational understanding...",
  "weak_subjects": [],
  "recommendations": [
    "Continue with Calculus next as it builds on Linear Algebra",
    "Allocate 30 minutes for Physics review before moving forward",
    "Try practice problems for reinforcement"
  ],
  "study_tips": [
    "Use the Pomodoro technique: 25 min study, 5 min break",
    "Create summary flashcards after each topic",
    "Review yesterday's topic for 10 min before starting new material"
  ],
  "progress_snapshot": 3.3
}
```

---

## 🧠 LangGraph Concepts Explained

### 1. State Management

The **state** is a shared data structure (TypedDict) that flows through the entire workflow. Think of it as the "memory" of the current execution.

```python
class StudyPlannerState(TypedDict, total=False):
    exam_name: str                        # User input
    subjects: list[str]                   # User input
    syllabus: dict[str, list[str]]        # Generated by AI
    generated_schedule: list[dict]        # Generated by AI
    progress_percentage: float            # Calculated
    weak_subjects: list[str]              # Analyzed
    ai_insights: str                      # AI analysis
    recommendations: list[str]            # AI suggestions
```

### 2. Nodes

**Nodes** are Python functions that process the state. Each node:
- Receives the full state
- Performs its specific task
- Returns a **partial** state update

```python
async def generate_topics_node(state: StudyPlannerState) -> dict:
    # Read from state
    subjects = state["subjects"]
    # Process (call AI)
    syllabus = await ai.generate_topics(subjects)
    # Return ONLY what changed
    return {"syllabus": syllabus}
```

### 3. Edges

**Edges** connect nodes and define execution order:

```python
# Normal edge: always go from A to B
workflow.add_edge("generate_topics", "create_schedule")

# Entry/exit points
workflow.add_edge(START, "generate_topics")
workflow.add_edge("adjust_schedule", END)
```

### 4. Conditional Routing

**Conditional edges** enable dynamic routing based on state values:

```python
def route_by_progress(state) -> str:
    if state["progress_percentage"] < 50:
        return "recovery_schedule"    # Student is behind
    return "revision_strategy"        # Student is on track

workflow.add_conditional_edges(
    "analyze_progress",    # After this node...
    route_by_progress,     # Run this function to decide next node
    {
        "recovery_schedule": "recovery_schedule",
        "revision_strategy": "revision_strategy",
    }
)
```

### 5. Memory / Persistence

**Short-term memory**: The LangGraph state (exists during one workflow run)  
**Long-term memory**: SQLite database (persists across runs)

```python
# Save to long-term memory
crud.save_ai_insight(db, plan_id, insights)

# Load from long-term memory
history = memory.get_user_study_history(user_id)
```

---

## 🗄️ Database Schema

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    users      │     │ study_plans   │     │progress_logs │
├──────────────┤     ├──────────────┤     ├──────────────┤
│ id           │◄──┐ │ id           │◄──┐ │ id           │
│ username     │   │ │ user_id (FK) │   │ │ plan_id (FK) │
│ email        │   └─│ exam_name    │   └─│ subject      │
│ hashed_pwd   │     │ subjects     │     │ topic        │
│ study_streak │     │ syllabus     │     │ completed    │
│ longest_strk │     │ schedule     │     │ score        │
│ last_study   │     │ progress_%   │     │ time_spent   │
│ created_at   │     │ status       │     │ logged_at    │
└──────────────┘     └──────┬───────┘     └──────────────┘
                            │
                     ┌──────▼───────┐
                     │  ai_insights  │
                     ├──────────────┤
                     │ id           │
                     │ plan_id (FK) │
                     │ insight_type │
                     │ content      │
                     │ weak_subjects│
                     │ recommend.   │
                     │ study_tips   │
                     │ generated_at │
                     └──────────────┘
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m 'Add my feature'`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

### Code Style

- Use type hints for all function parameters and returns
- Add docstrings to all public functions and classes
- Follow PEP 8 naming conventions
- Keep functions focused on a single responsibility

---

## 📄 License

This project is licensed under the MIT License.

---

**Built with ❤️ using LangGraph, FastAPI, and OpenAI**
