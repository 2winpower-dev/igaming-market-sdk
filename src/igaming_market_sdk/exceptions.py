"""Custom exceptions for igaming-market-sdk."""

from typing import Any, Optional


class IGamingAPIError(Exception):
    """Raised when the remote API returns an HTTP error or unreachable response."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        payload: Optional[Any] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload


class IGamingValidationError(ValueError):
    """Raised when client input parameters fail local validation."""
