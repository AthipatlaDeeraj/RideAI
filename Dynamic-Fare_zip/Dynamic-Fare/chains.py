import json
from typing import Any, Dict

from langchain_core.output_parsers import StrOutputParser

from .llm_config import get_llm
from .prompt_template import get_pricing_prompt_template
from .utils import logger


def build_explanation_chain():
    """Build LCEL chain: Prompt -> LLM -> String parser."""
    prompt = get_pricing_prompt_template()
    llm = get_llm()
    parser = StrOutputParser()
    chain = prompt | llm | parser
    return prompt, chain


async def run_explanation_chain(
    pricing_json: Dict[str, Any],
    dynamic_result: Dict[str, Any],
    policy_context: str,
) -> str:
    prompt, chain = build_explanation_chain()

    input_payload = {
        "pricing_json": json.dumps(pricing_json, indent=2, sort_keys=True, default=str),
        "dynamic_result": json.dumps(dynamic_result, indent=2, sort_keys=True, default=str),
        "policy_context": policy_context or "(No policy context available)",
    }

    formatted_prompt = prompt.format_prompt(**input_payload).to_string()
    logger.debug("LLM formatted prompt:\n%s", formatted_prompt)
    logger.debug("LLM input payload keys: %s", list(input_payload.keys()))

    response = await chain.ainvoke(input_payload)
    logger.info("LLM explanation generated (%d chars)", len(response or ""))
    logger.debug("LLM raw output:\n%s", response)
    return response
