"""
Analytics Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import AnalyticsResponse
from app.api.dependencies import get_workspace_manager
from app.utils.analytics import AnalyticsTracker

router = APIRouter()


@router.get("/{workspace_name}", response_model=AnalyticsResponse)
async def get_analytics(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Get analytics for a workspace."""
    
    paths = ws_manager.get_workspace_paths(workspace_name)
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace_name}' not found")
    
    # Load analytics
    analytics = AnalyticsTracker(paths["analytics"])
    
    return {
        "performance_metrics": analytics.get_performance_metrics(),
        "most_asked_questions": analytics.get_most_asked_questions(5),
        "document_statistics": analytics.get_document_statistics(),
        "recent_queries": analytics.get_recent_queries(5)
    }
