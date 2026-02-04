"""
Analytics Module
Tracks usage statistics, popular questions, and performance metrics.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from collections import Counter, defaultdict


class AnalyticsTracker:
    """Track and analyze chatbot usage patterns."""
    
    def __init__(self, analytics_file: str = "analytics_data.json"):
        """
        Initialize the analytics tracker.
        
        Args:
            analytics_file: Path to JSON file for storing analytics
        """
        self.analytics_file = analytics_file
        self.data = self._load_analytics()
    
    def _load_analytics(self) -> Dict:
        """Load analytics data from file."""
        if os.path.exists(self.analytics_file):
            try:
                with open(self.analytics_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading analytics: {e}")
        
        # Initialize default structure
        return {
            "questions": [],
            "document_usage": {},
            "response_times": [],
            "confidence_scores": [],
            "total_queries": 0,
            "session_start": datetime.now().isoformat()
        }
    
    def _save_analytics(self):
        """Save analytics data to file."""
        try:
            with open(self.analytics_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving analytics: {e}")
    
    def log_query(
        self,
        question: str,
        response_time: float,
        confidence_score: float,
        sources_used: List[str]
    ):
        """
        Log a question and its metadata.
        
        Args:
            question: The user's question
            response_time: Time taken to generate response (seconds)
            confidence_score: Confidence score (0-1)
            sources_used: List of source document names used
        """
        # Log question
        self.data["questions"].append({
            "text": question,
            "timestamp": datetime.now().isoformat(),
            "response_time": response_time,
            "confidence": confidence_score,
            "sources": sources_used
        })
        
        # Track document usage
        for source in sources_used:
            if source in self.data["document_usage"]:
                self.data["document_usage"][source] += 1
            else:
                self.data["document_usage"][source] = 1
        
        # Track metrics
        self.data["response_times"].append(response_time)
        self.data["confidence_scores"].append(confidence_score)
        self.data["total_queries"] += 1
        
        self._save_analytics()
    
    def get_most_asked_questions(self, limit: int = 10) -> List[Dict]:
        """
        Get the most frequently asked questions.
        
        Args:
            limit: Maximum number of questions to return
            
        Returns:
            List of question dictionaries with frequency counts
        """
        # Count question frequencies (normalized/lowercase for matching)
        question_counts = Counter()
        question_details = {}
        
        for q in self.data["questions"]:
            normalized = q["text"].lower().strip()
            question_counts[normalized] += 1
            if normalized not in question_details:
                question_details[normalized] = q
        
        # Get top questions
        top_questions = []
        for question, count in question_counts.most_common(limit):
            details = question_details[question].copy()
            details["frequency"] = count
            top_questions.append(details)
        
        return top_questions
    
    def get_document_statistics(self) -> Dict:
        """
        Get statistics about document usage.
        
        Returns:
            Dictionary with document usage statistics
        """
        if not self.data["document_usage"]:
            return {
                "total_documents": 0,
                "most_used": [],
                "least_used": [],
                "usage_distribution": {}
            }
        
        sorted_docs = sorted(
            self.data["document_usage"].items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            "total_documents": len(sorted_docs),
            "most_used": sorted_docs[:5],
            "least_used": sorted_docs[-5:] if len(sorted_docs) > 5 else [],
            "usage_distribution": dict(sorted_docs)
        }
    
    def get_performance_metrics(self) -> Dict:
        """
        Get performance metrics.
        
        Returns:
            Dictionary with performance statistics
        """
        if not self.data["response_times"]:
            return {
                "avg_response_time": 0,
                "min_response_time": 0,
                "max_response_time": 0,
                "avg_confidence": 0,
                "total_queries": 0
            }
        
        return {
            "avg_response_time": sum(self.data["response_times"]) / len(self.data["response_times"]),
            "min_response_time": min(self.data["response_times"]),
            "max_response_time": max(self.data["response_times"]),
            "avg_confidence": sum(self.data["confidence_scores"]) / len(self.data["confidence_scores"]) if self.data["confidence_scores"] else 0,
            "total_queries": self.data["total_queries"]
        }
    
    def get_recent_queries(self, limit: int = 5) -> List[Dict]:
        """
        Get recent queries.
        
        Args:
            limit: Number of recent queries to return
            
        Returns:
            List of recent query dictionaries
        """
        return self.data["questions"][-limit:][::-1]  # Most recent first
    
    def clear_analytics(self):
        """Clear all analytics data."""
        self.data = {
            "questions": [],
            "document_usage": {},
            "response_times": [],
            "confidence_scores": [],
            "total_queries": 0,
            "session_start": datetime.now().isoformat()
        }
        self._save_analytics()
    
    def export_analytics(self, export_path: str):
        """
        Export analytics to a file.
        
        Args:
            export_path: Path to export file
        """
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error exporting analytics: {e}")
            return False


if __name__ == "__main__":
    # Test the analytics tracker
    tracker = AnalyticsTracker()
    
    # Log some test queries
    tracker.log_query(
        "What is machine learning?",
        1.2,
        0.85,
        ["ml_basics.pdf", "intro_to_ai.pdf"]
    )
    
    tracker.log_query(
        "Explain neural networks",
        1.5,
        0.92,
        ["neural_nets.pdf"]
    )
    
    # Get statistics
    print("Most Asked Questions:")
    print(tracker.get_most_asked_questions(5))
    
    print("\nDocument Statistics:")
    print(tracker.get_document_statistics())
    
    print("\nPerformance Metrics:")
    print(tracker.get_performance_metrics())
