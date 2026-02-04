# AI Study Assistant Chatbot (RAG)

An intelligent study assistant that answers questions based on your study materials using Retrieval-Augmented Generation (RAG).

## Features

- 📚 Upload PDF and text documents
- 🔍 Intelligent retrieval of relevant context
- 💡 Answer questions based strictly on your notes
- 🎯 No hallucination - only uses provided materials
- 🖥️ User-friendly Streamlit interface

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   - Copy `.env.example` to `.env`
   - Add your Google Gemini API key to `.env`
   - Get your free API key at: https://makersuite.google.com/app/apikey

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```

## Usage

1. Upload your study materials (PDF or TXT files)
2. Wait for documents to be processed
3. Ask questions about your materials
4. Get accurate answers based on your notes

## Project Structure

```
├── app.py                  # Streamlit UI
├── document_processor.py   # Document loading and chunking
├── vector_store.py         # ChromaDB vector store setup
├── chatbot.py             # RAG logic and query handling
├── documents/             # Uploaded documents (create this folder)
├── chroma_db/             # Vector database (auto-created)
└── requirements.txt       # Dependencies
```
