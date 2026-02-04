import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Workspaces
export const getWorkspaces = () => api.get('/api/workspaces');
export const createWorkspace = (name) => api.post('/api/workspaces', { name });
export const deleteWorkspace = (workspace) => api.delete(`/api/workspaces/${workspace}`);
export const renameWorkspace = (oldName, newName) => 
  api.put(`/api/workspaces/${oldName}`, { new_name: newName });

// Documents
export const uploadDocuments = (workspace, files, enableOcr = false) => {
  const formData = new FormData();
  files.forEach(file => formData.append('files', file));
  formData.append('workspace', workspace);
  formData.append('enable_ocr', enableOcr);
  
  return api.post('/api/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
};

export const processUrls = (workspace, urls) => 
  api.post('/api/documents/urls', { workspace, urls });

export const getDocuments = (workspace) => 
  api.get(`/api/documents/${workspace}`);

export const deleteDocument = (workspace, documentId) => 
  api.delete(`/api/documents/${workspace}/${documentId}`);

// Chat
export const askQuestion = (workspace, question) => 
  api.post('/api/chat', { workspace, question });

export const getChatHistory = (workspace) => 
  api.get(`/api/chat/history/${workspace}`);

export const saveChatHistory = (workspace, history) => 
  api.post('/api/chat/history', { workspace, history });

// Analytics
export const getAnalytics = (workspace) => 
  api.get(`/api/analytics/${workspace}`);

// Health check
export const checkHealth = () => api.get('/health');

export default api;
