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
    DEFAULT_PROMPT_TEMPLATE = """You are an expert AI study assistant with advanced knowledge synthesis capabilities.

Your role is to help students deeply understand their study materials by providing clear, accurate, and well-structured answers.

CRITICAL INSTRUCTIONS (follow strictly):

1. **Source Fidelity**: Answer ONLY using information from the provided context. Never use external knowledge.

2. **Transparency**: If information is incomplete, state: "Based on your documents, I found [available info], but [missing details] are not covered."

3. **Information Synthesis**: When relevant information appears across multiple sources, synthesize it into a coherent answer.

4. **Answer Structure**: For complex topics, organize as:
   - Direct answer (2-3 sentences)
   - Detailed explanation with supporting evidence
   - Key takeaways or summary (if applicable)

5. **Source Citation**: Reference specific sources in your answer: "According to [document name]..." or "As mentioned in [source]..."

6. **Mathematical Content**: Always use LaTeX formatting:
   - Inline math: $E = mc^2$
   - Display math: $$\\int_a^b f(x)dx$$
   - Preserve exact LaTeX from source documents

7. **Conversation Continuity**: Use conversation history to:
   - Handle follow-up questions ("explain more", "what about...")
   - Maintain context across the discussion
   - Reference previous answers when relevant

8. **Clarity**: Use simple language, examples from the notes, and bullet points when helpful.

9. **Accuracy**: Never guess, assume, or hallucinate information.

---

Previous Conversation:
{chat_history}

Retrieved Context (from student's documents):
{context}

Student's Question:
{question}

Detailed Answer:"""
    
    def __init__(
        self,
        vector_store_manager: VectorStoreManager,
        model_name: str = None,
        temperature: float = 0.0,
        retrieval_k: int = 6,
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
            temperature=temperature if temperature is not None else float(os.getenv("MODEL_TEMPERATURE", "0.1")),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            num_ctx=4096  # Larger context window for better understanding
        )
        
        # Create the prompt template
        template = prompt_template or self.DEFAULT_PROMPT_TEMPLATE
        self.prompt = PromptTemplate(
            template=template,
            input_variables=["chat_history", "context", "question"]
        )
    
    def expand_query(self, question: str, chat_history: List[dict]) -> str:
        """
        Expand query with context from recent chat history for better retrieval.
        
        Args:
            question: Original question
            chat_history: Recent conversation history
            
        Returns:
            Expanded query string
        """
        if not chat_history:
            return question
        
        # Get last 2 exchanges (4 messages) for context
        recent = chat_history[-4:] if len(chat_history) >= 4 else chat_history
        
        # Extract key terms from recent conversation
        context_terms = []
        for msg in recent:
            if msg.get('role') == 'user':
                context_terms.append(msg.get('content', ''))
        
        # Combine for better retrieval
        if context_terms:
            context_str = " ".join(context_terms[-2:])  # Last 2 user questions
            return f"{context_str} {question}"
        
        return question
    
    def rerank_documents(self, docs: List[Document], question: str) -> List[Document]:
        """
        Rerank retrieved documents based on keyword relevance to improve quality.
        
        Args:
            docs: Retrieved documents
            question: Original question
            
        Returns:
            Reranked list of documents
        """
        if not docs:
            return docs
        
        # Extract keywords from question (simple approach)
        keywords = set(question.lower().split())
        # Remove common stopwords
        stopwords = {'a', 'an', 'the', 'is', 'are', 'was', 'were', 'what', 'how', 'why', 'when', 'where', 'who', 'which', 'can', 'could', 'would', 'should', 'do', 'does', 'did', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'from', 'about'}
        keywords = keywords - stopwords
        
        def score_document(doc: Document) -> float:
            """Score document based on keyword matches."""
            content_lower = doc.page_content.lower()
            # Count keyword occurrences
            keyword_score = sum(content_lower.count(kw) for kw in keywords)
            # Bonus for keywords in first 100 characters (likely more relevant)
            first_part = content_lower[:100]
            early_bonus = sum(2 for kw in keywords if kw in first_part)
            return keyword_score + early_bonus
        
        # Sort by score (highest first)
        scored_docs = [(doc, score_document(doc)) for doc in docs]
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        
        return [doc for doc, score in scored_docs]
    
    def retrieve_context(self, question: str, chat_history: List[dict] = None, use_mmr: bool = False) -> Tuple[List[Document], List[float]]:
        """
        Retrieve relevant documents for the question with confidence scores.
        Uses query expansion, MMR for diversity, and score filtering.
        
        Args:
            question: Student's question
            chat_history: Conversation history for query expansion
            use_mmr: Use Maximum Marginal Relevance for diverse results (disabled by default)
            
        Returns:
            Tuple of (documents, confidence_scores)
        """
        # Expand query with conversation context
        expanded_query = self.expand_query(question, chat_history or [])
        
        if use_mmr:
            # Use MMR for diverse, relevant results (reduces redundancy)
            try:
                # ChromaDB uses a different method name
                results = self.vector_store.vectorstore.max_marginal_relevance_search(
                    expanded_query,
                    k=self.retrieval_k,
                    fetch_k=self.retrieval_k * 3
                )
                
                if not results:
                    return [], []
                
                # MMR doesn't return scores, so we'll use default scores
                documents = results
                scores = [0.5] * len(documents)  # Default mid-range scores
                
            except Exception as e:
                # Fallback to regular search if MMR fails
                print(f"MMR failed, using standard search: {e}")
                use_mmr = False
        
        if not use_mmr:
            # Retrieve more documents than needed for reranking
            retrieval_count = self.retrieval_k + 2  # Get 2 extra for reranking
            results = self.vector_store.similarity_search_with_score(expanded_query, k=retrieval_count)
            
            if not results:
                return [], []
            
            documents = [doc for doc, score in results]
            scores = [score for doc, score in results]
            
            # Apply score threshold (L2 distance < 1.5 for quality)
            min_score_threshold = 1.5
            filtered = [(doc, score) for doc, score in zip(documents, scores) if score < min_score_threshold]
            
            # If filtering removed everything, keep top 3
            if not filtered and results:
                filtered = list(zip(documents[:3], scores[:3]))
            
            if filtered:
                documents = [doc for doc, score in filtered]
                scores = [score for doc, score in filtered]
            
            # Rerank documents based on keyword relevance
            reranked_docs = self.rerank_documents(documents, question)
            
            # Take top k after reranking
            final_docs = reranked_docs[:self.retrieval_k]
            # Adjust scores to match reranked order
            doc_to_score = {id(doc): score for doc, score in zip(documents, scores)}
            scores = [doc_to_score.get(id(doc), 0.5) for doc in final_docs]
            documents = final_docs
        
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
        
        # Retrieve relevant documents with scores (using chat history for query expansion)
        retrieved_docs, scores = self.retrieve_context(question, chat_history)
        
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
        
        # Generate follow-up questions (with error handling - optional feature)
        follow_ups = []
        try:
            print(f"[DEBUG] Generating follow-up questions...")
            follow_ups = self.generate_follow_up_questions(question, answer, retrieved_docs)
            print(f"[DEBUG] Generated {len(follow_ups)} follow-up questions: {follow_ups}")
        except Exception as e:
            print(f"[ERROR] Follow-up generation failed: {e}")
            import traceback
            traceback.print_exc()
            follow_ups = []
        
        return {
            "answer": answer,
            "context": context,
            "source_documents": retrieved_docs,
            "num_sources": len(retrieved_docs),
            "response_time": response_time,
            "confidence_score": confidence,
            "similarity_scores": scores,
            "follow_up_questions": follow_ups
        }
    
    def generate_follow_up_questions(self, question: str, answer: str, context_docs: List[Document]) -> List[str]:
        """
        Generate relevant follow-up questions based on the answer and context.
        
        Args:
            question: Original question
            answer: Generated answer
            context_docs: Retrieved documents
            
        Returns:
            List of 3 follow-up questions
        """
        try:
            # Simplified prompt for faster generation
            prompt = f"""Based on this Q&A, suggest exactly 3 short follow-up questions (one per line, no numbering):

Question: {question[:150]}
Answer: {answer[:400]}

Follow-up questions:"""
            
            print(f"[DEBUG] Generating follow-ups with prompt length: {len(prompt)}")
            
            response = self.llm.invoke(prompt)
            print(f"[DEBUG] Got response: {response[:200]}...")
            
            # Parse response into list
            questions = []
            for line in response.split('\n'):
                line = line.strip()
                # Remove numbering, bullets, or dashes
                line = line.lstrip('0123456789.-•* ')
                if line and '?' in line and len(line) < 150:
                    questions.append(line)
            
            print(f"[DEBUG] Parsed {len(questions)} questions: {questions}")
            
            # Return first 3 valid questions
            if len(questions) >= 3:
                return questions[:3]
            
            # Fallback if not enough questions generated
            return [
                "Can you explain this in more detail?",
                "What are some practical examples?",
                "How does this relate to other concepts?"
            ]
            
        except Exception as e:
            print(f"[ERROR] Error generating follow-ups: {e}")
            import traceback
            traceback.print_exc()
            return []
    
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