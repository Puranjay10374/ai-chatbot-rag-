import { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import { getWorkspaces, createWorkspace, getChatHistory } from './services/api';
import './styles/App.css';

function App() {
  const [workspaces, setWorkspaces] = useState([]);
  const [currentWorkspace, setCurrentWorkspace] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  // Load workspaces on mount
  useEffect(() => {
    loadWorkspaces();
  }, []);

  // Load chat history when workspace changes
  useEffect(() => {
    if (currentWorkspace) {
      loadChatHistory();
    }
  }, [currentWorkspace]);

  const loadWorkspaces = async () => {
    try {
      const response = await getWorkspaces();
      const workspaceList = response.data.workspaces || [];
      setWorkspaces(workspaceList);
      
      // Set first workspace as current if available
      if (workspaceList.length > 0 && !currentWorkspace) {
        setCurrentWorkspace(workspaceList[0]);
      } else if (workspaceList.length === 0) {
        // Create default workspace if none exist
        await handleCreateWorkspace('Default');
      }
    } catch (error) {
      console.error('Failed to load workspaces:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadChatHistory = async () => {
    try {
      const response = await getChatHistory(currentWorkspace);
      setChatHistory(response.data.history || []);
    } catch (error) {
      console.error('Failed to load chat history:', error);
      setChatHistory([]);
    }
  };

  const handleCreateWorkspace = async (name) => {
    try {
      await createWorkspace(name);
      await loadWorkspaces();
      setCurrentWorkspace(name);
      setChatHistory([]);
    } catch (error) {
      console.error('Failed to create workspace:', error);
      alert('Failed to create workspace');
    }
  };

  const handleSwitchWorkspace = (workspace) => {
    setCurrentWorkspace(workspace);
  };

  const handleNewMessage = (message) => {
    setChatHistory(prev => [...prev, message]);
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <p>Loading AI Study Assistant...</p>
      </div>
    );
  }

  return (
    <div className="app">
      <Sidebar
        workspaces={workspaces}
        currentWorkspace={currentWorkspace}
        onSwitchWorkspace={handleSwitchWorkspace}
        onCreateWorkspace={handleCreateWorkspace}
        onRefreshWorkspaces={loadWorkspaces}
      />
      <ChatWindow
        workspace={currentWorkspace}
        chatHistory={chatHistory}
        onNewMessage={handleNewMessage}
        onClearHistory={() => setChatHistory([])}
      />
    </div>
  );
}

export default App;
