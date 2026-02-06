"""
Pydantic Models for Request/Response Validation
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# Workspace schemas
class WorkspaceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = ""


class WorkspaceResponse(BaseModel):
    name: str
    description: str
    created_at: str
    document_count: int
    has_vector_store: bool
    files_in_folder: int


class WorkspaceList(BaseModel):
    workspaces: List[str]


class WorkspaceRename(BaseModel):
    new_name: str = Field(..., min_length=1, max_length=100)


# Document schemas
class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    files_processed: int
    chunks_created: int


class URLProcessRequest(BaseModel):
    urls: List[str] = Field(..., min_items=1)
    workspace: str


class URLProcessResponse(BaseModel):
    success: bool
    message: str
    urls_processed: int
    chunks_created: int


# Chat schemas
class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str
    confidence: Optional[float] = None
    response_time: Optional[float] = None
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    workspace: str
    question: str
    chat_history: Optional[List[ChatMessage]] = []
    show_sources: bool = True


class SourceDocument(BaseModel):
    content: str
    source: str
    page: Optional[int] = None
    score: Optional[float] = None


class ChatResponse(BaseModel):
    answer: str
    confidence_score: float
    response_time: float
    num_sources: int
    sources: Optional[List[SourceDocument]] = None
    has_latex: bool = False
    follow_up_questions: Optional[List[str]] = None
    document_summary: Optional[str] = None


class ChatHistoryResponse(BaseModel):
    workspace: str
    messages: List[ChatMessage]


class SaveChatHistoryRequest(BaseModel):
    history: List[ChatMessage]


# Analytics schemas
class PerformanceMetrics(BaseModel):
    total_queries: int
    avg_response_time: float
    avg_confidence: float
    min_response_time: float
    max_response_time: float


class QuestionStats(BaseModel):
    text: str
    frequency: int
    confidence: Optional[float] = None
    response_time: Optional[float] = None


class DocumentUsageStats(BaseModel):
    total_documents: int
    most_used: List[tuple]
    least_used: List[tuple]


class RecentQuery(BaseModel):
    text: str
    confidence: float
    response_time: float
    timestamp: str


class AnalyticsResponse(BaseModel):
    performance_metrics: PerformanceMetrics
    most_asked_questions: List[QuestionStats]
    document_statistics: DocumentUsageStats
    recent_queries: List[RecentQuery]
