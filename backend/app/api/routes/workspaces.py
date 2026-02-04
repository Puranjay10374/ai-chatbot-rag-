"""
Workspace Management Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.schemas import (
    WorkspaceCreate, WorkspaceResponse, WorkspaceList, 
    WorkspaceRename
)
from app.api.dependencies import get_workspace_manager

router = APIRouter()


@router.get("/", response_model=WorkspaceList)
async def list_workspaces(ws_manager=Depends(get_workspace_manager)):
    """Get list of all workspaces."""
    workspaces = ws_manager.list_workspaces()
    return {"workspaces": workspaces}


@router.post("/", response_model=WorkspaceResponse)
async def create_workspace(
    workspace: WorkspaceCreate,
    ws_manager=Depends(get_workspace_manager)
):
    """Create a new workspace."""
    success = ws_manager.create_workspace(workspace.name, workspace.description)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail=f"Workspace '{workspace.name}' already exists"
        )
    
    stats = ws_manager.get_workspace_stats(workspace.name)
    return stats


@router.get("/{workspace_name}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Get workspace details."""
    stats = ws_manager.get_workspace_stats(workspace_name)
    
    if not stats:
        raise HTTPException(
            status_code=404,
            detail=f"Workspace '{workspace_name}' not found"
        )
    
    return stats


@router.put("/{workspace_name}/rename", response_model=WorkspaceResponse)
async def rename_workspace(
    workspace_name: str,
    rename_data: WorkspaceRename,
    ws_manager=Depends(get_workspace_manager)
):
    """Rename a workspace."""
    success = ws_manager.rename_workspace(workspace_name, rename_data.new_name)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail=f"Could not rename workspace. Check if new name already exists."
        )
    
    stats = ws_manager.get_workspace_stats(rename_data.new_name)
    return stats


@router.delete("/{workspace_name}")
async def delete_workspace(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Delete a workspace."""
    # Don't allow deleting last workspace
    if len(ws_manager.list_workspaces()) <= 1:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete the last workspace"
        )
    
    success = ws_manager.delete_workspace(workspace_name)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Workspace '{workspace_name}' not found"
        )
    
    return {"success": True, "message": f"Workspace '{workspace_name}' deleted"}


@router.delete("/{workspace_name}/chat-history")
async def clear_chat_history(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Clear chat history for a workspace."""
    success = ws_manager.clear_chat_history(workspace_name)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Workspace '{workspace_name}' not found"
        )
    
    return {"success": True, "message": "Chat history cleared"}
