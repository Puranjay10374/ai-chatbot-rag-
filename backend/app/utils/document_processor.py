"""
Document Processor Module
Handles loading and chunking of PDF and text documents for RAG system.
Includes OCR support for images in PDFs and scanned documents.
"""

import os
from typing import List, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader, 
    TextLoader,
    Docx2txtLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader,
    UnstructuredPowerPointLoader,
    WebBaseLoader
)
from langchain_core.documents import Document
from app.utils.ocr_utils import ImageOCRProcessor, check_tesseract_installation


class DocumentProcessor:
    """Process documents by loading and splitting them into chunks."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200, 
                 enable_ocr: bool = False, tesseract_cmd: Optional[str] = None):
        """
        Initialize the document processor.
        
        Args:
            chunk_size: Maximum size of each text chunk
            chunk_overlap: Number of characters to overlap between chunks
            enable_ocr: Whether to enable OCR for image text extraction
            tesseract_cmd: Path to tesseract executable (if not in PATH)
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.enable_ocr = enable_ocr
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            # Better separators for semantic chunking
            separators=[
                "\n\n\n",  # Multiple newlines (major sections)
                "\n\n",    # Paragraphs
                "\n",      # Lines
                ". ",      # Sentences
                ", ",      # Clauses
                " ",       # Words
                ""
            ],
            is_separator_regex=False
        )
        
        # Initialize OCR processor if enabled
        self.ocr_processor = None
        if enable_ocr:
            self.ocr_processor = ImageOCRProcessor(tesseract_cmd=tesseract_cmd)
    
    def load_document(self, file_path: str) -> List[Document]:
        """
        Load a single document (PDF, TXT, DOCX, MD, HTML, or PPTX).
        For PDFs, includes OCR processing if enabled.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            List of document chunks
        """
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            # Special handling for PDFs with OCR
            if file_extension == '.pdf' and self.enable_ocr and self.ocr_processor:
                return self._load_pdf_with_ocr(file_path)
            
            # Standard loading for all file types
            if file_extension == '.pdf':
                loader = PyPDFLoader(file_path)
            elif file_extension == '.txt':
                loader = TextLoader(file_path, encoding='utf-8')
            elif file_extension == '.docx':
                loader = Docx2txtLoader(file_path)
            elif file_extension == '.md':
                loader = UnstructuredMarkdownLoader(file_path)
            elif file_extension in ['.html', '.htm']:
                loader = UnstructuredHTMLLoader(file_path)
            elif file_extension in ['.pptx', '.ppt']:
                loader = UnstructuredPowerPointLoader(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
            
            documents = loader.load()
            return documents
        
        except Exception as e:
            raise Exception(f"Error loading {file_path}: {str(e)}")
    
    def _load_pdf_with_ocr(self, pdf_path: str) -> List[Document]:
        """
        Load PDF with OCR support for images and scanned documents.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of documents with OCR-extracted text
        """
        try:
            # Check if PDF is scanned (image-based)
            is_scanned = self.ocr_processor.is_scanned_pdf(pdf_path)
            
            if is_scanned:
                print(f"Detected scanned PDF: {os.path.basename(pdf_path)}")
                print("Processing with OCR... (this may take a few minutes)")
                # Full OCR processing for scanned PDFs
                text = self.ocr_processor.extract_text_from_scanned_pdf(pdf_path)
                
                # Create a single document with all extracted text
                doc = Document(
                    page_content=text,
                    metadata={
                        'source': pdf_path,
                        'ocr_processed': True,
                        'scanned': True
                    }
                )
                return [doc]
            else:
                # Hybrid approach: native text + OCR for images
                print(f"Processing PDF with OCR for embedded images: {os.path.basename(pdf_path)}")
                text = self.ocr_processor.extract_text_from_pdf_with_ocr(pdf_path)
                
                # Create a single document
                doc = Document(
                    page_content=text,
                    metadata={
                        'source': pdf_path,
                        'ocr_processed': True,
                        'scanned': False
                    }
                )
                return [doc]
        
        except Exception as e:
            print(f"OCR processing failed, falling back to standard PDF loading: {str(e)}")
            # Fallback to standard PDF loading
            loader = PyPDFLoader(pdf_path)
            return loader.load()
    
    def load_url(self, url: str) -> List[Document]:
        """
        Load content from a web URL.
        
        Args:
            url: Web URL to scrape
            
        Returns:
            List of document chunks
        """
        try:
            loader = WebBaseLoader(url)
            documents = loader.load()
            
            # Add URL to metadata
            for doc in documents:
                doc.metadata['source'] = url
                doc.metadata['type'] = 'web'
            
            return documents
        
        except Exception as e:
            raise Exception(f"Error loading URL {url}: {str(e)}")
    
    def process_urls(self, urls: List[str]) -> List[Document]:
        """
        Load and chunk content from multiple URLs.
        
        Args:
            urls: List of web URLs to scrape
            
        Returns:
            List of chunked documents from all URLs
        """
        all_documents = []
        
        for url in urls:
            try:
                print(f"Loading URL: {url}")
                documents = self.load_url(url)
                all_documents.extend(documents)
            except Exception as e:
                print(f"Warning: Failed to load {url}: {str(e)}")
                continue
        
        # Split into chunks
        chunks = self.text_splitter.split_documents(all_documents)
        print(f"Created {len(chunks)} chunks from {len(urls)} URLs")
        
        return chunks
    
    def process_documents(self, file_paths: List[str], batch_size: int = 10) -> List[Document]:
        """
        Load and chunk multiple documents with batch processing.
        
        Args:
            file_paths: List of paths to document files
            batch_size: Number of files to process at once
            
        Returns:
            List of chunked documents ready for embedding
        """
        all_documents = []
        total_files = len(file_paths)
        
        # Process files in batches
        for i in range(0, total_files, batch_size):
            batch = file_paths[i:i + batch_size]
            print(f"\nProcessing batch {i//batch_size + 1}/{(total_files + batch_size - 1)//batch_size}")
            
            for file_path in batch:
                print(f"Loading: {os.path.basename(file_path)}")
                docs = self.load_document(file_path)
                all_documents.extend(docs)
        
        # Split documents into chunks
        print(f"\nSplitting {len(all_documents)} documents into chunks...")
        chunks = self.text_splitter.split_documents(all_documents)
        print(f"Created {len(chunks)} chunks")
        
        return chunks
    
    def process_directory(self, directory_path: str) -> List[Document]:
        """
        Process all supported files in a directory.
        
        Args:
            directory_path: Path to directory containing documents
            
        Returns:
            List of chunked documents
        """
        supported_extensions = ['.pdf', '.txt', '.docx', '.md', '.html', '.htm', '.pptx', '.ppt']
        file_paths = []
        
        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)
            if os.path.isfile(file_path):
                ext = os.path.splitext(filename)[1].lower()
                if ext in supported_extensions:
                    file_paths.append(file_path)
        
        if not file_paths:
            raise ValueError(f"No supported files found in {directory_path}")
        
        return self.process_documents(file_paths)


if __name__ == "__main__":
    # Test the document processor
    processor = DocumentProcessor()
    
    # Example usage
    try:
        chunks = processor.process_directory("documents")
        print(f"\nSuccessfully processed documents into {len(chunks)} chunks")
        print(f"First chunk preview: {chunks[0].page_content[:200]}...")
    except Exception as e:
        print(f"Error: {e}")
