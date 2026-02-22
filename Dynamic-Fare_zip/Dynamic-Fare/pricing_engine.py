"""Policy-aware pricing engine using Azure Maps + Weather data."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from .traffic_service import fetch_route_context
from .weather_service import fetch_weather_context
from .utils import logger, to_float


@dataclass(frozen=True)
class VehiclePricing:
    base_fare: float
    per_km_rate: float
    per_minute_rate: float


VEHICLE_PRICING = {
    "bike": VehiclePricing(base_fare=20.0, per_km_rate=8.0, per_minute_rate=1.0),
    "auto": VehiclePricing(base_fare=30.0, per_km_rate=10.0, per_minute_rate=1.2),
    "car": VehiclePricing(base_fare=50.0, per_km_rate=12.0, per_minute_rate=2.0),
    "premium": VehiclePricing(base_fare=80.0, per_km_rate=18.0, per_minute_rate=3.0),
}

def _vehicle_config(vehicle_type: str) -> VehiclePricing:
    return VEHICLE_PRICING.get(vehicle_type, VEHICLE_PRICING["car"])


def _traffic_multiplier(delay_minutes: Optional[float]) -> float:
    if delay_minutes is None:
        return 1.0
    if delay_minutes > 15:
        return 1.5
    if delay_minutes >= 5:
        return 1.2
    return 1.0


def _weather_multiplier(precip_prob: Optional[float]) -> float:
    if precip_prob is None:
        return 1.0
    if precip_prob > 60:
        return 1.3
    if precip_prob > 30:
        return 1.1
    return 1.0


def _resolve_midpoint(route_ctx: Dict[str, Any], pricing_json: Dict[str, Any]) -> Dict[str, float]:
    midpoint = route_ctx.get("midpoint")
    if isinstance(midpoint, dict) and midpoint.get("latitude") and midpoint.get("longitude"):
        return midpoint
    return {
        "latitude": to_float(pricing_json.get("pickup_lat")) or to_float(pricing_json.get("source_lat")),
        "longitude": to_float(pricing_json.get("pickup_lng")) or to_float(pricing_json.get("source_lng")),
    }


async def compute_dynamic_price(pricing_json: Dict[str, Any]) -> Dict[str, Any]:
    """Compute policy-aware dynamic price using live Azure data."""

    logger.info("Starting Azure-assisted dynamic pricing computation")
    route_ctx = await fetch_route_context(pricing_json)
    logger.debug("Route context from Azure: %s", route_ctx)

    midpoint = _resolve_midpoint(route_ctx, pricing_json)
    weather_ctx = await fetch_weather_context(
        latitude=midpoint.get("latitude"),
        longitude=midpoint.get("longitude"),
    )
    logger.debug("Weather context from Azure: %s", weather_ctx)

    vehicle_type = pricing_json.get("vehicle_type") or pricing_json.get("ride_type") or "car"
    config = _vehicle_config(vehicle_type)

    distance_km = to_float(route_ctx.get("distance_km"), default=0.0)
    if distance_km <= 0:
        raise ValueError("Azure route context did not include a positive distance. Cannot price ride.")

    travel_time_seconds = to_float(route_ctx.get("travel_time_seconds"), default=0.0)
    duration_minutes = to_float(route_ctx.get("duration_minutes"), default=0.0)
    if duration_minutes <= 0 and travel_time_seconds:
        duration_minutes = travel_time_seconds / 60.0

    base_fare = config.base_fare
    distance_charge = distance_km * config.per_km_rate
    time_charge = duration_minutes * config.per_minute_rate
    subtotal = base_fare + distance_charge + time_charge

    congestion_level = (route_ctx.get("congestion_level") or "moderate").lower()
    precip_raw = weather_ctx.get("precipitation_probability")
    precip_prob = to_float(precip_raw) if precip_raw is not None else None

    traffic_delay_seconds = route_ctx.get("traffic_delay_seconds")
    delay_minutes = (
        (traffic_delay_seconds or 0.0) / 60.0 if traffic_delay_seconds is not None else route_ctx.get("traffic_delay_minutes")
    )
    if delay_minutes is None:
        delay_minutes = 0.0

    traffic_multiplier = _traffic_multiplier(delay_minutes)
    weather_multiplier = _weather_multiplier(precip_prob)

    final_fare = subtotal * traffic_multiplier * weather_multiplier

    logger.info(
        "Azure pricing breakdown vehicle=%s distance=%.2fkm duration=%.2fmin subtotal=%.2f traffic_delay=%.2fmin traffic_mult=%.2f weather_precip=%s weather_mult=%.2f final=%.2f",
        vehicle_type,
        distance_km,
        duration_minutes,
        subtotal,
        delay_minutes,
        traffic_multiplier,
        precip_prob,
        weather_multiplier,
        final_fare,
    )

    traffic_cost_component = final_fare - (subtotal * weather_multiplier)
    weather_cost_component = final_fare - (subtotal * traffic_multiplier)

    return {
        "vehicle_type": vehicle_type,
        "base_fare": round(base_fare, 2),
        "distance_km": round(distance_km, 2),
        "distance_charge": round(distance_charge, 2),
        "duration_minutes": round(duration_minutes, 2),
        "time_charge": round(time_charge, 2),
        "traffic_delay_minutes": round(delay_minutes, 2),
        "congestion_level": congestion_level,
        "weather_condition": weather_ctx.get("condition"),
        "weather_summary": weather_ctx.get("summary"),
        "multipliers": {
            "traffic": round(traffic_multiplier, 3),
            "weather": round(weather_multiplier, 3),
            "demand": None,
        },
        "subtotal": round(subtotal, 2),
        "final_fare": round(final_fare, 2),
        "adjusted_price": round(final_fare, 2),
        "traffic_multiplier": traffic_multiplier,
        "weather_multiplier": weather_multiplier,
        "demand_multiplier": None,
        "traffic_cost_component": round(max(0.0, traffic_cost_component), 2),
        "weather_cost_component": round(max(0.0, weather_cost_component), 2),
        "traffic_delay_seconds": route_ctx.get("traffic_delay_seconds"),
        "route_context": route_ctx,
        "weather_context": weather_ctx,
    }
