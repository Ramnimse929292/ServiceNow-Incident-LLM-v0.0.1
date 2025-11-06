import os
import sys
from pathlib import Path
from typing import List
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import hashlib

# Import config from parent directory
sys.path.insert(0, str(Path(__file__).parent.parent))
import config

class DocumentProcessor:
    def __init__(self, persist_directory=None, collection_name=None, chunk_size=None, chunk_overlap=None):
        self.persist_directory = persist_directory or config.CHROMA_PERSIST_DIR
        self.collection_name = collection_name or config.CHROMA_COLLECTION_NAME
        self.chunk_size = chunk_size or config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or config.CHUNK_OVERLAP
        
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2"
        )
        
        # Initialize or load existing vector store
        if os.path.exists(self.persist_directory):
            self.vectordb = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name=self.collection_name
            )
        else:
            self.vectordb = None
    
    def load_document(self, file_path: str):
        """Load document based on file type"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            loader = PyPDFLoader(file_path)
        elif file_extension == '.txt':
            loader = TextLoader(file_path, encoding='utf-8')
        elif file_extension in ['.docx', '.doc']:
            loader = Docx2txtLoader(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        return loader.load()
    
    def chunk_document(self, documents, chunk_size=None, chunk_overlap=None):
        """Split documents into chunks"""
        # Use instance config or provided parameters
        chunk_size = chunk_size or self.chunk_size
        chunk_overlap = chunk_overlap or self.chunk_overlap
            
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        
        chunks = text_splitter.split_documents(documents)
        return chunks
    
    def process_and_store(self, file_path: str, metadata: dict = None):
        """Process document and store in vector database"""
        try:
            # Load document
            documents = self.load_document(file_path)
            
            # Add metadata
            if metadata:
                for doc in documents:
                    doc.metadata.update(metadata)
            
            # Add file information to metadata
            file_name = os.path.basename(file_path)
            for doc in documents:
                doc.metadata['source_file'] = file_name
                doc.metadata['file_hash'] = self._get_file_hash(file_path)
            
            # Chunk documents
            chunks = self.chunk_document(documents)
            
            # Store in vector database
            if self.vectordb is None:
                self.vectordb = Chroma.from_documents(
                    documents=chunks,
                    embedding=self.embeddings,
                    persist_directory=self.persist_directory
                )
            else:
                self.vectordb.add_documents(chunks)
            
            self.vectordb.persist()
            
            return {
                'success': True,
                'chunks_created': len(chunks),
                'file_name': file_name
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_file_hash(self, file_path: str) -> str:
        """Generate hash for file to track duplicates"""
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            buf = f.read()
            hasher.update(buf)
        return hasher.hexdigest()
    
    def search_similar(self, query: str, k: int = 3):
        """Search for similar documents in vector store"""
        if self.vectordb is None:
            return []
        
        results = self.vectordb.similarity_search(query, k=k)
        return results
    
    def get_retriever(self, k: int = 3):
        """Get retriever for QA chain"""
        if self.vectordb is None:
            # Create empty vector store if none exists
            self.vectordb = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings,
                collection_name=self.collection_name
            )
        
        return self.vectordb.as_retriever(search_kwargs={"k": k})
