"""Azure Maps traffic + route context helpers."""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

import httpx

from .utils import ensure_env, logger, to_float


AZURE_ROUTE_URL = "https://atlas.microsoft.com/route/directions/json"


def _extract_coordinates(pricing_json: Dict[str, Any]) -> Tuple[Optional[float], Optional[float], Optional[float], Optional[float]]:
    """Extract pickup/drop coordinates from common field names."""

    def _from_location(location: Any) -> Tuple[Optional[float], Optional[float]]:
        if isinstance(location, dict):
            lat = to_float(location.get("latitude") or location.get("lat"))
            lng = to_float(location.get("longitude") or location.get("lng"))
            if lat is not None and lng is not None:
                return lat, lng
        return None, None

    pickup_lat = (
        to_float(pricing_json.get("pickup_lat"))
        or to_float(pricing_json.get("source_lat"))
        or to_float(pricing_json.get("origin_lat"))
    )
    pickup_lng = (
        to_float(pricing_json.get("pickup_lng"))
        or to_float(pricing_json.get("source_lng"))
        or to_float(pricing_json.get("origin_lng"))
    )
    drop_lat = (
        to_float(pricing_json.get("drop_lat"))
        or to_float(pricing_json.get("dest_lat"))
        or to_float(pricing_json.get("destination_lat"))
    )
    drop_lng = (
        to_float(pricing_json.get("drop_lng"))
        or to_float(pricing_json.get("dest_lng"))
        or to_float(pricing_json.get("destination_lng"))
    )

    if (pickup_lat is None or pickup_lng is None) and isinstance(pricing_json.get("pickup_location"), dict):
        pickup_lat, pickup_lng = _from_location(pricing_json["pickup_location"])

    if (drop_lat is None or drop_lng is None) and isinstance(pricing_json.get("dropoff_location"), dict):
        drop_lat, drop_lng = _from_location(pricing_json["dropoff_location"])

    return pickup_lat, pickup_lng, drop_lat, drop_lng


def _classify_congestion(delay_seconds: float) -> str:
    if delay_seconds > 300:
        return "heavy"
    if delay_seconds > 0:
        return "moderate"
    return "light"


def _extract_midpoint(route: Dict[str, Any]) -> Optional[Dict[str, float]]:
    legs = route.get("legs") or []
    if not legs:
        return None
    points = legs[0].get("points") or []
    if not points:
        return None
    mid_idx = len(points) // 2
    candidate = points[mid_idx]
    lat = to_float(candidate.get("latitude"))
    lng = to_float(candidate.get("longitude"))
    if lat is None or lng is None:
        return None
    return {"latitude": lat, "longitude": lng}


async def fetch_route_context(
    pricing_json: Dict[str, Any],
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Return Azure Maps route metrics for downstream pricing.

    Raises:
        ValueError: when coordinates are missing.
        RuntimeError: when Azure Maps cannot return usable data.
    """

    pickup_lat, pickup_lng, drop_lat, drop_lng = _extract_coordinates(pricing_json)
    if not all([pickup_lat, pickup_lng, drop_lat, drop_lng]):
        raise ValueError("pickup and drop coordinates are required for traffic scoring")

    subscription_key = ensure_env("AZURE_MAPS_KEY")

    params = {
        "api-version": "1.0",
        "subscription-key": subscription_key,
        "traffic": "true",
        "travelMode": "car",
        "computeTravelTimeFor": "all",
        "routeType": "fastest",
        "query": f"{pickup_lat},{pickup_lng}:{drop_lat},{drop_lng}",
    }

    close_client = False
    if client is None:
        client = httpx.AsyncClient(timeout=15.0)
        close_client = True

    logger.info("Calling Azure Maps Route API for %.5f,%.5f -> %.5f,%.5f", pickup_lat, pickup_lng, drop_lat, drop_lng)

    try:
        resp = await client.get(AZURE_ROUTE_URL, params=params)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        if close_client:
            await client.aclose()
        logger.error("Azure Maps route request failed: %s", exc)
        raise RuntimeError(f"Azure Maps route request failed: {exc}") from exc

    payload = resp.json()
    logger.info("Azure Maps raw route response: %s", payload)

    try:
        routes = payload["routes"]
    except KeyError as exc:
        raise RuntimeError("Azure Maps response missing 'routes'") from exc

    if not routes:
        raise RuntimeError("Azure Maps returned no routes")

    route = routes[0]
    summary = route.get("summary") or {}
    distance_m = to_float(summary.get("lengthInMeters"))
    travel_time_sec = to_float(summary.get("travelTimeInSeconds"))
    delay_sec = to_float(summary.get("trafficDelayInSeconds"), default=0.0)

    if distance_m is None or travel_time_sec is None:
        raise RuntimeError("Azure Maps summary missing distance or travel time")

    distance_km = distance_m / 1000.0
    duration_minutes = travel_time_sec / 60.0
    delay_minutes = delay_sec / 60.0
    congestion_level = _classify_congestion(delay_sec)

    context = {
        "has_live_data": True,
        "distance_km": distance_km,
        "travel_time_seconds": travel_time_sec,
        "duration_minutes": duration_minutes,
        "traffic_delay_seconds": delay_sec,
        "traffic_delay_minutes": delay_minutes,
        "congestion_level": congestion_level,
        "summary": summary,
        "midpoint": _extract_midpoint(route),
    }

    logger.info(
        "Parsed Azure route distance=%.2fkm duration=%.2fmin delay=%.2fmin congestion=%s",
        distance_km,
        duration_minutes,
        delay_minutes,
        congestion_level,
    )

    if close_client:
        await client.aclose()

    return context
