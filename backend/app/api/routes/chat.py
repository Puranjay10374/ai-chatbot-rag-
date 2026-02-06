"""
Chat Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from typing import List
from app.models.schemas import ChatRequest, ChatResponse, ChatHistoryResponse, ChatMessage, SaveChatHistoryRequest
from app.api.dependencies import get_workspace_manager, get_rag_engine
import os
from datetime import datetime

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
    request: SaveChatHistoryRequest,
    ws_manager=Depends(get_workspace_manager)
):
    """Save chat history for a workspace."""
    
    # Convert to dicts
    history = [msg.dict() for msg in request.history]
    
    success = ws_manager.save_chat_history(workspace_name, history)
    
    if not success:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace_name}' not found")
    
    return {"success": True, "message": "Chat history saved"}


@router.get("/export/{workspace_name}")
async def export_chat_history(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Export chat history as Markdown file."""
    
    chat_history = ws_manager.load_chat_history(workspace_name)
    
    if not chat_history:
        raise HTTPException(status_code=404, detail="No chat history found")
    
    # Generate Markdown content
    markdown_content = f"# Chat History: {workspace_name}\n\n"
    markdown_content += f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    markdown_content += "---\n\n"
    
    for msg in chat_history:
        role = "**You:**" if msg.get('role') == 'user' else "**AI Assistant:**"
        content = msg.get('content', '')
        timestamp = msg.get('timestamp', '')
        
        if timestamp:
            time_str = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%H:%M:%S')
            markdown_content += f"{role} *({time_str})*\n\n{content}\n\n---\n\n"
        else:
            markdown_content += f"{role}\n\n{content}\n\n---\n\n"
    
    # Return as downloadable file
    return Response(
        content=markdown_content,
        media_type="text/markdown",
        headers={
            "Content-Disposition": f"attachment; filename=chat_export_{workspace_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        }
    )
