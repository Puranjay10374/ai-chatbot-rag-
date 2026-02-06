import { useState } from 'react';

function MessageBubble({ message, onFollowUpClick }) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';
  const isError = message.error;

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const formatTime = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  };

  if (isUser) {
    return (
      <div className="flex flex-col items-end gap-2 group">
        <div className="flex items-end gap-3 max-w-[80%]">
          <div className="bg-surface-dark border border-white/5 text-slate-200 px-5 py-4 rounded-2xl rounded-tr-sm shadow-md">
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
            {message.timestamp && (
              <p className="text-xs text-slate-500 mt-2">{formatTime(message.timestamp)}</p>
            )}
          </div>
          <div className="w-8 h-8 rounded-full bg-slate-700 shrink-0 flex items-center justify-center overflow-hidden border border-white/10">
            <span className="text-[10px] font-bold text-slate-300">ME</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-start gap-2">
      <div className="flex items-start gap-4 max-w-[90%]">
        <div className="w-8 h-8 rounded-lg bg-primary/20 shrink-0 flex items-center justify-center text-primary border border-primary/20 mt-1">
          <span className="material-symbols-outlined text-[18px]">auto_awesome</span>
        </div>
        <div className="flex flex-col gap-4">
          {/* Message Bubble */}
          <div className={`border px-6 py-5 rounded-2xl rounded-tl-sm shadow-sm backdrop-blur-sm ${
            isError 
              ? 'bg-red-900/20 border-red-500/20 text-red-200' 
              : 'bg-slate-800/50 border-white/5 text-slate-200'
          }`}>
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{message.content}</p>
            {message.timestamp && (
              <p className="text-xs text-slate-500 mt-2">{formatTime(message.timestamp)}</p>
            )}
          </div>

          {/* Source References */}
          {message.sources && message.sources.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {message.sources.map((source, idx) => (
                <div
                  key={idx}
                  className="px-3 py-1.5 rounded-full bg-surface-dark border border-white/5 hover:border-primary/50 cursor-pointer flex items-center gap-2 transition-colors group"
                >
                  <span className="material-symbols-outlined text-slate-500 text-[14px] group-hover:text-primary transition-colors">
                    description
                  </span>
                  <span className="text-xs text-slate-400 group-hover:text-white transition-colors">
                    {source.metadata?.source || `Source ${idx + 1}`}
                  </span>
                </div>
              ))}
            </div>
          )}

          {/* Follow-up Questions */}
          {message.followUpQuestions && message.followUpQuestions.length > 0 && (
            <div className="flex flex-col gap-2">
              <p className="text-xs font-medium text-slate-400">💡 You might want to ask:</p>
              <div className="flex flex-wrap gap-2">
                {message.followUpQuestions.map((question, idx) => (
                  <button
                    key={idx}
                    onClick={() => onFollowUpClick && onFollowUpClick(question)}
                    className="px-3 py-2 bg-surface-dark border border-primary/20 hover:border-primary/60 rounded-lg text-xs text-slate-300 hover:text-white transition-all hover:scale-105 active:scale-95"
                  >
                    {question}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Action Buttons */}
          {!isError && (
            <div className="flex items-center gap-3 pl-1">
              <button 
                onClick={handleCopy}
                className="text-slate-500 hover:text-white transition-colors p-1" 
                title={copied ? "Copied!" : "Copy"}
              >
                <span className="material-symbols-outlined text-[16px]">
                  {copied ? 'check' : 'content_copy'}
                </span>
              </button>
              <button className="text-slate-500 hover:text-white transition-colors p-1" title="Regenerate">
                <span className="material-symbols-outlined text-[16px]">refresh</span>
              </button>
              <button className="text-slate-500 hover:text-white transition-colors p-1" title="Good response">
                <span className="material-symbols-outlined text-[16px]">thumb_up</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default MessageBubble;
