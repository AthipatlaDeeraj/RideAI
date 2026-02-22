import os
from pathlib import Path
from typing import List, Optional, Union

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings, AzureOpenAIEmbeddings

# Support both package-style imports ("from .utils") and direct script
# execution where relative imports are not available.
try:  # pragma: no cover - environment dependent
    from .utils import ensure_env, logger  # type: ignore
except ImportError:  # Running without package context
    import sys

    BASE_DIR_FALLBACK = Path(__file__).resolve().parent
    if str(BASE_DIR_FALLBACK) not in sys.path:
        sys.path.append(str(BASE_DIR_FALLBACK))

    from utils import ensure_env, logger  # type: ignore


BASE_DIR = Path(__file__).parent
VECTOR_STORE_DIR = BASE_DIR / "faiss_store"


def _get_embeddings() -> Union[OpenAIEmbeddings, AzureOpenAIEmbeddings]:
    """Get embeddings model - supports both Azure OpenAI and regular OpenAI."""
    
    # Check for Azure OpenAI embeddings configuration
    azure_endpoint = os.getenv("AZURE_OPENAI_EMBEDDINGS_ENDPOINT") or os.getenv("AZURE_OPENAI_ENDPOINT")
    if azure_endpoint:
        # Use separate embeddings API key if available, otherwise use the main key
        api_key = os.getenv("AZURE_OPENAI_EMBEDDINGS_API_KEY") or ensure_env("AZURE_OPENAI_API_KEY")
        deployment = os.getenv("AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT", "text-embedding-3-small")
        api_version = os.getenv("AZURE_OPENAI_EMBEDDINGS_API_VERSION") or os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
        logger.info(
            "Using AzureOpenAIEmbeddings deployment=%s endpoint=%s api_version=%s",
            deployment,
            azure_endpoint,
            api_version,
        )
        return AzureOpenAIEmbeddings(
            azure_endpoint=azure_endpoint,
            azure_deployment=deployment,
            api_version=api_version,
            openai_api_key=api_key,
        )
    
    # Fallback to regular OpenAI embeddings
    ensure_env("OPENAI_API_KEY")
    model = os.getenv("OPENAI_EMBEDDINGS_MODEL", "text-embedding-3-small")
    logger.info("Using OpenAIEmbeddings model=%s", model)
    return OpenAIEmbeddings(model=model)


def build_vector_store(documents: List[Document]) -> FAISS:
    """Create a FAISS store from documents and persist it locally."""
    embeddings = _get_embeddings()
    logger.info("Building FAISS vector store with %d documents", len(documents))
    store = FAISS.from_documents(documents, embeddings)

    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
    store.save_local(str(VECTOR_STORE_DIR))
    logger.info("Saved FAISS index to %s", VECTOR_STORE_DIR)
    return store


def load_vector_store() -> Optional[FAISS]:
    """Load FAISS store if it exists; otherwise return None."""
    if not VECTOR_STORE_DIR.exists():
        logger.warning("Vector store not found at %s; run ingest.py to build it.", VECTOR_STORE_DIR)
        return None

    embeddings = _get_embeddings()
    logger.info("Loading FAISS vector store from %s", VECTOR_STORE_DIR)
    # Try with allow_dangerous_deserialization parameter, fall back if not supported
    try:
        return FAISS.load_local(
            str(VECTOR_STORE_DIR), 
            embeddings, 
            allow_dangerous_deserialization=True
        )
    except TypeError:
        # Older version of langchain-community doesn't support this parameter
        logger.warning("allow_dangerous_deserialization parameter not supported, trying without it")
        return FAISS.load_local(str(VECTOR_STORE_DIR), embeddings)
