"""HTTP client for the 2WinPower public B2B iGaming Market API."""

from typing import Any, Dict, Optional

import httpx

from .exceptions import IGamingAPIError, IGamingValidationError

DEFAULT_BASE_URL = "https://api.2wpower.com"
DEFAULT_TIMEOUT = 15.0


class IGamingMarketClient:
    """Synchronous client for querying https://api.2wpower.com endpoints."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        cleaned = base_url.strip().rstrip("/")
        if not cleaned.startswith(("https://", "http://localhost", "http://127.0.0.1")):
            raise IGamingValidationError(
                "base_url must use https:// (http:// is only allowed for localhost)."
            )
        if timeout <= 0:
            raise IGamingValidationError("timeout must be a positive number.")

        self.base_url = cleaned
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            transport=transport,
            headers={
                "Accept": "application/json",
                "User-Agent": "igaming-market-sdk/1.0.0 (+https://2wpower.com)",
            },
        )

    def __enter__(self) -> "IGamingMarketClient":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._client.close()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
    ) -> Any:
        try:
            response = self._client.request(
                method=method,
                url=path,
                params=params,
                json=json_body,
            )
        except httpx.HTTPError as exc:
            raise IGamingAPIError(f"Network error while calling {path}: {exc}") from exc

        if response.status_code >= 400:
            payload: Any
            try:
                payload = response.json()
            except ValueError:
                payload = response.text
            raise IGamingAPIError(
                message=f"API request failed with HTTP {response.status_code} on {path}",
                status_code=response.status_code,
                payload=payload,
            )

        try:
            return response.json()
        except ValueError as exc:
            raise IGamingAPIError(
                message=f"Invalid JSON returned by {path}",
                status_code=response.status_code,
                payload=response.text,
            ) from exc

    def list_markets(self) -> Any:
        """Return the list of supported global iGaming market profiles."""
        return self._request("GET", "/v1/markets")

    def get_geo(self, country_code: str) -> Dict[str, Any]:
        """Return regulatory compliance, tax, and payment rail data for an ISO-2 country code."""
        code = country_code.strip().upper()
        if len(code) != 2 or not code.isalpha():
            raise IGamingValidationError(
                "country_code must be a 2-letter ISO-3166-1 alpha-2 code (e.g. 'BR', 'DE')."
            )
        return self._request("GET", "/v1/geo", params={"country": code})

    def list_providers(self) -> Any:
        """Return the directory of supported game studios and provider metadata."""
        return self._request("GET", "/v1/providers")

    def search_games(self, query: str = "") -> Dict[str, Any]:
        """Search slot and game metadata by title, studio, or category."""
        return self._request("GET", "/v1/games/search", params={"q": query.strip()})

    def calculate_wagering(
        self,
        deposit_amount: float,
        bonus_amount: float,
        wagering_multiplier: float,
        slot_rtp_percent: float = 96.0,
    ) -> Dict[str, Any]:
        """Calculate total wagering turnover, house edge, theoretical GGR, and expected value."""
        if deposit_amount < 0:
            raise IGamingValidationError("deposit_amount cannot be negative.")
        if bonus_amount < 0:
            raise IGamingValidationError("bonus_amount cannot be negative.")
        if wagering_multiplier <= 0:
            raise IGamingValidationError("wagering_multiplier must be greater than 0.")
        if not (50.0 <= slot_rtp_percent <= 99.99):
            raise IGamingValidationError("slot_rtp_percent must be between 50.0 and 99.99.")

        payload = {
            "deposit_amount": float(deposit_amount),
            "bonus_amount": float(bonus_amount),
            "wagering_multiplier": float(wagering_multiplier),
            "slot_rtp_percent": float(slot_rtp_percent),
        }
        return self._request("POST", "/v1/calculate/wagering", json_body=payload)
