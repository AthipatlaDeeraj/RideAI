# Dynamic-Fare Module

This folder contains a self-contained, production-ready dynamic pricing and
explanation engine built with LangChain, FAISS, and external data sources.

## Features

- Uses Azure Maps Route API for real-time traffic delay and multiplier.
- Uses Open-Meteo API for current weather and weather multiplier.
- Applies surge and demand-supply adjustments on top of base fare, distance,
  and time charges.
- Full RAG (Retrieval-Augmented Generation) using FAISS and OpenAI embeddings
  over local policy documents.
- LangChain LCEL chain to generate grounded, user-friendly fare explanations.
- Operates independently without touching booking, WebSocket, or existing
  pricing calculators.

## Environment Variables

- `AZURE_MAPS_KEY` – Azure Maps subscription key.
- `OPENAI_API_KEY` – OpenAI API key for embeddings and LLM.
- Optional: `OPENAI_MODEL`, `OPENAI_EMBEDDINGS_MODEL`, `OPENAI_TEMPERATURE`.

### LangSmith / LangChain Tracing (Optional)

To see traces and reports in LangSmith, add these to your `.env`:

- `LANGSMITH_API_KEY=...`  (use your key, for example the one you shared)
- `LANGSMITH_PROJECT=dynamic-fare` (or any project name you like)

The module will automatically enable LangChain v2 tracing with LangSmith
for all LLM and RAG calls when `LANGSMITH_API_KEY` is set.

## Ingestion

Rebuild the local FAISS policy index after updating files in `policies/`:

```bash
python Dynamic-Fare/ingest.py
```

## Main Entry

Use the async entrypoint from Python code:

```python
from Dynamic-Fare import generate_fare_explanation

result = await generate_fare_explanation(pricing_json)
```

This returns the adjusted price, explanation text, traffic and weather info,
and the list of policy files consulted.
