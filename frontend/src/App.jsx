import { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import { getWorkspaces, createWorkspace, getChatHistory, getDocuments } from './services/api';

function App() {
  const [workspaces, setWorkspaces] = useState([]);
  const [currentWorkspace, setCurrentWorkspace] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [documents, setDocuments] = useState({});
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [showUrlInput, setShowUrlInput] = useState(false);

  useEffect(() => {
    loadWorkspaces();
  }, []);

  useEffect(() => {
    if (currentWorkspace) {
      loadChatHistory();
      loadDocuments();
    }
  }, [currentWorkspace]);

  const loadWorkspaces = async () => {
    try {
      const response = await getWorkspaces();
      const workspaceList = response.data.workspaces || [];
      setWorkspaces(workspaceList);
      
      if (workspaceList.length > 0 && !currentWorkspace) {
        setCurrentWorkspace(workspaceList[0]);
      } else if (workspaceList.length === 0) {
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

  const loadDocuments = async () => {
    try {
      const response = await getDocuments(currentWorkspace);
      setDocuments(prev => ({
        ...prev,
        [currentWorkspace]: response.data.files || []
      }));
    } catch (error) {
      console.error('Failed to load documents:', error);
    }
  };

  const handleCreateWorkspace = async (name, description = '') => {
    try {
      await createWorkspace(name, description);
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
      <div className="flex items-center justify-center h-screen bg-background-dark">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-primary border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-slate-400">Loading AI Study Assistant...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar
        workspaces={workspaces}
        currentWorkspace={currentWorkspace}
        documents={documents}
        onSwitchWorkspace={handleSwitchWorkspace}
        onCreateWorkspace={handleCreateWorkspace}
        onRefreshWorkspaces={loadWorkspaces}
        onShowUpload={() => setShowUpload(true)}
        onShowUrlInput={() => setShowUrlInput(true)}
      />
      <ChatWindow
        workspace={currentWorkspace}
        chatHistory={chatHistory}
        documents={documents[currentWorkspace] || []}
        onNewMessage={handleNewMessage}
        onClearHistory={() => setChatHistory([])}
        showUpload={showUpload}
        onShowUpload={() => setShowUpload(true)}
        onCloseUpload={() => setShowUpload(false)}
        showUrlInput={showUrlInput}
        onCloseUrlInput={() => setShowUrlInput(false)}
        onDocumentsUpdated={loadDocuments}
      />
    </div>
  );
}

export default App;
