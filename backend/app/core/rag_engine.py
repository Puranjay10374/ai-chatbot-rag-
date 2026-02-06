"""
RAG Engine - Core business logic for document processing and question answering
"""

import os
from typing import List, Dict, Optional
from app.utils.workspace_manager import WorkspaceManager
from app.utils.vector_store import VectorStoreManager
from app.utils.document_processor import DocumentProcessor
from app.utils.chatbot import StudyAssistant
from app.utils.analytics import AnalyticsTracker
from app.utils.latex_utils import LaTeXRenderer
from app.core.config import settings


class RAGEngine:
    """Main RAG engine orchestrating all components."""
    
    def __init__(self):
        self.workspace_manager = WorkspaceManager()
        self.assistants = {}  # Cache assistants per workspace
        self.latex_renderer = LaTeXRenderer()
    
    def _get_assistant(self, workspace: str) -> Dict:
        """Get or create assistant for workspace."""
        if workspace not in self.assistants:
            paths = self.workspace_manager.get_workspace_paths(workspace)
            if not paths:
                raise ValueError(f"Workspace '{workspace}' not found")
            
            vs_manager = VectorStoreManager(
                persist_directory=paths["vector_db"],
                cache_directory=paths["cache"]
            )
            
            # Load vector store if exists
            if os.path.exists(paths["vector_db"]):
                vs_manager.load_vectorstore()
            
            analytics = AnalyticsTracker(paths["analytics"])
            
            self.assistants[workspace] = {
                "vs_manager": vs_manager,
                "assistant": StudyAssistant(vs_manager, analytics_tracker=analytics),
                "analytics": analytics
            }
        
        return self.assistants[workspace]
    
    def _generate_document_summary(self, chunks: List, file_names: List[str]) -> str:
        """Generate a brief summary of uploaded documents."""
        try:
            from langchain_community.llms import Ollama
            from app.core.config import settings
            
            # Create a quick summary from first few chunks
            sample_text = "\\n\\n".join([chunk.page_content[:300] for chunk in chunks[:5]])
            files_str = ", ".join([os.path.basename(f) for f in file_names[:3]])
            
            llm = Ollama(model=settings.MODEL_NAME, temperature=0.3)
            
            prompt = f"""Summarize the main topics covered in these documents ({files_str}) in 2-3 sentences:\\n\\n{sample_text[:1000]}\\n\\nSummary:"""
            
            summary = llm.invoke(prompt)
            return summary.strip()
        except Exception as e:
            print(f"Summary generation failed: {e}")
            return f"Uploaded {len(file_names)} document(s)"
    
    async def process_documents(
        self,
        workspace: str,
        file_paths: List[str],
        enable_ocr: bool = False
    ) -> List:
        """Process documents and add to vector store."""
        
        paths = self.workspace_manager.get_workspace_paths(workspace)
        if not paths:
            raise ValueError(f"Workspace '{workspace}' not found")
        
        # Process documents
        processor = DocumentProcessor(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            enable_ocr=enable_ocr
        )
        chunks = processor.process_documents(file_paths)
        
        # Get or create vector store
        vs_manager = VectorStoreManager(
            persist_directory=paths["vector_db"],
            cache_directory=paths["cache"]
        )
        
        if os.path.exists(paths["vector_db"]):
            vs_manager.load_vectorstore()
            vs_manager.add_documents(chunks)
        else:
            vs_manager.create_vectorstore(chunks, batch_size=50)
        
        # Update document count
        total_docs = len([f for f in os.listdir(paths["documents"]) 
                         if os.path.isfile(os.path.join(paths["documents"], f))])
        self.workspace_manager.update_document_count(workspace, total_docs)
        
        # Generate document summary
        summary = self._generate_document_summary(chunks[:10], file_paths)
        
        # Clear cached assistant
        if workspace in self.assistants:
            del self.assistants[workspace]
        
        return chunks
    
    async def process_urls(self, workspace: str, urls: List[str]) -> List:
        """Process URLs and add to vector store."""
        
        paths = self.workspace_manager.get_workspace_paths(workspace)
        if not paths:
            raise ValueError(f"Workspace '{workspace}' not found")
        
        # Process URLs
        processor = DocumentProcessor(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        chunks = processor.process_urls(urls)
        
        if not chunks:
            raise ValueError("No content extracted from URLs")
        
        # Get or create vector store
        vs_manager = VectorStoreManager(
            persist_directory=paths["vector_db"],
            cache_directory=paths["cache"]
        )
        
        if os.path.exists(paths["vector_db"]):
            vs_manager.load_vectorstore()
            vs_manager.add_documents(chunks)
        else:
            vs_manager.create_vectorstore(chunks, batch_size=50)
        
        # Clear cached assistant
        if workspace in self.assistants:
            del self.assistants[workspace]
        
        return chunks
    
    async def answer_question(
        self,
        workspace: str,
        question: str,
        chat_history: List[Dict] = None,
        show_sources: bool = True
    ) -> Dict:
        """Answer a question using RAG."""
        
        assistant_data = self._get_assistant(workspace)
        assistant = assistant_data["assistant"]
        
        # Get answer
        result = assistant.answer_question(
            question=question,
            chat_history=chat_history or []
        )
        
        # Check for LaTeX
        has_latex = self.latex_renderer.has_latex(result["answer"])
        
        # Format sources if requested
        sources = None
        if show_sources and result["source_documents"]:
            sources = []
            for doc in result["source_documents"]:
                sources.append({
                    "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                    "source": os.path.basename(doc.metadata.get("source", "Unknown")),
                    "page": doc.metadata.get("page"),
                    "score": None
                })
        
        return {
            "answer": result["answer"],
            "confidence_score": result["confidence_score"],
            "response_time": result["response_time"],
            "num_sources": result["num_sources"],
            "sources": sources,
            "has_latex": has_latex,
            "follow_up_questions": result.get("follow_up_questions", [])
        }
    
    async def delete_vector_store(self, workspace: str):
        """Delete vector store for workspace."""
        paths = self.workspace_manager.get_workspace_paths(workspace)
        if not paths:
            raise ValueError(f"Workspace '{workspace}' not found")
        
        if os.path.exists(paths["vector_db"]):
            import shutil
            shutil.rmtree(paths["vector_db"])
        
        # Clear cached assistant
        if workspace in self.assistants:
            del self.assistants[workspace]
