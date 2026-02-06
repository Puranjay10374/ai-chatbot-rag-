# 🤖 AI Study Assistant - RAG Chatbot

A production-ready AI-powered study assistant that uses Retrieval-Augmented Generation (RAG) to answer questions from your documents. Built with React, FastAPI, and Ollama for completely local, private AI.

![Python](https://img.shields.io/badge/Python-3.13-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)
![React](https://img.shields.io/badge/React-19.2-blue.svg)
![Ollama](https://img.shields.io/badge/Ollama-qwen2.5:7b-red.svg)

## ✨ Features

### 🎯 Core Features
- **Multi-Document Chat**: Upload PDFs, DOCX, TXT, MD, HTML, and PPTX files
- **Intelligent RAG**: Advanced retrieval with query expansion, reranking, and deduplication
- **Source Citations**: Every answer includes references to source documents
- **Conversation Memory**: Maintains context across multiple questions
- **Follow-up Suggestions**: AI-generated follow-up questions after each response
- **Chat Export**: Download conversations as Markdown files
- **Document Summarization**: Auto-generates summaries on document upload

### 🚀 Advanced Optimizations
- **GPU Acceleration**: Automatic CUDA detection for fast embeddings (RTX 4050 compatible)
- **Smart Chunking**: 800-character chunks with 150-character overlap for optimal retrieval
- **Query Enhancement**: Expands queries using conversation history
- **Keyword Reranking**: Boosts relevance with keyword-based document scoring
- **Score Filtering**: Filters out low-quality results (L2 distance < 1.5)
- **Response Structuring**: Organized answers with direct response, explanation, and summary

### 🎨 Modern UI
- **Dark Theme**: Beautiful purple/dark design (#121022 background, #3b2bee primary)
- **Real-time Updates**: Instant response streaming with typing indicators
- **Workspace Management**: Organize documents into separate workspaces
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Material Design Icons**: Clean, modern iconography

## 🏗️ Architecture

```
ai-chatbot-rag/
├── frontend/                 # React + Vite frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   │   ├── ChatWindow.jsx       # Main chat interface
│   │   │   ├── MessageBubble.jsx    # Message rendering
│   │   │   ├── FileUpload.jsx       # Document upload modal
│   │   │   └── Sidebar.jsx          # Workspace navigation
│   │   ├── services/
│   │   │   └── api.js               # Axios API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── backend/                  # FastAPI backend
│   ├── app/
│   │   ├── main.py                  # FastAPI application
│   │   ├── api/
│   │   │   ├── dependencies.py      # Dependency injection
│   │   │   └── routes/
│   │   │       ├── chat.py          # Chat API
│   │   │       ├── documents.py     # File upload
│   │   │       ├── workspaces.py    # Workspace management
│   │   │       └── analytics.py     # Usage analytics
│   │   ├── core/
│   │   │   ├── config.py            # Settings (model, chunk size, etc.)
│   │   │   └── rag_engine.py        # RAG orchestration
│   │   ├── models/
│   │   │   └── schemas.py           # Pydantic request/response models
│   │   └── utils/
│   │       ├── chatbot.py           # Core RAG logic
│   │       ├── vector_store.py      # ChromaDB management
│   │       ├── document_processor.py # Document parsing
│   │       ├── analytics.py         # Usage tracking
│   │       ├── workspace_manager.py # Workspace organization
│   │       └── utils.py             # Helper functions
│   └── requirements.txt
│
├── chroma_db/                # Vector database storage
├── documents/                # Uploaded documents
└── workspaces/               # Workspace data
```

## 🛠️ Tech Stack

### Backend
- **FastAPI**: High-performance REST API framework
- **LangChain**: RAG orchestration framework
- **ChromaDB**: Vector database for embeddings
- **Ollama**: Local LLM inference (qwen2.5:7b)
- **sentence-transformers**: all-MiniLM-L6-v2 for embeddings
- **PyPDF2**: PDF parsing
- **python-docx**: DOCX parsing
- **Tesseract OCR**: Image text extraction (optional)

### Frontend
- **React 19.2**: UI framework
- **Vite 7.2.5**: Build tool with rolldown
- **Tailwind CSS 3**: Utility-first CSS (CDN)
- **Axios 1.13.4**: HTTP client
- **Material Design Icons**: Icon library

### AI Models
- **LLM**: qwen2.5:7b (4-5GB VRAM, runs on RTX 4050)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2 (384 dimensions)
- **Context Window**: 4096 tokens
- **Temperature**: 0.1 (factual responses)

## 📦 Installation

### Prerequisites
- **Python 3.11+** (tested on 3.13)
- **Node.js 18+**
- **Ollama** ([Install from ollama.com](https://ollama.com))
- **NVIDIA GPU** (optional, for acceleration - RTX 4050 or better)
- **Windows 10/11** (or Linux/Mac with modifications)

### 1. Clone the Repository
```bash
git clone <repository-url>
cd ai-chatbot-rag
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows PowerShell:
venv\Scripts\Activate.ps1
# Windows CMD:
venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Install Ollama Model

```bash
# Download and install Ollama from ollama.com
# Then pull the qwen2.5:7b model (requires ~4.5GB download)
ollama pull qwen2.5:7b

# Start Ollama server (keep this running in a separate terminal)
ollama serve
```

### 5. Configuration (Optional)

Create `backend/.env` to customize settings:

```env
# Model Settings
MODEL_NAME=qwen2.5:7b
MODEL_TEMPERATURE=0.1
OLLAMA_BASE_URL=http://localhost:11434

# RAG Settings
CHUNK_SIZE=800
CHUNK_OVERLAP=150
RETRIEVAL_K=5

# API Settings
CORS_ORIGINS=["http://localhost:5173","http://localhost:5174"]
```

## 🚀 Running the Application

You need **3 terminals** running simultaneously:

### Terminal 1: Ollama Server

```bash
ollama serve
```

Keep this running in the background.

### Terminal 2: Backend Server

```bash
cd backend

# Activate virtual environment first
venv\Scripts\Activate.ps1

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at:
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Interactive docs**: http://localhost:8000/redoc

### Terminal 3: Frontend Server

```bash
cd frontend
npm run dev
```

Frontend will be available at: **http://localhost:5174**

## 📖 Usage Guide

### 1. Create a Workspace
1. Open http://localhost:5174 in your browser
2. Click **"+ New Workspace"** button in the sidebar
3. Enter a workspace name (e.g., "Physics Notes", "Computer Science")
4. Click **Create**

### 2. Upload Documents
1. Select your workspace from the sidebar
2. Click the **📎 Attach** button at the bottom of the chat
3. Select files (PDF, DOCX, TXT, MD, HTML, or PPTX)
4. Check "Enable OCR" if your documents contain images with text
5. Click **Upload** and wait for processing (typically 5-10 seconds per document)

### 3. Start Chatting
1. Type your question in the input box at the bottom
2. Press **Enter** or click the **Send** button
3. View the AI's response with source citations
4. Click on follow-up question chips below the response for deeper exploration
5. Continue the conversation - the AI remembers previous questions

### 4. Export Chat
1. Click the **Download** icon (⬇) in the chat header
2. Chat will be exported as a Markdown file with timestamps
3. Save to your preferred location

### 5. Manage Workspaces
- **Switch workspaces**: Click on workspace name in sidebar
- **Delete workspace**: Click the trash icon next to workspace name
- **Clear chat**: Click the delete icon (🗑️) in the chat header

## ⚙️ Configuration

### RAG Parameters (backend/app/core/config.py)

```python
# Model Configuration
MODEL_NAME = "qwen2.5:7b"           # LLM model
MODEL_TEMPERATURE = 0.1              # Lower = more factual, higher = more creative (0.0-1.0)

# Chunking Strategy
CHUNK_SIZE = 800                     # Characters per chunk (optimal: 600-1000)
CHUNK_OVERLAP = 150                  # Overlap between chunks (optimal: 100-200)

# Retrieval Configuration
RETRIEVAL_K = 5                      # Number of chunks to retrieve (3-10)

# File Upload
MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50MB max file size
ALLOWED_EXTENSIONS = [".pdf", ".txt", ".docx", ".md", ".html", ".htm", ".pptx", ".ppt"]
```

### Performance Tuning

**For Better Quality:**
```python
RETRIEVAL_K = 7-10          # More context
CHUNK_SIZE = 600            # Smaller, more precise chunks
CHUNK_OVERLAP = 200         # More overlap for continuity
MODEL_TEMPERATURE = 0.0     # Deterministic answers
```

**For Faster Responses:**
```python
RETRIEVAL_K = 3-4           # Less context
CHUNK_SIZE = 1000           # Larger chunks
MODEL_NAME = "llama3.2:3b"  # Smaller, faster model
```

**For Low VRAM (< 6GB):**
```python
# In backend/app/utils/chatbot.py, line 99:
num_ctx = 2048              # Reduce from 4096

# Use smaller model:
ollama pull llama3.2:1b
MODEL_NAME = "llama3.2:1b"

# Disable GPU in vector_store.py
model_kwargs = {"device": "cpu"}
```

## 🎯 API Endpoints

### Chat Endpoints
```
POST   /api/chat/                      # Ask a question
GET    /api/chat/history/{workspace}   # Get chat history
POST   /api/chat/history/{workspace}   # Save chat history
GET    /api/chat/export/{workspace}    # Export chat as Markdown
```

### Document Endpoints
```
POST   /api/documents/upload            # Upload files (multipart/form-data)
GET    /api/documents/{workspace}/list  # List documents
POST   /api/documents/urls              # Process web URLs
DELETE /api/documents/{workspace}/cache # Clear embedding cache
```

### Workspace Endpoints
```
GET    /api/workspaces/                 # List all workspaces
POST   /api/workspaces/                 # Create workspace
DELETE /api/workspaces/{name}            # Delete workspace
PUT    /api/workspaces/{name}/rename    # Rename workspace
```

### Analytics Endpoints
```
GET    /api/analytics/{workspace}       # Get usage statistics
```

## 🔍 How It Works

### RAG Pipeline

**1. Document Processing**
- Documents split into 800-character chunks with 150-character overlap
- Each chunk embedded using sentence-transformers (all-MiniLM-L6-v2)
- Embeddings stored in ChromaDB with metadata (source file, page number)
- Cached locally for faster subsequent queries

**2. Query Processing**
- User question expanded with keywords from previous conversation
- Query embedded using the same sentence-transformer model
- Similarity search in ChromaDB (L2 distance metric)
- Retrieve top 7 chunks initially

**3. Reranking & Filtering**
- Filter chunks with L2 distance < 1.5 (quality threshold)
- Score remaining chunks by keyword relevance to query
- Remove duplicate content using fingerprinting (first 100 chars)
- Select top 5 chunks for final context

**4. Answer Generation**
- Format chunks with source citations
- Combine with last 5 conversation turns for context
- Send to qwen2.5:7b with structured prompt
- Temperature 0.1 ensures factual, grounded responses

**5. Follow-up Generation** (Optional)
- Separate LLM call with shorter prompt
- Generates 3 relevant follow-up questions
- 10-second timeout to prevent blocking
- Falls back gracefully if generation fails

**6. Response Assembly**
- Return answer with sources, confidence score, and follow-ups
- Log query metrics (response time, confidence, sources used)
- Save to chat history for conversation continuity

## 🐛 Troubleshooting

### Backend Won't Start

**Error: Port 8000 already in use**
```bash
# Windows PowerShell:
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process

# Or use different port:
uvicorn app.main:app --reload --port 8001
```

**Error: Module not found**
```bash
# Make sure virtual environment is activated
venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Ollama Connection Error

**Error: Connection refused to localhost:11434**
```bash
# Make sure Ollama is running
ollama serve

# Test if model is available
ollama list

# Pull model if not installed
ollama pull qwen2.5:7b
```

**Model too slow or timing out**
```bash
# Use smaller model
ollama pull llama3.2:3b
# Update backend/.env:
MODEL_NAME=llama3.2:3b
```

### Upload Fails (422 Unprocessable Content)

**PPTX files failing**
```bash
pip install python-pptx unstructured python-magic-bin filetype
```

**File too large**
- Reduce file size to < 50MB
- Or increase MAX_UPLOAD_SIZE in config.py

**OCR not working**
```bash
# Install Tesseract OCR
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
# Add to PATH or specify path in document_processor.py
```

### Slow Responses

**Response takes > 10 seconds**
1. Reduce RETRIEVAL_K to 3-4
2. Use smaller model: `ollama pull llama3.2:3b`
3. Disable follow-up generation:
   ```python
   # In backend/app/utils/chatbot.py, comment out lines 339-350
   # follow_ups = []
   ```

**First query very slow**
- Normal! Model loads into memory on first query
- Subsequent queries will be much faster (2-5s)

### Follow-up Questions Not Showing

**Check backend terminal for debug messages:**
```
[DEBUG] Generating follow-up questions...
[DEBUG] Got response: ...
[DEBUG] Parsed X questions: [...]
```

**If no debug messages appear:**
- Follow-up generation is timing out (10s limit)
- Increase timeout in chatbot.py line 415
- Or disable feature temporarily

**If empty array returned:**
- Model failed to generate valid questions
- Check Ollama is responding: `ollama run qwen2.5:7b "test"`

### Frontend Issues

**Empty workspace list**
- Create a new workspace - backend starts with no workspaces

**Chat not sending messages**
- Check browser console (F12) for errors
- Verify backend is running on port 8000
- Check CORS settings in backend/app/core/config.py

**Upload modal not closing**
- Hard refresh: Ctrl+Shift+R
- Check browser console for errors

## 🔒 Privacy & Security

- **100% Local Processing**: All AI processing happens on your machine
- **No Internet Required**: After downloading models, works completely offline
- **No Cloud APIs**: Doesn't use OpenAI, Anthropic, or any external services
- **Private Documents**: Your files stay in your local `documents/` folder
- **No Tracking**: No analytics or telemetry sent anywhere
- **GPU Isolated**: Uses local GPU, no cloud compute

## 📈 Performance Benchmarks

**Test Environment**: Dell G15, RTX 4050 (6GB VRAM), 16GB RAM, Windows 11

| Operation | Time | Notes |
|-----------|------|-------|
| Document Processing | 5-10s | Per 10-page PDF |
| Embedding Generation | ~2s | 100 chunks (with GPU) |
| Query Response | 2-5s | Average response time |
| Follow-up Generation | 3-8s | Additional time per query |
| First Query | 10-15s | Model loading time |
| Vector Search | <0.5s | ChromaDB similarity search |

**Memory Usage:**
- qwen2.5:7b: ~5GB VRAM when loaded
- Backend API: ~500MB RAM
- Frontend: ~200MB RAM
- ChromaDB: Scales with documents (~10MB per 100 pages)

## 🎨 Customization

### Change Theme Colors

Edit `frontend/src/App.css`:
```css
:root {
  --background-dark: #121022;    /* Main background */
  --surface-dark: #1a1828;       /* Card/surface background */
  --primary: #3b2bee;            /* Primary accent color */
}
```

### Modify Prompt Template

Edit `backend/app/utils/chatbot.py`, lines 25-65:
```python
DEFAULT_PROMPT_TEMPLATE = """Your custom prompt here..."""
```

### Add New Document Types

Edit `backend/app/core/config.py`:
```python
ALLOWED_EXTENSIONS = [".pdf", ".txt", ".docx", ".md", ".html", ".pptx", ".epub"]
```

Then add loader in `backend/app/utils/document_processor.py`

## 🤝 Contributing

Contributions welcome! Priority areas:

- [ ] Response streaming for real-time output
- [ ] Multi-language support (non-English documents)
- [ ] Advanced OCR for handwritten notes
- [ ] Graph-based document relations
- [ ] Voice input/output
- [ ] Mobile-responsive improvements
- [ ] Dark/light theme toggle
- [ ] Document versioning

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- **Ollama** - For making local LLM inference accessible
- **LangChain** - For the excellent RAG framework
- **ChromaDB** - For the fast, embedded vector database
- **Qwen Team** - For the powerful qwen2.5 model
- **Tailwind CSS** - For beautiful, rapid styling
- **FastAPI** - For the lightning-fast backend framework
- **Vite** - For the blazing-fast build tool

## 🆘 Support

**Having issues?**
1. Check the [Troubleshooting](#-troubleshooting) section above
2. Review API docs at http://localhost:8000/docs
3. Check backend terminal for error messages
4. Check browser console (F12) for frontend errors
5. Open an issue on GitHub with:
   - Error message
   - Steps to reproduce
   - System info (OS, Python version, Node version)

## 🗺️ Roadmap

**v2.0 (Current)**
- ✅ Modern UI with Tailwind CSS
- ✅ Multi-workspace support
- ✅ Follow-up question generation
- ✅ Chat export functionality
- ✅ Document summarization
- ✅ GPU acceleration

**v2.1 (Planned)**
- [ ] Streaming responses
- [ ] Multi-user support
- [ ] Advanced analytics dashboard
- [ ] Document comparison
- [ ] Batch question answering

**v3.0 (Future)**
- [ ] Multi-modal support (images, tables, graphs)
- [ ] Knowledge graph visualization
- [ ] Collaborative workspaces
- [ ] Plugin system
- [ ] Mobile app

---

**Built with ❤️ using React, FastAPI, and Ollama**

*Last Updated: February 2026*
