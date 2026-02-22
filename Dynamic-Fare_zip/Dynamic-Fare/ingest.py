"""Ingest policy documents into a local FAISS vector store.

Run as a script to (re)build embeddings:

    python Dynamic-Fare/ingest.py
"""

import os
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
        print(f"✓ Loaded environment from {env_file}")
    else:
        # Try parent directory
        env_file = Path(__file__).parent.parent / ".env"
        if env_file.exists():
            load_dotenv(env_file)
            print(f"✓ Loaded environment from {env_file}")
except ImportError:
    print("⚠ python-dotenv not installed, using system environment variables")

# Support both package-style and direct script execution. When run as
# `python Dynamic-Fare/ingest.py`, relative imports (`.utils`,
# `.vector_store`) do not work because there is no package context.
try:  # pragma: no cover - environment dependent
    from .utils import logger  # type: ignore
    from .vector_store import build_vector_store  # type: ignore
except ImportError:  # Running as a standalone script
    import sys

    BASE_DIR = Path(__file__).resolve().parent
    if str(BASE_DIR) not in sys.path:
        sys.path.append(str(BASE_DIR))

    from utils import logger  # type: ignore
    from vector_store import build_vector_store  # type: ignore


BASE_DIR = Path(__file__).parent
POLICIES_DIR = BASE_DIR / "policies"


def load_policy_documents() -> List[Document]:
    docs: List[Document] = []

    if not POLICIES_DIR.exists():
        logger.warning("Policies directory not found at %s", POLICIES_DIR)
        return docs

    for path in POLICIES_DIR.glob("*.txt"):
        text = path.read_text(encoding="utf-8")
        metadata = {"source": path.name, "category": path.stem}
        docs.append(Document(page_content=text, metadata=metadata))

    logger.info("Loaded %d policy documents from %s", len(docs), POLICIES_DIR)
    return docs


def ingest() -> None:
    docs = load_policy_documents()
    if not docs:
        logger.warning("No policy documents to index; aborting ingest.")
        return

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    split_docs = splitter.split_documents(docs)
    logger.info("Split into %d chunks for indexing", len(split_docs))

    build_vector_store(split_docs)


if __name__ == "__main__":
    ingest()
