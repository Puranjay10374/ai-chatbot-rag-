import { User, Bot, ExternalLink } from 'lucide-react';
import '../styles/MessageBubble.css';

function MessageBubble({ message }) {
  const isUser = message.role === 'user';
  const isError = message.error;

  return (
    <div className={`message ${isUser ? 'user' : 'assistant'} ${isError ? 'error' : ''}`}>
      <div className="message-avatar">
        {isUser ? <User size={20} /> : <Bot size={20} />}
      </div>
      
      <div className="message-content">
        <div className="message-text">{message.content}</div>
        
        {message.sources && message.sources.length > 0 && (
          <div className="message-sources">
            <p className="sources-title">📚 Sources:</p>
            {message.sources.map((source, idx) => (
              <div key={idx} className="source-item">
                <ExternalLink size={14} />
                <span>{source.source}</span>
                {source.page && <span className="page-number">Page {source.page}</span>}
              </div>
            ))}
          </div>
        )}
        
        <div className="message-time">
          {new Date(message.timestamp).toLocaleTimeString()}
        </div>
      </div>
    </div>
  );
}

export default MessageBubble;
