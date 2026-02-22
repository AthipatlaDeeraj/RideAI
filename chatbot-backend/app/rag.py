"""
Simple RAG without embeddings - loads documents and provides them as context
"""
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path
from app.config import settings

logger = logging.getLogger(__name__)


class SimpleRAGSystem:
    def __init__(self):
        self.documents = []
        self.data_dir = Path(__file__).parent.parent / "data"
        logger.info("Initialized Simple RAG (no embeddings)")
    
    async def initialize_from_directory(self, directory_path: Optional[str] = None) -> None:
        try:
            doc_path = Path(directory_path) if directory_path else self.data_dir
            if not doc_path.exists():
                logger.warning(f"Data directory not found: {doc_path}")
                return
            
            text_files = list(doc_path.glob("*.txt")) + list(doc_path.glob("*.md"))
            for file_path in text_files:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                        self.documents.append({"content": content, "source": file_path.name})
                        logger.info(f"Loaded: {file_path.name}")
                except Exception as e:
                    logger.error(f"Error loading {file_path}: {e}")
            logger.info(f"Loaded {len(self.documents)} documents")
        except Exception as e:
            logger.error(f"Error initializing: {e}")
            raise
    
    async def retrieve_context(self, query: str, top_k: int = 3) -> str:
        if not self.documents:
            return "No knowledge base available."
        context = []
        for doc in self.documents:
            context.append(f"From {doc['source']}:\n{doc['content'][:2000]}")
        return "\n\n---\n\n".join(context)
    
    async def retrieve_with_scores(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        results = []
        for i, doc in enumerate(self.documents[:top_k]):
            results.append({"content": doc["content"][:500], "score": 1.0, "source": doc["source"]})
        return results
    
    def get_store_stats(self) -> Dict[str, Any]:
        return {"status": "initialized", "document_count": len(self.documents), "mode": "simple"}


_rag_system_instance = None

def get_rag_system() -> SimpleRAGSystem:
    global _rag_system_instance
    if _rag_system_instance is None:
        _rag_system_instance = SimpleRAGSystem()
    return _rag_system_instance
