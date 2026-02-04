# 🚀 AI Study Assistant - Backend API

FastAPI-based REST API for the AI Study Assistant RAG chatbot.

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py  # Dependency injection
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── workspaces.py   # Workspace management
│   │       ├── documents.py    # Document upload & processing
│   │       ├── chat.py         # Chat endpoints
│   │       └── analytics.py    # Analytics endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py        # Configuration settings
│   │   └── rag_engine.py    # Core RAG logic
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py       # Pydantic models
│   └── utils/               # Your existing Python files
│       ├── __init__.py
│       ├── workspace_manager.py
│       ├── vector_store.py
│       ├── document_processor.py
│       ├── chatbot.py
│       ├── analytics.py
│       ├── ocr_utils.py
│       ├── latex_utils.py
│       └── utils.py
├── requirements.txt
├── .env
├── run.py                   # Server startup script
└── README.md
```

## 🔧 Setup Instructions

### 1. Install Dependencies

Create a virtual environment and install packages:

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activate (Windows CMD)
venv\Scripts\activate.bat

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

The `.env` file is already created with default settings:

```env
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=llama3.2
ENVIRONMENT=development
```

### 3. Start Ollama (Required)

Make sure Ollama is running with Llama 3.2:

```bash
# Start Ollama
ollama serve

# In another terminal, verify the model
ollama list
```

### 4. Run the Backend

```bash
# From the backend directory
python run.py
```

The server will start on: **http://localhost:8000**

## 📚 API Documentation

Once the server is running, visit:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

## 🔌 API Endpoints

### Workspaces

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/workspaces/` | List all workspaces |
| POST | `/api/workspaces/` | Create new workspace |
| GET | `/api/workspaces/{name}` | Get workspace details |
| PUT | `/api/workspaces/{name}/rename` | Rename workspace |
| DELETE | `/api/workspaces/{name}` | Delete workspace |
| DELETE | `/api/workspaces/{name}/chat-history` | Clear chat history |

### Documents

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/documents/upload` | Upload and process files |
| POST | `/api/documents/urls` | Process URLs |
| GET | `/api/documents/{workspace}/list` | List documents |
| DELETE | `/api/documents/{workspace}/vector-store` | Delete vector DB |
| DELETE | `/api/documents/{workspace}/cache` | Clear cache |

### Chat

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat/` | Ask a question |
| GET | `/api/chat/history/{workspace}` | Get chat history |
| POST | `/api/chat/history/{workspace}` | Save chat history |

### Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/{workspace}` | Get analytics data |

## 🧪 Testing the API

### Using curl

```bash
# List workspaces
curl http://localhost:8000/api/workspaces/

# Create workspace
curl -X POST http://localhost:8000/api/workspaces/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Math", "description": "Mathematics study materials"}'

# Upload document
curl -X POST http://localhost:8000/api/documents/upload \
  -F "workspace=Math" \
  -F "files=@document.pdf" \
  -F "enable_ocr=false"

# Ask question
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "workspace": "Math",
    "question": "What are the main concepts?",
    "chat_history": [],
    "show_sources": true
  }'
```

### Using Python

```python
import requests

# List workspaces
response = requests.get("http://localhost:8000/api/workspaces/")
print(response.json())

# Create workspace
response = requests.post(
    "http://localhost:8000/api/workspaces/",
    json={"name": "Science", "description": "Science notes"}
)
print(response.json())
```

## 🎯 Features

✅ **Multi-workspace support** - Organize materials by subject  
✅ **Document processing** - PDF, DOCX, TXT, MD, HTML, PPTX  
✅ **URL scraping** - Extract content from web pages  
✅ **OCR support** - Extract text from images in PDFs  
✅ **LaTeX rendering** - Mathematical equation support  
✅ **Conversation memory** - Context-aware responses  
✅ **Analytics tracking** - Usage statistics and insights  
✅ **CORS enabled** - Ready for frontend integration  
✅ **Auto-generated docs** - Interactive API documentation  

## ⚙️ Configuration

Edit `app/core/config.py` to customize settings:

```python
class Settings(BaseSettings):
    # Ollama settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    MODEL_NAME: str = "llama3.2"
    
    # RAG settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    RETRIEVAL_K: int = 4
    
    # File upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
```

## 🔍 Troubleshooting

### Port Already in Use

```bash
# Windows - Find and kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux
lsof -ti:8000 | xargs kill -9
```

### Ollama Connection Error

```bash
# Verify Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama if not running
ollama serve
```

### Import Errors

```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Verify Python version (3.10+)
python --version
```

## 📊 Development

### Run with Auto-reload

```bash
python run.py
# or
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Check Logs

The server logs will show:
- Incoming requests
- Processing status
- Errors and exceptions
- Performance metrics

## 🚀 Next Steps

1. ✅ Backend is complete and running
2. ⏳ Create React frontend
3. ⏳ Connect frontend to backend
4. ⏳ Deploy to production

## 📝 Notes

- All workspace data is stored in `workspaces/` directory
- Vector databases use ChromaDB
- Embeddings are cached for performance
- Chat histories are auto-saved per workspace
- OCR requires Tesseract installation

## 🆘 Support

For issues or questions:
1. Check the API docs: http://localhost:8000/docs
2. Review the logs in the terminal
3. Verify Ollama is running and accessible
