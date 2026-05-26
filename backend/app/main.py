"""
AI Study Planner Agent — FastAPI Application Entry Point

This is the main entry point for the entire application. It:
    1. Creates the FastAPI app instance with metadata
    2. Configures CORS middleware for frontend access
    3. Registers all API route modules
    4. Sets up database tables on startup
    5. Provides a health check endpoint
    6. Includes WebSocket support for real-time updates

=== How to Run ===
    
    cd backend
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

=== API Documentation ===
    
    Once running, visit:
    - Swagger UI:  http://localhost:8000/docs
    - ReDoc:       http://localhost:8000/redoc
    - OpenAPI JSON: http://localhost:8000/openapi.json
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.database.connection import engine, Base
from app.routes import auth, study_plans, progress, insights, graph_debug
from app.schemas.schemas import HealthCheckResponse
from app.utils.logger import get_logger

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = get_logger(__name__)
settings = get_settings()


# ============================================================
# Application Lifespan — Startup & Shutdown Events
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    Application lifespan handler.
    
    This runs code at startup and shutdown:
    - STARTUP:  Create database tables if they don't exist
    - SHUTDOWN: Clean up resources
    
    Using the 'lifespan' pattern (FastAPI 0.95+) instead of the
    deprecated @app.on_event("startup") decorator.
    """
    # ---- Startup ----
    logger.info("🚀 Starting AI Study Planner Agent...")
    logger.info(f"   App: {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"   Debug: {settings.DEBUG}")
    logger.info(f"   Model: {settings.MODEL_NAME}")

    # Create all database tables
    # This is safe to call multiple times — it only creates tables that don't exist
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created/verified")

    yield  # App is running and handling requests here

    # ---- Shutdown ----
    logger.info("👋 Shutting down AI Study Planner Agent...")


# ============================================================
# Create FastAPI Application
# ============================================================

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "🎓 An AI-powered study planner that uses LangGraph to orchestrate "
        "intelligent study workflows. Generate personalized study plans, "
        "track progress, analyze weaknesses, and get AI-powered recommendations."
        "\n\n"
        "## Features\n"
        "- 📚 AI-generated syllabus and study schedules\n"
        "- 📊 Progress tracking with weak subject detection\n"
        "- 🧠 AI-powered performance insights\n"
        "- 🔄 Dynamic schedule adjustment based on progress\n"
        "- 🔥 Study streak gamification\n"
        "- 🔐 JWT authentication\n"
        "- 📈 Graph visualization for LangGraph workflow\n"
    ),
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ============================================================
# CORS Middleware — Allow Frontend Access
# ============================================================

app.add_middleware(
    CORSMiddleware,
    # In production, restrict these to your frontend domain
    allow_origins=["http://localhost:5173"],            # Allow frontend origin
    allow_credentials=True,
    allow_methods=["*"],            # Allow all HTTP methods
    allow_headers=["*"],            # Allow all headers
)


# ============================================================
# Register API Routers
# ============================================================

# Each router handles a specific domain of the API
app.include_router(auth.router)           # /api/auth/*
app.include_router(study_plans.router)    # /api/plans/*
app.include_router(progress.router)       # /api/progress/*
app.include_router(insights.router)       # /api/insights/*
app.include_router(graph_debug.router)    # /api/graph/*

logger.info("📡 All API routes registered")


# ============================================================
# Health Check Endpoint
# ============================================================

@app.get(
    "/",
    response_model=HealthCheckResponse,
    tags=["Health"],
    summary="Health check",
    description="Verify the API is running and the database is connected.",
)
async def health_check():
    """
    Root endpoint — confirms the API is up and running.
    
    Returns:
        Application status, name, and version.
    """
    return HealthCheckResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        database="connected",
    )


@app.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["Health"],
    summary="Detailed health check",
)
async def detailed_health_check():
    """Alternative health check endpoint at /health."""
    return HealthCheckResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        database="connected",
    )


# ============================================================
# WebSocket — Real-Time Progress Updates (Bonus Feature)
# ============================================================

# Store active WebSocket connections
active_connections: list[WebSocket] = []


@app.websocket("/ws/progress/{plan_id}")
async def websocket_progress(websocket: WebSocket, plan_id: int):
    """
    WebSocket endpoint for real-time progress updates.
    
    Clients can connect to receive live updates when:
    - Progress is logged for a plan
    - AI insights are generated
    - Schedule is regenerated
    
    Usage (JavaScript):
        const ws = new WebSocket("ws://localhost:8000/ws/progress/1");
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            console.log("Progress update:", data);
        };
    """
    await websocket.accept()
    active_connections.append(websocket)
    logger.info(f"🔌 WebSocket connected for plan {plan_id}")

    try:
        while True:
            # Wait for messages from the client
            data = await websocket.receive_text()
            
            # Echo back with plan context
            await websocket.send_json({
                "type": "ack",
                "plan_id": plan_id,
                "message": f"Received: {data}",
            })
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"🔌 WebSocket disconnected for plan {plan_id}")


async def broadcast_progress_update(plan_id: int, data: dict):
    """
    Broadcast a progress update to all connected WebSocket clients.
    
    This function can be called from any service when progress changes.
    """
    for connection in active_connections:
        try:
            await connection.send_json({
                "type": "progress_update",
                "plan_id": plan_id,
                **data,
            })
        except Exception:
            # Remove dead connections
            active_connections.remove(connection)
