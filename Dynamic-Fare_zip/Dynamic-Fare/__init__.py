"""Dynamic-Fare: independent dynamic pricing + explanation module.

This package is intentionally self-contained. It does not modify or depend on
application booking, WebSocket, or existing fare calculation logic.

Public entrypoint:
    - generate_fare_explanation(pricing_json: dict) -> dict
"""

from typing import Any, Dict
import importlib


async def generate_fare_explanation(pricing_json: Dict[str, Any], use_rag: bool = True) -> Dict[str, Any]:
    """Lazy wrapper that imports and delegates to fare_explainer.

    We avoid traditional relative imports at module import time so that this
    package can be loaded via a dynamic name (e.g. "dynamic_fare_internal")
    without requiring installation. The real implementation lives in
    ``fare_explainer.generate_fare_explanation``.
    """

    package_name = __name__
    module = importlib.import_module(f"{package_name}.fare_explainer")
    impl = getattr(module, "generate_fare_explanation")
    return await impl(pricing_json, use_rag=use_rag)


__all__ = ["generate_fare_explanation"]
