"""
Chat Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.schemas import ChatRequest, ChatResponse, ChatHistoryResponse, ChatMessage
from app.api.dependencies import get_workspace_manager, get_rag_engine
import os

router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    ws_manager=Depends(get_workspace_manager),
    rag_engine=Depends(get_rag_engine)
):
    """Ask a question and get an answer."""
    
    # Validate workspace
    paths = ws_manager.get_workspace_paths(request.workspace)
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{request.workspace}' not found")
    
    # Check if vector store exists
    if not os.path.exists(paths["vector_db"]):
        raise HTTPException(
            status_code=400,
            detail="No documents processed yet. Please upload documents first."
        )
    
    try:
        # Convert Pydantic models to dicts for backend
        chat_history = [msg.dict() for msg in request.chat_history]
        
        # Get answer from RAG engine
        result = await rag_engine.answer_question(
            workspace=request.workspace,
            question=request.question,
            chat_history=chat_history,
            show_sources=request.show_sources
        )
        
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")


@router.get("/history/{workspace_name}", response_model=ChatHistoryResponse)
async def get_chat_history(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Get chat history for a workspace."""
    
    chat_history = ws_manager.load_chat_history(workspace_name)
    
    return {
        "workspace": workspace_name,
        "messages": chat_history
    }


@router.post("/history/{workspace_name}")
async def save_chat_history(
    workspace_name: str,
    messages: List[ChatMessage],
    ws_manager=Depends(get_workspace_manager)
):
    """Save chat history for a workspace."""
    
    # Convert to dicts
    history = [msg.dict() for msg in messages]
    
    success = ws_manager.save_chat_history(workspace_name, history)
    
    if not success:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace_name}' not found")
    
    return {"success": True, "message": "Chat history saved"}
