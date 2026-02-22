import os

from langchain_openai import ChatOpenAI, AzureChatOpenAI

from .utils import ensure_env, logger
from .langsmith_config import enable_langsmith_if_configured


def get_llm() -> ChatOpenAI:
    """Return a configured ChatOpenAI instance for explanations.

    Relies on OPENAI_API_KEY in the environment.
    """
    temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))

    # Enable LangSmith / LangChain tracing if a key is configured.
    enable_langsmith_if_configured()

    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    if azure_endpoint:
        ensure_env("AZURE_OPENAI_API_KEY")
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT") or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
        api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
        logger.info(
            "Initialising AzureChatOpenAI deployment=%s endpoint=%s temp=%.2f",
            deployment,
            azure_endpoint,
            temperature,
        )
        return AzureChatOpenAI(
            azure_endpoint=sazure_endpoint,
            azure_deployment=deployment,
            api_version=api_version,
            temperature=temperature,
        )

    # Fallback to public OpenAI endpoint when Azure config is absent.
    ensure_env("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    logger.info("Initialising ChatOpenAI model=%s temp=%.2f for Dynamic-Fare", model, temperature)
    return ChatOpenAI(model=model, temperature=temperature)
