import { useState } from 'react';
import { Plus, Folder, Trash2, Edit2, Check, X, RefreshCw } from 'lucide-react';
import { deleteWorkspace, renameWorkspace } from '../services/api';
import '../styles/Sidebar.css';

function Sidebar({ workspaces, currentWorkspace, onSwitchWorkspace, onCreateWorkspace, onRefreshWorkspaces }) {
  const [isCreating, setIsCreating] = useState(false);
  const [newWorkspaceName, setNewWorkspaceName] = useState('');
  const [editingWorkspace, setEditingWorkspace] = useState(null);
  const [editName, setEditName] = useState('');

  const handleCreate = () => {
    if (newWorkspaceName.trim()) {
      onCreateWorkspace(newWorkspaceName.trim());
      setNewWorkspaceName('');
      setIsCreating(false);
    }
  };

  const handleDelete = async (workspace, e) => {
    e.stopPropagation();
    if (window.confirm(`Delete workspace "${workspace}"?`)) {
      try {
        await deleteWorkspace(workspace);
        onRefreshWorkspaces();
      } catch (error) {
        alert('Failed to delete workspace');
      }
    }
  };

  const handleRename = async (oldName) => {
    if (editName.trim() && editName !== oldName) {
      try {
        await renameWorkspace(oldName, editName.trim());
        onRefreshWorkspaces();
        setEditingWorkspace(null);
      } catch (error) {
        alert('Failed to rename workspace');
      }
    } else {
      setEditingWorkspace(null);
    }
  };

  const startEdit = (workspace, e) => {
    e.stopPropagation();
    setEditingWorkspace(workspace);
    setEditName(workspace);
  };

  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <h2>🎓 AI Study Assistant</h2>
        <button 
          className="refresh-btn"
          onClick={onRefreshWorkspaces}
          title="Refresh workspaces"
        >
          <RefreshCw size={16} />
        </button>
      </div>

      <div className="sidebar-section">
        <div className="section-header">
          <span>Workspaces</span>
          <button 
            className="icon-btn"
            onClick={() => setIsCreating(true)}
            title="New workspace"
          >
            <Plus size={18} />
          </button>
        </div>

        {isCreating && (
          <div className="workspace-input">
            <input
              type="text"
              placeholder="Workspace name..."
              value={newWorkspaceName}
              onChange={(e) => setNewWorkspaceName(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleCreate()}
              autoFocus
            />
            <button onClick={handleCreate} className="icon-btn success">
              <Check size={16} />
            </button>
            <button 
              onClick={() => {
                setIsCreating(false);
                setNewWorkspaceName('');
              }}
              className="icon-btn danger"
            >
              <X size={16} />
            </button>
          </div>
        )}

        <div className="workspace-list">
          {workspaces.map(workspace => (
            <div
              key={workspace}
              className={`workspace-item ${workspace === currentWorkspace ? 'active' : ''}`}
              onClick={() => onSwitchWorkspace(workspace)}
            >
              {editingWorkspace === workspace ? (
                <div className="workspace-input" onClick={(e) => e.stopPropagation()}>
                  <input
                    type="text"
                    value={editName}
                    onChange={(e) => setEditName(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleRename(workspace)}
                    autoFocus
                  />
                  <button 
                    onClick={() => handleRename(workspace)}
                    className="icon-btn success"
                  >
                    <Check size={14} />
                  </button>
                  <button 
                    onClick={() => setEditingWorkspace(null)}
                    className="icon-btn danger"
                  >
                    <X size={14} />
                  </button>
                </div>
              ) : (
                <>
                  <Folder size={16} />
                  <span className="workspace-name">{workspace}</span>
                  <div className="workspace-actions">
                    <button
                      onClick={(e) => startEdit(workspace, e)}
                      className="icon-btn"
                      title="Rename"
                    >
                      <Edit2 size={14} />
                    </button>
                    <button
                      onClick={(e) => handleDelete(workspace, e)}
                      className="icon-btn danger"
                      title="Delete"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="sidebar-footer">
        <div className="status-indicator">
          <span className="status-dot"></span>
          <span>Backend Connected</span>
        </div>
      </div>
    </div>
  );
}

export default Sidebar;
