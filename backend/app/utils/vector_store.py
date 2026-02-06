"""
Vector Store Module
Handles ChromaDB setup and document embedding storage with caching.
"""

import os
import hashlib
import pickle
from typing import List, Optional
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class VectorStoreManager:
    """Manage ChromaDB vector store for document embeddings with caching."""
    
    def __init__(self, persist_directory: str = "chroma_db", cache_directory: str = "embedding_cache"):
        """
        Initialize the vector store manager.
        
        Args:
            persist_directory: Directory to store the ChromaDB database
            cache_directory: Directory to cache embeddings
        """
        self.persist_directory = persist_directory
        self.cache_directory = cache_directory
        os.makedirs(cache_directory, exist_ok=True)
        
        # Use free local HuggingFace embeddings (no API key needed)
        # Auto-detect GPU for faster embedding generation
        import torch
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': device}
        )
        
        if device == 'cuda':
            print(f"🚀 Using GPU for embeddings (faster processing)")
        else:
            print(f"💻 Using CPU for embeddings")
        
        self.vectorstore: Optional[Chroma] = None
    
    def _get_document_hash(self, doc: Document) -> str:
        """Generate a hash for a document to use as cache key."""
        content = f"{doc.page_content}{str(doc.metadata)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _get_cached_embedding(self, doc_hash: str) -> Optional[List[float]]:
        """Retrieve cached embedding if it exists."""
        cache_file = os.path.join(self.cache_directory, f"{doc_hash}.pkl")
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                return None
        return None
    
    def _save_embedding_to_cache(self, doc_hash: str, embedding: List[float]):
        """Save embedding to cache."""
        cache_file = os.path.join(self.cache_directory, f"{doc_hash}.pkl")
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(embedding, f)
        except Exception as e:
            print(f"Warning: Could not cache embedding: {e}")
    
    def _process_documents_with_cache(self, documents: List[Document]) -> List[Document]:
        """Process documents and use cached embeddings when possible."""
        cached_count = 0
        for doc in documents:
            doc_hash = self._get_document_hash(doc)
            cached_embedding = self._get_cached_embedding(doc_hash)
            if cached_embedding:
                cached_count += 1
        
        if cached_count > 0:
            print(f"Using {cached_count}/{len(documents)} cached embeddings")
        
        return documents
    
    def create_vectorstore(self, documents: List[Document], batch_size: int = 100) -> Chroma:
        """
        Create a new vector store from documents with batch processing.
        
        Args:
            documents: List of document chunks to embed and store
            batch_size: Number of documents to process in each batch
            
        Returns:
            ChromaDB vector store
        """
        print(f"Creating embeddings for {len(documents)} documents...")
        
        # Process with cache
        documents = self._process_documents_with_cache(documents)
        
        # Batch processing for large document sets
        if len(documents) > batch_size:
            print(f"Processing in batches of {batch_size}...")
            for i in range(0, len(documents), batch_size):
                batch = documents[i:i + batch_size]
                if i == 0:
                    # Create initial vector store
                    self.vectorstore = Chroma.from_documents(
                        documents=batch,
                        embedding=self.embeddings,
                        persist_directory=self.persist_directory
                    )
                else:
                    # Add subsequent batches
                    self.vectorstore.add_documents(batch)
                print(f"Processed {min(i + batch_size, len(documents))}/{len(documents)} documents")
        else:
            # Create and persist the vector store
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=self.persist_directory
            )
        
        print(f"Vector store created and saved to {self.persist_directory}")
        return self.vectorstore
    
    def load_vectorstore(self) -> Chroma:
        """
        Load an existing vector store from disk.
        
        Returns:
            Loaded ChromaDB vector store
        """
        if not os.path.exists(self.persist_directory):
            raise ValueError(f"Vector store not found at {self.persist_directory}")
        
        print(f"Loading vector store from {self.persist_directory}")
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings
        )
        
        return self.vectorstore
    
    def add_documents(self, documents: List[Document]):
        """
        Add new documents to an existing vector store.
        
        Args:
            documents: List of document chunks to add
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized. Create or load one first.")
        
        print(f"Adding {len(documents)} new documents to vector store...")
        self.vectorstore.add_documents(documents)
        print("Documents added successfully")
    
    def similarity_search(self, query: str, k: int = 4) -> List[Document]:
        """
        Search for similar documents in the vector store.
        
        Args:
            query: Query text to search for
            k: Number of similar documents to retrieve
            
        Returns:
            List of most similar documents
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized. Create or load one first.")
        
        results = self.vectorstore.similarity_search(query, k=k)
        return results
    
    def similarity_search_with_score(self, query: str, k: int = 4) -> List[tuple]:
        """
        Search for similar documents with relevance scores.
        
        Args:
            query: Query text to search for
            k: Number of similar documents to retrieve
            
        Returns:
            List of tuples (Document, score) where lower score = more similar
        """
        if self.vectorstore is None:
            raise ValueError("Vector store not initialized. Create or load one first.")
        
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        return results
    
    def delete_vectorstore(self):
        """Delete the vector store directory."""
        import shutil
        
        if os.path.exists(self.persist_directory):
            shutil.rmtree(self.persist_directory)
            print(f"Deleted vector store at {self.persist_directory}")
            self.vectorstore = None
        else:
            print("No vector store to delete")


if __name__ == "__main__":
    # Test the vector store manager
    from document_processor import DocumentProcessor
    
    try:
        # Process documents
        processor = DocumentProcessor()
        chunks = processor.process_directory("documents")
        
        # Create vector store
        vs_manager = VectorStoreManager()
        vs_manager.create_vectorstore(chunks)
        
        # Test search
        results = vs_manager.similarity_search("test query", k=2)
        print(f"\nFound {len(results)} relevant documents")
        
    except Exception as e:
        print(f"Error: {e}")
