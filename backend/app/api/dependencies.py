"""
FastAPI Dependencies
"""

from functools import lru_cache
from app.utils.workspace_manager import WorkspaceManager
from app.core.rag_engine import RAGEngine


@lru_cache()
def get_workspace_manager():
    """Get cached workspace manager instance."""
    return WorkspaceManager()


@lru_cache()
def get_rag_engine():
    """Get cached RAG engine instance."""
    return RAGEngine()
