from langchain_core.prompts import ChatPromptTemplate


SYSTEM_PROMPT = """You are a pricing assistant explaining ride fares.

You must be transparent, precise, and user-friendly.
You are not allowed to invent or guess numeric values.

You receive:
- pricing_json: the original base pricing input
- dynamic_result: the computed multipliers and adjusted price
- policy_context: relevant policy excerpts

Use ONLY these sources for any numbers you mention.
If a number is not present, refer to it qualitatively only.

Explain:
- base fare
- distance cost
- time cost
- surge impact (and any demand-supply effect)
- traffic impact (including traffic delay in minutes)
- weather impact

Also mention:
- overall multiplier effect
- how traffic and weather affected the final price
- any important policy guidance that shaped the outcome

Keep the tone clear and non-technical. Avoid internal system jargon.
"""


def get_pricing_prompt_template() -> ChatPromptTemplate:
    """Prompt template for dynamic fare explanation using LCEL."""
    return ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            (
                "human",
                """Here is the pricing input as JSON:

<pricing_json>
{pricing_json}
</pricing_json>

Here is the computed dynamic pricing result as JSON:

<dynamic_result>
{dynamic_result}
</dynamic_result>

Here are relevant policy excerpts that you MUST follow:

<policy_context>
{policy_context}
</policy_context>

Now write a concise explanation for the rider that:
- breaks down base, distance, and time components,
- clearly states how surge (and demand-supply) influenced the fare,
- quantifies traffic impact using the provided delay and traffic multiplier,
- describes weather impact using the provided weather summary and multiplier,
- mentions any caps or fairness rules if present in the policy context,
- never invents any numbers that are not in the JSON blocks.

Use paragraphs and short bullet points where helpful.
Do NOT include raw JSON in the final answer; explain in plain language.
""",
            ),
        ]
    )
