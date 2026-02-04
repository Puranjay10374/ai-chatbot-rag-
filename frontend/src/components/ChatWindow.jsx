import { useState, useRef, useEffect } from 'react';
import { Send, Upload, Link as LinkIcon, Loader, Trash2 } from 'lucide-react';
import MessageBubble from './MessageBubble';
import FileUpload from './FileUpload';
import { askQuestion, saveChatHistory } from '../services/api';
import '../styles/ChatWindow.css';

function ChatWindow({ workspace, chatHistory, onNewMessage, onClearHistory }) {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [showUpload, setShowUpload] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    };

    onNewMessage(userMessage);
    setInput('');
    setLoading(true);

    try {
      const response = await askQuestion(workspace, input);
      const assistantMessage = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources,
        timestamp: new Date().toISOString(),
      };
      onNewMessage(assistantMessage);

      // Save chat history
      await saveChatHistory(workspace, [...chatHistory, userMessage, assistantMessage]);
    } catch (error) {
      console.error('Failed to get answer:', error);
      onNewMessage({
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        error: true,
        timestamp: new Date().toISOString(),
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClearHistory = async () => {
    if (window.confirm('Clear all chat history?')) {
      onClearHistory();
      await saveChatHistory(workspace, []);
    }
  };

  return (
    <div className="chat-window">
      <div className="chat-header">
        <div>
          <h1>Workspace: {workspace}</h1>
          <p>{chatHistory.length} messages</p>
        </div>
        <div className="chat-actions">
          <button
            className="action-btn"
            onClick={() => setShowUpload(!showUpload)}
            title="Upload documents"
          >
            <Upload size={18} />
            Upload
          </button>
          <button
            className="action-btn"
            onClick={handleClearHistory}
            title="Clear chat"
          >
            <Trash2 size={18} />
            Clear
          </button>
        </div>
      </div>

      {showUpload && (
        <FileUpload workspace={workspace} onClose={() => setShowUpload(false)} />
      )}

      <div className="messages-container">
        {chatHistory.length === 0 ? (
          <div className="empty-state">
            <h2>👋 Welcome to AI Study Assistant!</h2>
            <p>Upload documents or ask me anything about your workspace.</p>
            <div className="suggestions">
              <button onClick={() => setInput("What can you help me with?")}>
                What can you help me with?
              </button>
              <button onClick={() => setShowUpload(true)}>
                📄 Upload Documents
              </button>
            </div>
          </div>
        ) : (
          chatHistory.map((message, index) => (
            <MessageBubble key={index} message={message} />
          ))
        )}

        {loading && (
          <div className="message assistant">
            <div className="message-content">
              <Loader className="spinner-icon" size={20} />
              <span>Thinking...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder={`Ask a question about ${workspace}...`}
          rows={1}
          disabled={loading}
        />
        <button
          onClick={handleSend}
          disabled={!input.trim() || loading}
          className="send-btn"
        >
          <Send size={20} />
        </button>
      </div>
    </div>
  );
}

export default ChatWindow;
