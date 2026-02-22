"""LangSmith / LangChain tracing configuration for Dynamic-Fare.

This module enables LangSmith observability when a LangSmith / LangChain
API key is present in the environment. It is safe to import multiple times.

Expected environment variables (place in your .env):

- LANGSMITH_API_KEY=<your key>
- (optional) LANGSMITH_PROJECT or LANGCHAIN_PROJECT

We also set the newer LangChain v2 tracing variables so all LangChain
components used in this package are traced automatically.
"""

from __future__ import annotations

import os

from .utils import logger


_LANGSMITH_ENABLED_FLAG = "__DYNAMIC_FARE_LANGSMITH_ENABLED__"


def enable_langsmith_if_configured() -> None:
  """Enable LangSmith / LangChain tracing if an API key is configured.

  This function is idempotent and can be called safely from helpers
  such as LLM configuration.
  """

  # Avoid re-configuring on repeated imports / calls
  if os.environ.get(_LANGSMITH_ENABLED_FLAG) == "1":
    return

  # Prefer LANGSMITH_API_KEY, but also accept LANGCHAIN_API_KEY
  key = os.getenv("LANGSMITH_API_KEY") or os.getenv("LANGCHAIN_API_KEY")
  if not key:
    logger.info("LangSmith tracing is NOT enabled (no LANGSMITH_API_KEY set)")
    return

  # Mark as configured for this process
  os.environ[_LANGSMITH_ENABLED_FLAG] = "1"

  # New v2 tracing env vars
  os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
  os.environ.setdefault("LANGCHAIN_ENDPOINT", os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com"))

  # Keep both LangSmith / LangChain key variants for compatibility
  os.environ.setdefault("LANGCHAIN_API_KEY", key)
  os.environ.setdefault("LANGSMITH_API_KEY", key)

  # Project name (shows up as "project" in LangSmith UI)
  project = (
    os.getenv("LANGSMITH_PROJECT")
    or os.getenv("LANGCHAIN_PROJECT")
    or "dynamic-fare"
  )
  os.environ.setdefault("LANGCHAIN_PROJECT", project)

  logger.info(
    "LangSmith tracing ENABLED for project '%s' via LANGSMITH_API_KEY.",
    project,
  )
