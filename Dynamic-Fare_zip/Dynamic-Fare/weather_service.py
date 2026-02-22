"""Azure Weather integration for Dynamic-Fare."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

import httpx

from .utils import ensure_env, logger, to_float


AZURE_WEATHER_URL = "https://atlas.microsoft.com/weather/currentConditions/json"


def _get_weather_subscription() -> str:
    key = os.getenv("AZURE_WEATHER_KEY")
    if key:
        return key
    return ensure_env("AZURE_MAPS_KEY")


def _build_summary(condition: Optional[str], precip: Optional[float], severity_label: str) -> str:
    parts = []
    if condition:
        parts.append(condition)
    parts.append(f"severity={severity_label}")
    if precip is not None:
        parts.append(f"precip {int(round(precip))}%")
    return ", ".join(parts)


def _classify_severity(precip_prob: Optional[float]) -> str:
    if precip_prob is None:
        return "clear"
    if precip_prob > 50:
        return "heavy"
    if precip_prob > 20:
        return "moderate"
    return "clear"


async def fetch_weather_context(
    *,
    latitude: Optional[float],
    longitude: Optional[float],
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Return Azure Weather context around the provided coordinate."""

    if latitude is None or longitude is None:
        raise ValueError("latitude and longitude are required for weather lookup")

    subscription_key = _get_weather_subscription()

    params = {
        "api-version": "1.1",
        "subscription-key": subscription_key,
        "query": f"{latitude},{longitude}",
        "details": "true",
    }

    close_client = False
    if client is None:
        client = httpx.AsyncClient(timeout=10.0)
        close_client = True

    try:
        logger.info("Calling Azure Weather API for %.4f, %.4f", latitude, longitude)
        resp = await client.get(AZURE_WEATHER_URL, params=params)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        if close_client:
            await client.aclose()
        logger.error("Azure Weather request failed: %s", exc)
        raise RuntimeError(f"Azure Weather request failed: {exc}") from exc

    payload = resp.json()
    logger.info("Azure Weather raw response: %s", payload)

    results = payload.get("results")
    if not results:
        raise RuntimeError("Azure Weather returned no observations")

    observation = results[0]
    condition = observation.get("phrase") or observation.get("shortPhrase") or "Unknown"
    precip_prob = to_float(observation.get("precipitationProbability"))
    severity_label = _classify_severity(precip_prob)
    temp_data = observation.get("temperature") or {}
    temperature_c = to_float(temp_data.get("value")) if isinstance(temp_data, dict) else None
    wind = observation.get("wind")
    wind_speed = None
    if isinstance(wind, dict):
        speed_obj = wind.get("speed") or {}
        wind_speed = to_float(speed_obj.get("value"))

    context = {
        "has_live_data": True,
        "condition": condition,
        "precipitation_probability": precip_prob,
        "severity_label": severity_label,
        "temperature_c": temperature_c,
        "wind_speed_kph": wind_speed,
        "is_precipitating": bool(observation.get("hasPrecipitation")),
        "raw_observation": observation,
        "summary": _build_summary(condition, precip_prob, severity_label),
    }

    logger.info(
        "Parsed Azure weather condition=%s precip=%s%% severity=%s temp=%sC",
        condition,
        precip_prob,
        severity_label,
        temperature_c,
    )

    if close_client:
        await client.aclose()

    return context
