import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Workspaces
export const getWorkspaces = () => api.get('/workspaces/');
export const createWorkspace = (name, description = '') => 
  api.post('/workspaces/', { name, description });
export const deleteWorkspace = (name) => api.delete(`/workspaces/${name}`);
export const renameWorkspace = (oldName, newName) => 
  api.put(`/workspaces/${oldName}/rename`, { new_name: newName });

// Documents
export const getDocuments = (workspace) => api.get(`/documents/${workspace}/list`);
export const uploadDocuments = (formData, onProgress) => 
  api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: onProgress,
  });
export const addUrls = (workspace, urls, enableOCR = false) => 
  api.post('/documents/urls', { workspace, urls, enable_ocr: enableOCR });

// Chat
export const askQuestion = (workspace, question, chatHistory = []) => 
  api.post('/chat/', {
    workspace,
    question,
    chat_history: chatHistory.map(msg => ({
      role: msg.role,
      content: msg.content
    })),
    show_sources: true,
  });
export const getChatHistory = (workspace) => api.get(`/chat/history/${workspace}`);
export const saveChatHistory = (workspace, history) => 
  api.post(`/chat/history/${workspace}`, { history });
export const exportChatHistory = (workspace) => 
  api.get(`/chat/export/${workspace}`, { responseType: 'blob' });

// Analytics
export const getAnalytics = (workspace) => api.get(`/analytics/${workspace}`);

export default api;
