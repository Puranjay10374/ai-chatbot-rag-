"""
Workspace Manager Module
Manages multiple document collections (workspaces) for organizing study materials.
"""

import os
import json
from typing import List, Dict, Optional


class WorkspaceManager:
    """Manage multiple workspaces for organizing different subjects/topics."""
    
    def __init__(self, workspaces_file: str = "workspaces.json"):
        """
        Initialize the workspace manager.
        
        Args:
            workspaces_file: Path to JSON file storing workspace metadata
        """
        self.workspaces_file = workspaces_file
        self.workspaces = self._load_workspaces()
        
        # Create default workspace if none exist
        if not self.workspaces:
            self.create_workspace("Default", "General study materials")
    
    def _load_workspaces(self) -> Dict:
        """Load workspaces from file."""
        if os.path.exists(self.workspaces_file):
            try:
                with open(self.workspaces_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading workspaces: {e}")
                return {}
        return {}
    
    def _save_workspaces(self):
        """Save workspaces to file."""
        try:
            with open(self.workspaces_file, 'w', encoding='utf-8') as f:
                json.dump(self.workspaces, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving workspaces: {e}")
    
    def create_workspace(self, name: str, description: str = "") -> bool:
        """
        Create a new workspace.
        
        Args:
            name: Workspace name
            description: Optional description
            
        Returns:
            True if created successfully, False if already exists
        """
        if name in self.workspaces:
            return False
        
        # Create workspace metadata
        self.workspaces[name] = {
            "name": name,
            "description": description,
            "created_at": self._get_timestamp(),
            "document_count": 0,
            "vector_db_path": f"chroma_db/{self._sanitize_name(name)}",
            "documents_path": f"documents/{self._sanitize_name(name)}",
            "cache_path": f"embedding_cache/{self._sanitize_name(name)}",
            "analytics_path": f"analytics_{self._sanitize_name(name)}.json",
            "chat_history_path": f"chat_history_{self._sanitize_name(name)}.json"
        }
        
        # Create directories
        os.makedirs(self.workspaces[name]["documents_path"], exist_ok=True)
        os.makedirs(self.workspaces[name]["cache_path"], exist_ok=True)
        
        self._save_workspaces()
        return True
    
    def delete_workspace(self, name: str) -> bool:
        """
        Delete a workspace and its data.
        
        Args:
            name: Workspace name
            
        Returns:
            True if deleted successfully, False if not found
        """
        if name not in self.workspaces:
            return False
        
        import shutil
        
        workspace = self.workspaces[name]
        
        # Delete directories
        for path_key in ["vector_db_path", "documents_path", "cache_path"]:
            path = workspace.get(path_key)
            if path and os.path.exists(path):
                shutil.rmtree(path)
        
        # Delete analytics file
        analytics_path = workspace.get("analytics_path")
        if analytics_path and os.path.exists(analytics_path):
            os.remove(analytics_path)
        
        # Delete chat history file
        chat_history_path = workspace.get("chat_history_path")
        if chat_history_path and os.path.exists(chat_history_path):
            os.remove(chat_history_path)
        
        # Remove from workspaces
        del self.workspaces[name]
        self._save_workspaces()
        return True
    
    def get_workspace(self, name: str) -> Optional[Dict]:
        """
        Get workspace metadata.
        
        Args:
            name: Workspace name
            
        Returns:
            Workspace metadata dictionary or None if not found
        """
        return self.workspaces.get(name)
    
    def list_workspaces(self) -> List[str]:
        """
        Get list of all workspace names.
        
        Returns:
            List of workspace names
        """
        return list(self.workspaces.keys())
    
    def get_workspace_paths(self, name: str) -> Optional[Dict[str, str]]:
        """
        Get all paths for a workspace.
        
        Args:
            name: Workspace name
            
        Returns:
            Dictionary with paths or None if workspace not found
        """
        workspace = self.get_workspace(name)
        if not workspace:
            return None
        
        return {
            "vector_db": workspace["vector_db_path"],
            "documents": workspace["documents_path"],
            "cache": workspace["cache_path"],
            "analytics": workspace["analytics_path"],
            "chat_history": workspace.get("chat_history_path", f"chat_history_{self._sanitize_name(name)}.json")
        }
    
    def update_document_count(self, name: str, count: int):
        """
        Update the document count for a workspace.
        
        Args:
            name: Workspace name
            count: New document count
        """
        if name in self.workspaces:
            self.workspaces[name]["document_count"] = count
            self._save_workspaces()
    
    def rename_workspace(self, old_name: str, new_name: str) -> bool:
        """
        Rename a workspace.
        
        Args:
            old_name: Current workspace name
            new_name: New workspace name
            
        Returns:
            True if renamed successfully, False otherwise
        """
        if old_name not in self.workspaces or new_name in self.workspaces:
            return False
        
        self.workspaces[new_name] = self.workspaces.pop(old_name)
        self.workspaces[new_name]["name"] = new_name
        self._save_workspaces()
        return True
    
    def get_workspace_stats(self, name: str) -> Optional[Dict]:
        """
        Get statistics for a workspace.
        
        Args:
            name: Workspace name
            
        Returns:
            Statistics dictionary or None if workspace not found
        """
        workspace = self.get_workspace(name)
        if not workspace:
            return None
        
        stats = {
            "name": workspace["name"],
            "description": workspace["description"],
            "document_count": workspace["document_count"],
            "created_at": workspace["created_at"]
        }
        
        # Check if vector store exists
        vector_db_path = workspace["vector_db_path"]
        stats["has_vector_store"] = os.path.exists(vector_db_path)
        
        # Count documents in folder
        docs_path = workspace["documents_path"]
        if os.path.exists(docs_path):
            stats["files_in_folder"] = len([f for f in os.listdir(docs_path) if os.path.isfile(os.path.join(docs_path, f))])
        else:
            stats["files_in_folder"] = 0
        
        return stats
    
    def save_chat_history(self, workspace_name: str, chat_history: List[Dict]) -> bool:
        """
        Save chat history for a workspace.
        
        Args:
            workspace_name: Name of the workspace
            chat_history: List of chat messages
            
        Returns:
            True if saved successfully
        """
        workspace = self.get_workspace(workspace_name)
        if not workspace:
            return False
        
        chat_path = workspace.get("chat_history_path", f"chat_history_{self._sanitize_name(workspace_name)}.json")
        
        try:
            with open(chat_path, 'w', encoding='utf-8') as f:
                json.dump(chat_history, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving chat history: {e}")
            return False
    
    def load_chat_history(self, workspace_name: str) -> List[Dict]:
        """
        Load chat history for a workspace.
        
        Args:
            workspace_name: Name of the workspace
            
        Returns:
            List of chat messages (empty list if none exists)
        """
        workspace = self.get_workspace(workspace_name)
        if not workspace:
            return []
        
        chat_path = workspace.get("chat_history_path", f"chat_history_{self._sanitize_name(workspace_name)}.json")
        
        if os.path.exists(chat_path):
            try:
                with open(chat_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading chat history: {e}")
                return []
        return []
    
    def clear_chat_history(self, workspace_name: str) -> bool:
        """
        Clear chat history for a workspace.
        
        Args:
            workspace_name: Name of the workspace
            
        Returns:
            True if cleared successfully
        """
        return self.save_chat_history(workspace_name, [])
    
    @staticmethod
    def _sanitize_name(name: str) -> str:
        """
        Sanitize workspace name for use in file paths.
        
        Args:
            name: Workspace name
            
        Returns:
            Sanitized name safe for file systems
        """
        # Replace spaces and special characters
        safe_name = name.lower().replace(" ", "_")
        safe_name = "".join(c for c in safe_name if c.isalnum() or c == "_")
        return safe_name
    
    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp as ISO string."""
        from datetime import datetime
        return datetime.now().isoformat()


if __name__ == "__main__":
    # Test the workspace manager
    manager = WorkspaceManager()
    
    # Create test workspaces
    manager.create_workspace("Math", "Mathematics study materials")
    manager.create_workspace("History", "History notes and documents")
    manager.create_workspace("Programming", "Coding tutorials and references")
    
    # List workspaces
    print("Available workspaces:")
    for ws_name in manager.list_workspaces():
        stats = manager.get_workspace_stats(ws_name)
        print(f"  - {ws_name}: {stats['description']}")
        print(f"    Files: {stats['files_in_folder']}, Vector store: {stats['has_vector_store']}")
    
    # Get paths for a workspace
    print("\nMath workspace paths:")
    paths = manager.get_workspace_paths("Math")
    for key, path in paths.items():
        print(f"  {key}: {path}")
