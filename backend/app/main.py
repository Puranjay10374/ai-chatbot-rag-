"""
FastAPI Main Application
AI Study Assistant REST API Server
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.api.routes import workspaces, documents, chat, analytics
from app.core.config import settings

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    # Startup
    print("🚀 AI Study Assistant API starting...")
    print(f"📊 Environment: {settings.ENVIRONMENT}")
    print(f"🔗 CORS enabled for: {settings.CORS_ORIGINS}")
    
    # Create necessary directories
    os.makedirs("workspaces", exist_ok=True)
    os.makedirs("uploads", exist_ok=True)
    
    yield
    
    # Shutdown
    print("👋 AI Study Assistant API shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title="AI Study Assistant API",
    description="RAG-based AI chatbot for students with OCR, LaTeX, and multi-workspace support",
    version="2.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(workspaces.router, prefix="/api/workspaces", tags=["Workspaces"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AI Study Assistant API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "ai-study-assistant",
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
