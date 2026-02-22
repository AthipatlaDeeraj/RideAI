import json
import logging
import os
from typing import Any, Dict


LOGGER_NAME = "dynamic_fare"


def get_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [dynamic-fare] %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


logger = get_logger()


_DEFAULT_AZURE_MAPS_KEY = os.getenv(
    "DYNAMIC_FARE_FALLBACK_AZURE_MAPS_KEY",
    "8l3Fw5jy4lQOuoPsUUpYfrc5KqwICTUw3SKu2hDFzM2ImJIabvUnJQQJ99CBACYeBjF6x6J2AAAgAZMP4YDf",
)


def ensure_env(name: str) -> str:
    """Return env var or raise a clear error.

    A baked-in fallback is provided for AZURE_MAPS_KEY so the demo can
    run out-of-the-box while still allowing environments to override it.
    """

    value = os.getenv(name)

    if not value and name == "AZURE_MAPS_KEY":
        value = _DEFAULT_AZURE_MAPS_KEY

    if not value:
        raise RuntimeError(f"Environment variable {name} is required for Dynamic-Fare module")

    return value


def to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def pretty_json(data: Dict[str, Any]) -> str:
    return json.dumps(data, indent=2, sort_keys=True, default=str)
