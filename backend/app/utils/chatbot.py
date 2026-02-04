"""
RAG Chatbot Module
Implements the study assistant logic with retrieval-augmented generation.
Uses Ollama with LLaMA for local, free AI responses.
"""

import os
import time
from typing import List, Optional, Tuple
from langchain_community.llms import Ollama
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from app.utils.vector_store import VectorStoreManager
from app.utils.analytics import AnalyticsTracker
from app.utils.utils import ConfidenceCalculator, ContextFormatter

# Load environment variables
load_dotenv()


class StudyAssistant:
    """AI Study Assistant using RAG to answer questions from student materials."""
    
    # Default study assistant prompt template
    DEFAULT_PROMPT_TEMPLATE = """You are an intelligent AI study assistant.

Your task is to help students understand their study materials.

You MUST follow these rules strictly:

1. Answer ONLY using the information provided in the retrieved context.
2. Do NOT use any external knowledge.
3. If the answer is not present in the context, say exactly:
   "I could not find this information in your notes."
4. Explain concepts in simple, clear language.
5. Use examples from the notes when possible.
6. Keep answers short, focused, and student-friendly.
7. If helpful, use bullet points.
8. Never guess or hallucinate.
9. Remember the conversation history and handle follow-up questions naturally.
10. If the question refers to previous answers (like "explain that further" or "what about..."), use the conversation history.
11. For mathematical equations, ALWAYS use LaTeX formatting:
    - Use $...$ for inline math (e.g., $E = mc^2$)
    - Use $$...$$ for display math (centered equations)
    - Preserve any LaTeX from the source documents exactly.

Conversation History:
{chat_history}

Context from student's documents:
{context}

Student Question:
{question}

Helpful Answer:"""
    
    def __init__(
        self,
        vector_store_manager: VectorStoreManager,
        model_name: str = None,
        temperature: float = 0.0,
        retrieval_k: int = 4,
        prompt_template: str = None,
        analytics_tracker: AnalyticsTracker = None,
        confidence_strategy: str = "best"
    ):
        """
        Initialize the study assistant.
        
        Args:
            vector_store_manager: Initialized vector store manager
            model_name: Ollama model to use (defaults to llama3.2)
            temperature: Model temperature (0.0 for deterministic answers)
            retrieval_k: Number of document chunks to retrieve
            prompt_template: Custom prompt template (uses default if None)
            analytics_tracker: Analytics tracker instance (creates new if None)
            confidence_strategy: Confidence calculation strategy ("best" or "average")
        """
        self.vector_store = vector_store_manager
        self.retrieval_k = retrieval_k
        self.confidence_strategy = confidence_strategy
        self.analytics = analytics_tracker or AnalyticsTracker()
        
        # Initialize Ollama LLM (local, free)
        self.llm = Ollama(
            model=model_name or os.getenv("MODEL_NAME", "llama3.2"),
            temperature=temperature,
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        )
        
        # Create the prompt template
        template = prompt_template or self.DEFAULT_PROMPT_TEMPLATE
        self.prompt = PromptTemplate(
            template=template,
            input_variables=["chat_history", "context", "question"]
        )
    
    def retrieve_context(self, question: str) -> Tuple[List[Document], List[float]]:
        """
        Retrieve relevant documents for the question with confidence scores.
        
        Args:
            question: Student's question
            
        Returns:
            Tuple of (documents, confidence_scores)
        """
        results = self.vector_store.similarity_search_with_score(question, k=self.retrieval_k)
        
        if not results:
            return [], []
        
        documents = [doc for doc, score in results]
        scores = [score for doc, score in results]
        
        return documents, scores
    
    def format_context(self, documents: List[Document]) -> str:
        """
        Format retrieved documents into context string.
        
        Args:
            documents: List of retrieved documents
            
        Returns:
            Formatted context string
        """
        return ContextFormatter.format_documents(documents, include_metadata=True)
    
    def format_chat_history(self, chat_history: List[dict], max_turns: int = 5) -> str:
        """
        Format chat history for inclusion in the prompt.
        
        Args:
            chat_history: List of message dictionaries with 'role' and 'content'
            max_turns: Maximum number of conversation turns to include
            
        Returns:
            Formatted chat history string
        """
        return ContextFormatter.format_chat_history(
            chat_history,
            max_turns=max_turns,
            user_label="Student",
            assistant_label="Assistant"
        )
    
    def calculate_confidence(self, scores: List[float]) -> float:
        """
        Calculate confidence score from similarity scores.
        
        Args:
            scores: List of similarity scores (distances)
            
        Returns:
            Confidence score between 0 and 1
        """
        return ConfidenceCalculator.from_l2_distance(scores, strategy=self.confidence_strategy)
    
    def answer_question(self, question: str, chat_history: List[dict] = None) -> dict:
        """
        Answer a student's question using RAG with performance tracking and conversation memory.
        
        Args:
            question: The student's question
            chat_history: Previous conversation turns for context
            
        Returns:
            Dictionary with answer, context, source documents, timing, and confidence
        """
        start_time = time.time()
        
        # Retrieve relevant documents with scores
        retrieved_docs, scores = self.retrieve_context(question)
        
        # Calculate confidence from similarity scores
        confidence = self.calculate_confidence(scores)
        
        # Format context from documents
        context = self.format_context(retrieved_docs)
        
        # Format conversation history
        formatted_history = self.format_chat_history(chat_history or [])
        
        # Generate answer using the prompt with both document context and chat history
        formatted_prompt = self.prompt.format(
            chat_history=formatted_history,
            context=context,
            question=question
        )
        
        # Get response from LLM (Ollama returns string directly)
        answer = self.llm.invoke(formatted_prompt)
        
        # Calculate response time
        response_time = time.time() - start_time
        
        # Extract source documents for analytics
        sources_used = ContextFormatter.extract_sources(retrieved_docs)
        
        # Log to analytics
        self.analytics.log_query(
            question=question,
            response_time=response_time,
            confidence_score=confidence,
            sources_used=sources_used
        )
        
        return {
            "answer": answer,
            "context": context,
            "source_documents": retrieved_docs,
            "num_sources": len(retrieved_docs),
            "response_time": response_time,
            "confidence_score": confidence,
            "similarity_scores": scores
        }
    
    def chat(self, question: str, show_sources: bool = False) -> str:
        """
        Simple chat interface for the study assistant.
        
        Args:
            question: Student's question
            show_sources: Whether to include source information
            
        Returns:
            Answer string (optionally with sources)
        """
        result = self.answer_question(question)
        answer = result["answer"]
        
        if show_sources and result["num_sources"] > 0:
            sources = ContextFormatter.extract_sources(result["source_documents"])
            answer += f"\n\n📚 Sources: {', '.join(sources)}"
        
        return answer


if __name__ == "__main__":
    # Test the study assistant
    try:
        # Load vector store
        vs_manager = VectorStoreManager()
        vs_manager.load_vectorstore()
        
        # Create study assistant
        assistant = StudyAssistant(vs_manager)
        
        # Test questions
        test_questions = [
            "What is the main topic covered in these notes?",
            "Can you explain the key concepts?",
        ]
        
        for question in test_questions:
            print(f"\nQ: {question}")
            print(f"A: {assistant.chat(question, show_sources=True)}")
            print("-" * 80)
            
    except Exception as e:
        print(f"Error: {e}")
        print("\nMake sure you have:")
        print("1. Installed Ollama and pulled llama3.2 model")
        print("2. Ollama is running (ollama serve)")
        print("3. Processed documents and created a vector store")