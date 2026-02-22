import asyncio
from typing import List, Optional

from langchain_core.documents import Document

from .utils import logger
from .vector_store import load_vector_store


def get_policy_retriever(active: bool = True):
    if not active:
        logger.info("Policy retriever disabled by configuration")
        return None

    store = load_vector_store()
    if store is None:
        return None

    return store.as_retriever(search_type="similarity", search_kwargs={"k": 3})


async def retrieve_policy_chunks(query: str, k: int = 3, active: bool = True) -> List[Document]:
    """Return top-k relevant policy chunks using FAISS retriever.

    This is async-friendly: the underlying call is synchronous but executed
    in a thread so it does not block the event loop.
    """
    retriever = get_policy_retriever(active=active)
    if retriever is None:
        return []

    def _retrieve() -> List[Document]:
        # Use the LCEL-style retriever interface; this is the
        # recommended path in recent LangChain versions and keeps
        # type-checkers happy.
        return retriever.invoke(query)[:k]

    docs: List[Document] = await asyncio.to_thread(_retrieve)
    logger.info("Retrieved %d policy chunks for query", len(docs))
    return docs
