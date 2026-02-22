"""
RAG System for Safety Support
Uses Azure OpenAI embeddings and in-memory vector store
"""
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np
from openai import OpenAI
import os
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)


class SafetyKnowledgeBase:
    """In-memory vector store for safety policies"""
    
    def __init__(self):
        """Initialize the knowledge base"""
        self.documents: List[Dict[str, Any]] = []
        self.embeddings: Optional[np.ndarray] = None
        self.client: Optional[OpenAI] = None
        
        # Initialize Azure OpenAI client
        # Use BASE_URL for OpenAI client (includes /openai/v1 path)
        endpoint = os.getenv("AZURE_OPENAI_BASE_URL") or os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.embedding_model = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")
        
        if endpoint and api_key:
            self.client = OpenAI(
                base_url=endpoint,
                api_key=api_key
            )
            logger.info("✅ Azure OpenAI client initialized for embeddings")
        else:
            logger.warning("⚠️  Azure OpenAI credentials not found. RAG will use fallback mode.")
    
    def load_documents(self, data_dir: Optional[str] = None) -> None:
        """Load and chunk documents from directory"""
        print(f"🔄 Loading documents...")
        if data_dir is None:
            # Use data directory relative to project root
            # This file is in safety/app/services/, so go up 2 levels to safety/, then to data/
            module_dir = Path(__file__).parent.parent.parent
            data_path = module_dir / "data"
        else:
            data_path = Path(data_dir)
        
        print(f"📁 Data directory: {data_path}")
        
        if not data_path.exists():
            print(f"❌ Data directory not found: {data_path}")
            logger.warning(f"Data directory not found: {data_path}")
            return
        
        # Load all text files
        text_files = list(data_path.glob("*.txt")) + list(data_path.glob("*.md"))
        print(f"📄 Found {len(text_files)} files: {[f.name for f in text_files]}")
        
        for file_path in text_files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    
                # Split content into chunks (by sections)
                chunks = self._chunk_document(content, file_path.name)
                self.documents.extend(chunks)
                logger.info(f"Loaded {len(chunks)} chunks from {file_path.name}")
                
            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")
        
        logger.info(f"Total documents loaded: {len(self.documents)}")
        
        # Create embeddings if client is available
        if self.client and self.documents:
            print(f"📊 Creating embeddings with model: {self.embedding_model}")
            self._create_embeddings()
        elif not self.client:
            print("⚠️  No OpenAI client - embeddings disabled")
        elif not self.documents:
            print("⚠️  No documents loaded - skipping embeddings")
    
    def _chunk_document(self, content: str, source: str) -> List[Dict[str, Any]]:
        """Split document into semantic chunks"""
        chunks = []
        
        # Split by double newlines (paragraphs/sections)
        sections = content.split('\n\n')
        
        current_chunk = ""
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # If adding this section exceeds chunk size, save current and start new
            if len(current_chunk) + len(section) > 1000 and current_chunk:
                chunks.append({
                    "content": current_chunk.strip(),
                    "source": source,
                    "chunk_id": len(chunks)
                })
                current_chunk = section
            else:
                current_chunk += "\n\n" + section if current_chunk else section
        
        # Add the last chunk
        if current_chunk:
            chunks.append({
                "content": current_chunk.strip(),
                "source": source,
                "chunk_id": len(chunks)
            })
        
        return chunks
    
    def _create_embeddings(self) -> None:
        """Create embeddings for all documents"""
        if not self.client:
            print("⚠️  No client available for embeddings")
            return
        
        print(f"🔄 Creating embeddings for {len(self.documents)} documents...")
        embeddings_list = []
        failed_count = 0
        
        for doc in self.documents:
            try:
                response = self.client.embeddings.create(
                    model=self.embedding_model,
                    input=doc["content"]
                )
                embedding = response.data[0].embedding
                embeddings_list.append(embedding)
                
            except Exception as e:
                failed_count += 1
                if failed_count <= 2:  # Only log first 2 errors to avoid spam
                    logger.warning(f"Embedding creation failed: {e}")
                # Don't add zero vectors, just skip
                continue
        
        if embeddings_list and failed_count < len(self.documents):
            self.embeddings = np.array(embeddings_list)
            print(f"✅ Created {len(embeddings_list)} embeddings successfully!")
            if failed_count > 0:
                logger.warning(f"⚠️  {failed_count} embeddings failed, those documents will use fallback")
        else:
            print(f"❌ Embedding model '{self.embedding_model}' not available. Using fallback mode")
            self.embeddings = None
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Retrieve most relevant documents using semantic search"""
        if not self.client or self.embeddings is None:
            # Fallback: return first few documents
            return self.documents[:top_k]
        
        try:
            # Create query embedding
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=query
            )
            query_embedding = np.array(response.data[0].embedding)
            
            # Calculate cosine similarity
            similarities = self._cosine_similarity(query_embedding, self.embeddings)
            
            # Get top-k indices
            top_indices = np.argsort(similarities)[-top_k:][::-1]
            
            # Return top documents with scores
            results = []
            for idx in top_indices:
                results.append({
                    **self.documents[idx],
                    "score": float(similarities[idx])
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Error during retrieval: {e}")
            return self.documents[:top_k]
    
    @staticmethod
    def _cosine_similarity(query_vec: np.ndarray, doc_vecs: np.ndarray) -> np.ndarray:
        """Calculate cosine similarity between query and document vectors"""
        # Normalize vectors
        query_norm = query_vec / np.linalg.norm(query_vec)
        doc_norms = doc_vecs / np.linalg.norm(doc_vecs, axis=1, keepdims=True)
        
        # Calculate dot product (cosine similarity)
        similarities = np.dot(doc_norms, query_norm)
        
        return similarities
    
    def get_stats(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        return {
            "total_documents": len(self.documents),
            "has_embeddings": self.embeddings is not None,
            "embedding_dimensions": self.embeddings.shape[1] if self.embeddings is not None else 0,
            "status": "ready" if self.client else "fallback_mode"
        }


# Global instance
_kb_instance: Optional[SafetyKnowledgeBase] = None

def get_knowledge_base() -> SafetyKnowledgeBase:
    """Get or create knowledge base singleton"""
    global _kb_instance
    if _kb_instance is None:
        _kb_instance = SafetyKnowledgeBase()
        # Load documents on first access
        try:
            _kb_instance.load_documents()
        except Exception as e:
            logger.error(f"Failed to load documents: {e}")
    return _kb_instance
