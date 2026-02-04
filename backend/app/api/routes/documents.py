"""
Document Management Routes
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from typing import List
import os
import shutil
from app.models.schemas import DocumentUploadResponse, URLProcessRequest, URLProcessResponse
from app.api.dependencies import get_workspace_manager, get_rag_engine
from app.core.config import settings

router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_documents(
    workspace: str = Form(...),
    files: List[UploadFile] = File(...),
    enable_ocr: bool = Form(False),
    ws_manager=Depends(get_workspace_manager),
    rag_engine=Depends(get_rag_engine)
):
    """Upload and process documents."""
    
    # Validate workspace
    paths = ws_manager.get_workspace_paths(workspace)
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace}' not found")
    
    # Validate files
    for file in files:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File type '{ext}' not supported"
            )
    
    try:
        # Save files to workspace
        docs_path = paths["documents"]
        os.makedirs(docs_path, exist_ok=True)
        
        file_paths = []
        for file in files:
            file_path = os.path.join(docs_path, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            file_paths.append(file_path)
        
        # Process documents
        chunks = await rag_engine.process_documents(
            workspace=workspace,
            file_paths=file_paths,
            enable_ocr=enable_ocr
        )
        
        return {
            "success": True,
            "message": f"Processed {len(files)} document(s) successfully",
            "files_processed": len(files),
            "chunks_created": len(chunks)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing documents: {str(e)}")


@router.post("/urls", response_model=URLProcessResponse)
async def process_urls(
    request: URLProcessRequest,
    ws_manager=Depends(get_workspace_manager),
    rag_engine=Depends(get_rag_engine)
):
    """Process URLs and extract content."""
    
    # Validate workspace
    paths = ws_manager.get_workspace_paths(request.workspace)
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{request.workspace}' not found")
    
    try:
        chunks = await rag_engine.process_urls(
            workspace=request.workspace,
            urls=request.urls
        )
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No content extracted from URLs")
        
        return {
            "success": True,
            "message": f"Processed {len(request.urls)} URL(s) successfully",
            "urls_processed": len(request.urls),
            "chunks_created": len(chunks)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing URLs: {str(e)}")


@router.get("/{workspace_name}/list")
async def list_documents(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """List all documents in a workspace."""
    paths = ws_manager.get_workspace_paths(workspace_name)
    
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace_name}' not found")
    
    docs_path = paths["documents"]
    if not os.path.exists(docs_path):
        return {"documents": []}
    
    files = []
    for filename in os.listdir(docs_path):
        filepath = os.path.join(docs_path, filename)
        if os.path.isfile(filepath):
            files.append({
                "name": filename,
                "size": os.path.getsize(filepath),
                "modified": os.path.getmtime(filepath)
            })
    
    return {"documents": files}


@router.delete("/{workspace_name}/vector-store")
async def delete_vector_store(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager),
    rag_engine=Depends(get_rag_engine)
):
    """Delete vector store for a workspace."""
    paths = ws_manager.get_workspace_paths(workspace_name)
    
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace_name}' not found")
    
    try:
        await rag_engine.delete_vector_store(workspace_name)
        return {"success": True, "message": "Vector store deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{workspace_name}/cache")
async def clear_cache(
    workspace_name: str,
    ws_manager=Depends(get_workspace_manager)
):
    """Clear embedding cache for a workspace."""
    paths = ws_manager.get_workspace_paths(workspace_name)
    
    if not paths:
        raise HTTPException(status_code=404, detail=f"Workspace '{workspace_name}' not found")
    
    try:
        cache_path = paths["cache"]
        if os.path.exists(cache_path):
            shutil.rmtree(cache_path)
            os.makedirs(cache_path, exist_ok=True)
        
        return {"success": True, "message": "Cache cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
