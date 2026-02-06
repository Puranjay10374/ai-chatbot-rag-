import { useState, useRef, useEffect } from 'react';
import MessageBubble from './MessageBubble';
import FileUpload from './FileUpload';
import { askQuestion, saveChatHistory, exportChatHistory } from '../services/api';

function ChatWindow({ 
  workspace, 
  chatHistory, 
  documents,
  onNewMessage, 
  onClearHistory,
  showUpload,
  onShowUpload,
  onCloseUpload,
  showUrlInput,
  onCloseUrlInput,
  onDocumentsUpdated
}) {
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [currentDoc, setCurrentDoc] = useState(null);
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory]);

  useEffect(() => {
    if (documents && documents.length > 0) {
      setCurrentDoc(documents[0]);
    }
  }, [documents]);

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
      const response = await askQuestion(workspace, input, chatHistory);
      const assistantMessage = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources || [],
        followUpQuestions: response.data.follow_up_questions || [],
        timestamp: new Date().toISOString(),
      };
      onNewMessage(assistantMessage);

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

  const handleFollowUp = (question) => {
    setInput(question);
    textareaRef.current?.focus();
  };

  const handleExport = async () => {
    try {
      const response = await exportChatHistory(workspace);
      const blob = new Blob([response.data], { type: 'text/markdown' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `chat_export_${workspace}_${new Date().toISOString().split('T')[0]}.md`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Export failed:', error);
      alert('Failed to export chat history');
    }
  };

  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = '48px';
      textarea.style.height = Math.min(textarea.scrollHeight, 128) + 'px';
    }
  };

  useEffect(() => {
    adjustTextareaHeight();
  }, [input]);

  return (
    <main className="flex-1 flex flex-col relative bg-background-dark overflow-hidden">
      {/* Header */}
      <header className="h-20 shrink-0 flex items-center justify-between px-8 border-b border-white/5 bg-gradient-to-r from-background-dark via-primary/5 to-purple-900/10 backdrop-blur-sm z-10">
        <div className="flex items-center gap-4">
          <div className="p-2 bg-surface-dark rounded-lg border border-white/5 shadow-sm">
            <span className="material-symbols-outlined text-primary text-[24px]">picture_as_pdf</span>
          </div>
          <div>
            <h2 className="text-white text-lg font-semibold leading-tight">
              {currentDoc || workspace}
            </h2>
            <p className="text-slate-400 text-xs">
              {documents.length} document{documents.length !== 1 ? 's' : ''} • {chatHistory.length} messages
            </p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <button 
            onClick={handleExport}
            disabled={chatHistory.length === 0}
            className="p-2 text-slate-400 hover:text-white transition-colors disabled:opacity-30 disabled:cursor-not-allowed" 
            title="Export Chat"
          >
            <span className="material-symbols-outlined">download</span>
          </button>
          <button 
            onClick={onClearHistory}
            className="p-2 text-slate-400 hover:text-white transition-colors" 
            title="Clear History"
          >
            <span className="material-symbols-outlined">delete</span>
          </button>
        </div>
      </header>

      {/* Chat Stream */}
      <div className="flex-1 overflow-y-auto p-8 scroll-smooth pb-32">
        <div className="max-w-4xl mx-auto flex flex-col gap-8">
          {chatHistory.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center py-20">
              <div className="w-16 h-16 bg-primary/20 rounded-2xl flex items-center justify-center mb-4">
                <span className="material-symbols-outlined text-primary text-[32px]">auto_awesome</span>
              </div>
              <h3 className="text-xl font-semibold text-white mb-2">Start a Conversation</h3>
              <p className="text-slate-400 max-w-md">
                Ask me anything about your documents. I'll provide answers with sources from your uploaded materials.
              </p>
            </div>
          ) : (
            <>
              {chatHistory.map((message, idx) => (
                <MessageBubble key={idx} message={message} onFollowUpClick={handleFollowUp} />
              ))}
              {loading && (
                <div className="flex items-start gap-4">
                  <div className="w-8 h-8 rounded-lg bg-primary/20 shrink-0 flex items-center justify-center text-primary border border-primary/20">
                    <span className="material-symbols-outlined text-[18px]">auto_awesome</span>
                  </div>
                  <div className="bg-slate-800/50 border border-white/5 text-slate-200 px-6 py-5 rounded-2xl rounded-tl-sm">
                    <div className="flex gap-2">
                      <div className="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                      <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Floating Input Area */}
      <div className="absolute bottom-0 left-0 w-full p-6 bg-gradient-to-t from-background-dark via-background-dark/90 to-transparent pointer-events-none z-20">
        <div className="max-w-3xl mx-auto pointer-events-auto">
          <div className="relative flex items-end gap-2 bg-surface-dark border border-white/10 rounded-2xl shadow-2xl shadow-black/50 p-2 focus-within:border-primary/50 focus-within:ring-1 focus-within:ring-primary/50 transition-all">
            {/* Attach Button */}
            <button 
              onClick={() => onShowUpload()}
              className="p-3 text-slate-400 hover:text-white hover:bg-white/5 rounded-xl transition-colors shrink-0" 
              title="Attach file"
            >
              <span className="material-symbols-outlined">attach_file</span>
            </button>

            {/* Text Area */}
            <textarea
              ref={textareaRef}
              className="w-full bg-transparent border-0 text-white placeholder-slate-500 focus:ring-0 resize-none py-3 max-h-32 text-sm leading-relaxed outline-none"
              placeholder="Ask anything about your documents..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              rows="1"
              style={{ minHeight: '48px' }}
            />

            {/* Right Actions */}
            <div className="flex items-center gap-1 shrink-0 pb-1">
              <button 
                onClick={handleSend}
                disabled={!input.trim() || loading}
                className="p-3 bg-primary hover:bg-primary/90 text-white rounded-xl shadow-lg shadow-primary/25 transition-all hover:scale-105 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span className="material-symbols-outlined text-[20px]">send</span>
              </button>
            </div>
          </div>
          <p className="text-center text-xs text-slate-600 mt-3 font-medium">
            AI can make mistakes. Please verify important information.
          </p>
        </div>
      </div>

      {/* Upload Modal */}
      {showUpload && (
        <FileUpload 
          workspace={workspace}
          onClose={onCloseUpload}
          onUploadComplete={onDocumentsUpdated}
        />
      )}
    </main>
  );
}

export default ChatWindow;
