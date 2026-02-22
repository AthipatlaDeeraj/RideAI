from typing import Any, Dict, List

from langchain_core.documents import Document

from .chains import run_explanation_chain
from .pricing_engine import compute_dynamic_price
from .retriever import retrieve_policy_chunks
from .utils import logger, pretty_json


FALLBACK_EXPLANATION = "Detailed explanation currently unavailable due to AI service issue."


def _build_retriever_query(pricing_json: Dict[str, Any], dynamic_result: Dict[str, Any]) -> str:
    city = pricing_json.get("city") or ""
    ride_type = pricing_json.get("ride_type") or ""
    surge = dynamic_result.get("effective_surge") or dynamic_result.get("surge_multiplier")
    traffic_mult = dynamic_result.get("traffic_multiplier")
    weather_mult = dynamic_result.get("weather_multiplier")

    return (
        f"city={city} ride_type={ride_type} surge={surge} "
        f"traffic_multiplier={traffic_mult} weather_multiplier={weather_mult}"
    )


def _format_policy_context(docs: List[Document]) -> str:
    parts = []
    for doc in docs:
        source = doc.metadata.get("source") or "policy.txt"
        parts.append(f"[Source: {source}]\n{doc.page_content}")
    return "\n\n---\n\n".join(parts)


async def generate_fare_explanation(pricing_json: Dict[str, Any], use_rag: bool = True) -> Dict[str, Any]:
    """Main entrypoint: compute dynamic price + explanation with optional RAG.

    Returns dict with keys:
        - adjusted_price: float
        - explanation: str
        - traffic_info: dict
        - weather_info: dict
        - retrieved_policies: list[str]
    """

    logger.info(
        "Starting dynamic fare explanation pipeline (city=%s, ride_type=%s)",
        pricing_json.get("city"),
        pricing_json.get("ride_type"),
    )
    logger.debug("Pricing JSON input:\n%s", pretty_json(pricing_json))

    dynamic_result = await compute_dynamic_price(pricing_json)
    logger.debug("Dynamic pricing result:\n%s", pretty_json(dynamic_result))

    # Build RAG query and fetch relevant policy chunks
    docs: List[Document] = []
    if use_rag:
        query = _build_retriever_query(pricing_json, dynamic_result)
        logger.debug("Policy retriever query: %s", query)
        try:
            docs = await retrieve_policy_chunks(query, k=3, active=True)
            logger.info("Retrieved %d policy chunks for explanation", len(docs))
        except Exception as exc:  # pragma: no cover - safety net
            logger.exception("Policy retrieval failed")
            raise RuntimeError("Policy retrieval failed") from exc

    policy_context = _format_policy_context(docs) if docs else ""
    if policy_context:
        logger.debug("Policy context supplied to LLM:\n%s", policy_context)

    # Generate natural-language explanation
    try:
        explanation = await run_explanation_chain(pricing_json, dynamic_result, policy_context)
    except Exception as exc:  # pragma: no cover - log but continue with fallback message
        logger.exception("Explanation generation failed")
        explanation = FALLBACK_EXPLANATION

    traffic_info = {
        "traffic_multiplier": float(dynamic_result.get("traffic_multiplier", 1.0)),
        "traffic_delay_seconds": dynamic_result.get("traffic_delay_seconds"),
        "traffic_cost_component": float(dynamic_result.get("traffic_cost_component", 0.0)),
    }

    weather_info = {
        "weather_multiplier": float(dynamic_result.get("weather_multiplier", 1.0)),
        "weather_summary": dynamic_result.get("weather_summary"),
    }

    result: Dict[str, Any] = {
        "adjusted_price": float(dynamic_result.get("adjusted_price", 0.0)),
        "explanation": explanation,
        "traffic_info": traffic_info,
        "weather_info": weather_info,
        "retrieved_policies": [doc.metadata.get("source") for doc in docs],
        "pricing_breakdown": dynamic_result,
    }

    logger.info("Dynamic fare explanation pipeline completed successfully")
    return result
