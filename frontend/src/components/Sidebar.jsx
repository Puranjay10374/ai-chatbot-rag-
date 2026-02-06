import { useState } from 'react';
import { deleteWorkspace, renameWorkspace } from '../services/api';

function Sidebar({ 
  workspaces, 
  currentWorkspace, 
  documents,
  onSwitchWorkspace, 
  onCreateWorkspace, 
  onRefreshWorkspaces,
  onShowUpload,
  onShowUrlInput 
}) {
  const [isCreating, setIsCreating] = useState(false);
  const [newWorkspaceName, setNewWorkspaceName] = useState('');
  const [expandedWorkspaces, setExpandedWorkspaces] = useState([currentWorkspace]);

  const handleCreate = () => {
    if (newWorkspaceName.trim()) {
      onCreateWorkspace(newWorkspaceName.trim());
      setNewWorkspaceName('');
      setIsCreating(false);
    }
  };

  const toggleWorkspace = (workspace) => {
    setExpandedWorkspaces(prev =>
      prev.includes(workspace)
        ? prev.filter(w => w !== workspace)
        : [...prev, workspace]
    );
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

  return (
    <aside className="w-72 bg-sidebar-dark border-r border-white/5 flex flex-col justify-between shrink-0 h-full">
      {/* Sidebar Top */}
      <div className="flex flex-col p-4 gap-6">
        {/* Logo */}
        <div className="flex items-center gap-3 px-2">
          <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center text-white">
            <span className="material-symbols-outlined fill">school</span>
          </div>
          <h1 className="text-white text-lg font-semibold tracking-tight">Study AI</h1>
        </div>

        {/* Workspaces Section */}
        <div className="flex flex-col gap-2">
          <div className="flex items-center justify-between px-3 py-2">
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Workspaces</p>
            <button 
              onClick={() => setIsCreating(true)}
              className="text-slate-500 hover:text-white transition-colors"
            >
              <span className="material-symbols-outlined text-[18px]">add</span>
            </button>
          </div>

          {/* New Workspace Input */}
          {isCreating && (
            <div className="flex gap-2 px-3">
              <input
                type="text"
                placeholder="Workspace name..."
                value={newWorkspaceName}
                onChange={(e) => setNewWorkspaceName(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleCreate()}
                className="flex-1 bg-surface-dark border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-primary/50"
                autoFocus
              />
              <button 
                onClick={handleCreate}
                className="p-2 bg-primary hover:bg-primary/90 text-white rounded-lg"
              >
                <span className="material-symbols-outlined text-[18px]">check</span>
              </button>
              <button 
                onClick={() => setIsCreating(false)}
                className="p-2 text-slate-400 hover:text-white"
              >
                <span className="material-symbols-outlined text-[18px]">close</span>
              </button>
            </div>
          )}

          {/* Workspaces List */}
          <div className="flex flex-col gap-1">
            {workspaces.map((workspace) => {
              const isExpanded = expandedWorkspaces.includes(workspace);
              const workspaceDocs = documents[workspace] || [];
              const isActive = workspace === currentWorkspace;

              return (
                <details key={workspace} className="group" open={isExpanded}>
                  <summary 
                    className={`flex cursor-pointer items-center justify-between px-3 py-2 rounded-lg transition-colors list-none ${
                      isActive ? 'bg-surface-dark/50' : 'hover:bg-surface-dark'
                    }`}
                    onClick={(e) => {
                      e.preventDefault();
                      toggleWorkspace(workspace);
                      onSwitchWorkspace(workspace);
                    }}
                  >
                    <div className="flex items-center gap-3">
                      <span className={`material-symbols-outlined fill text-[20px] ${
                        isActive ? 'text-primary' : 'text-slate-500'
                      }`}>folder</span>
                      <span className={`text-sm font-medium ${
                        isActive ? 'text-white' : 'text-slate-300'
                      }`}>{workspace}</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <button
                        onClick={(e) => handleDelete(workspace, e)}
                        className="p-1 text-slate-500 hover:text-red-400 transition-colors opacity-0 group-hover:opacity-100"
                      >
                        <span className="material-symbols-outlined text-[16px]">delete</span>
                      </button>
                      <span className="material-symbols-outlined text-slate-500 group-open:rotate-180 transition-transform text-[18px]">
                        expand_more
                      </span>
                    </div>
                  </summary>
                  {workspaceDocs.length > 0 && (
                    <div className="pl-9 pr-2 py-2 flex flex-col gap-1">
                      {workspaceDocs.slice(0, 5).map((doc, idx) => (
                        <div
                          key={idx}
                          className="block px-3 py-1.5 rounded-md text-sm text-slate-400 hover:text-white hover:bg-white/5 transition-colors truncate"
                          title={doc}
                        >
                          {doc}
                        </div>
                      ))}
                      {workspaceDocs.length > 5 && (
                        <div className="px-3 py-1.5 text-xs text-slate-500">
                          +{workspaceDocs.length - 5} more
                        </div>
                      )}
                    </div>
                  )}
                </details>
              );
            })}
          </div>
        </div>
      </div>

      {/* Sidebar Footer */}
      <div className="p-4 border-t border-white/5">
        <div className="flex items-center gap-3 px-3 py-3">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-purple-500 flex items-center justify-center text-xs font-bold text-white">
            AI
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-medium text-white">Study Assistant</span>
            <span className="text-xs text-slate-500">Pro Plan</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;
