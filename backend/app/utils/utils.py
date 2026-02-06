"""
Utility Module
Reusable helper classes for formatting and scoring.
"""

import os
from typing import List
from langchain_core.documents import Document


class ConfidenceCalculator:
    """Calculate confidence scores from similarity metrics."""
    
    @staticmethod
    def from_l2_distance(scores: List[float], strategy: str = "best") -> float:
        """
        Calculate confidence score from L2 distance scores.
        
        Args:
            scores: List of L2 distance scores (lower = more similar)
            strategy: Calculation strategy - "best" (uses min score) or "average"
            
        Returns:
            Confidence score between 0 and 1
        """
        if not scores:
            return 0.0
        
        # Choose score based on strategy
        if strategy == "best":
            # Use the best (lowest) score - most relevant document
            reference_score = min(scores)
        else:  # average
            # Use average of all scores
            reference_score = sum(scores) / len(scores)
        
        # Improved confidence calculation based on empirical L2 distance ranges
        # Excellent matches: < 0.5
        # Good matches: 0.5 - 0.8
        # Medium matches: 0.8 - 1.2
        # Poor matches: > 1.2
        
        if reference_score < 0.5:
            # Excellent match: 90-100% confidence
            confidence = 0.9 + (0.5 - reference_score) * 0.2
        elif reference_score < 0.8:
            # Good match: 70-90% confidence
            confidence = 0.7 + (0.8 - reference_score) * 0.67
        elif reference_score < 1.2:
            # Medium match: 40-70% confidence
            confidence = 0.4 + (1.2 - reference_score) * 0.75
        else:
            # Poor match: 0-40% confidence (exponential decay)
            confidence = 0.4 * (1.0 / (1.0 + (reference_score - 1.2)))
        
        return max(0.0, min(1.0, confidence))
    
    @staticmethod
    def from_cosine_similarity(scores: List[float]) -> float:
        """
        Calculate confidence from cosine similarity scores.
        
        Args:
            scores: List of cosine similarity scores (higher = more similar, 0-1 range)
            
        Returns:
            Confidence score between 0 and 1
        """
        if not scores:
            return 0.0
        
        # Use the best score
        best_score = max(scores)
        
        # Cosine similarity is already 0-1, just apply a curve
        if best_score > 0.9:
            confidence = 0.9 + (best_score - 0.9) * 1.0  # 90-100%
        elif best_score > 0.7:
            confidence = 0.7 + (best_score - 0.7) * 1.0  # 70-90%
        elif best_score > 0.5:
            confidence = 0.4 + (best_score - 0.5) * 1.5  # 40-70%
        else:
            confidence = best_score * 0.8  # 0-40%
        
        return max(0.0, min(1.0, confidence))


class ContextFormatter:
    """Format documents and chat history for prompts."""
    
    @staticmethod
    def format_documents(documents: List[Document], include_metadata: bool = True, max_length: int = 3000) -> str:
        """
        Format documents into a readable context string with deduplication.
        
        Args:
            documents: List of retrieved documents
            include_metadata: Whether to include source and page information
            max_length: Maximum total context length (truncate if needed)
            
        Returns:
            Formatted context string
        """
        if not documents:
            return "No relevant information found in your notes."
        
        # Deduplicate similar content
        unique_docs = []
        seen_content = set()
        
        for doc in documents:
            # Use first 100 chars as fingerprint
            fingerprint = doc.page_content[:100].strip()
            if fingerprint not in seen_content:
                seen_content.add(fingerprint)
                unique_docs.append(doc)
        
        context_parts = []
        total_length = 0
        
        for i, doc in enumerate(unique_docs, 1):
            # Stop if we exceed max_length
            if total_length >= max_length:
                break
                
            if include_metadata:
                # Include source metadata if available
                source = doc.metadata.get('source', 'Unknown')
                page = doc.metadata.get('page', '')
                
                source_info = f"[Source {i}: {os.path.basename(source)}"
                if page:
                    source_info += f", Page {page + 1}"
                source_info += "]"
                
                chunk = f"{source_info}\n{doc.page_content}"
            else:
                # Just the content
                chunk = doc.page_content
            
            # Check if adding this would exceed limit
            if total_length + len(chunk) > max_length and context_parts:
                break
                
            context_parts.append(chunk)
            total_length += len(chunk)
        
        return "\n\n---\n\n".join(context_parts)
    
    @staticmethod
    def format_chat_history(
        chat_history: List[dict],
        max_turns: int = 5,
        user_label: str = "Student",
        assistant_label: str = "Assistant"
    ) -> str:
        """
        Format chat history for inclusion in prompts.
        
        Args:
            chat_history: List of message dictionaries with 'role' and 'content'
            max_turns: Maximum number of conversation turns to include
            user_label: Label for user messages
            assistant_label: Label for assistant messages
            
        Returns:
            Formatted chat history string
        """
        if not chat_history:
            return "(No previous conversation)"
        
        # Take only the most recent turns to avoid context overflow
        recent_history = chat_history[-max_turns*2:] if len(chat_history) > max_turns*2 else chat_history
        
        formatted_turns = []
        for msg in recent_history:
            role = user_label if msg["role"] == "user" else assistant_label
            content = msg["content"]
            formatted_turns.append(f"{role}: {content}")
        
        return "\n".join(formatted_turns)
    
    @staticmethod
    def extract_sources(documents: List[Document]) -> List[str]:
        """
        Extract unique source filenames from documents.
        
        Args:
            documents: List of documents
            
        Returns:
            List of unique source filenames
        """
        sources = set()
        for doc in documents:
            source = doc.metadata.get('source', 'Unknown')
            sources.add(os.path.basename(source))
        
        return list(sources)


if __name__ == "__main__":
    # Test the utilities
    
    # Test confidence calculator
    print("Testing ConfidenceCalculator:")
    test_scores = [0.3, 0.5, 0.8, 1.5]
    for score in test_scores:
        conf = ConfidenceCalculator.from_l2_distance([score])
        print(f"  L2 distance {score:.1f} → {conf*100:.1f}% confidence")
    
    print("\nTesting ContextFormatter:")
    
    # Test chat history formatter
    chat = [
        {"role": "user", "content": "What is ML?"},
        {"role": "assistant", "content": "Machine learning is..."}
    ]
    formatted = ContextFormatter.format_chat_history(chat)
    print(f"  Chat history:\n{formatted}")
