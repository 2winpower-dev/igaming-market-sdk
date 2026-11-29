"""Python SDK for the 2WinPower iGaming Market Compliance & Slot Metadata API."""

from .client import DEFAULT_BASE_URL, IGamingMarketClient
from .exceptions import IGamingAPIError, IGamingValidationError

__all__ = [
    "DEFAULT_BASE_URL",
    "IGamingMarketClient",
    "IGamingAPIError",
    "IGamingValidationError",
    "__version__",
]

__version__ = "1.0.0"
