"""Unit tests for IGamingMarketClient using offline httpx.MockTransport."""

import json

import httpx
import pytest

from igaming_market_sdk import (
    IGamingAPIError,
    IGamingMarketClient,
    IGamingValidationError,
)
from igaming_market_sdk.cli import build_parser


def make_mock_client(handler):
    transport = httpx.MockTransport(handler)
    return IGamingMarketClient(transport=transport)


def test_get_geo_normalizes_country_code():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/v1/geo"
        assert request.url.params["country"] == "BR"
        return httpx.Response(
            200,
            json={
                "country_code": "BR",
                "country_name": "Brazil",
                "regulation": {"status": "Regulated", "tax_ggr_percent": 12.0},
            },
        )

    with make_mock_client(handler) as client:
        data = client.get_geo(" br ")
        assert data["country_code"] == "BR"
        assert data["regulation"]["tax_ggr_percent"] == 12.0


def test_get_geo_rejects_invalid_country_code():
    with make_mock_client(lambda r: httpx.Response(200, json={})) as client:
        with pytest.raises(IGamingValidationError):
            client.get_geo("BRA")
        with pytest.raises(IGamingValidationError):
            client.get_geo("12")


def test_list_markets_and_providers():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/markets":
            return httpx.Response(200, json={"total": 40, "items": [{"country_code": "BR"}]})
        if request.url.path == "/v1/providers":
            return httpx.Response(
                200, json={"total": 15, "items": [{"provider_id": "pragmatic-play"}]}
            )
        return httpx.Response(404, json={"detail": "Not Found"})

    with make_mock_client(handler) as client:
        markets = client.list_markets()
        providers = client.list_providers()
        assert markets["total"] == 40
        assert providers["total"] == 15


def test_search_games():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/games/search"
        assert request.url.params["q"] == "sweet"
        return httpx.Response(
            200,
            json={
                "query": "sweet",
                "total_results": 2,
                "items": [{"game_id": "pragmatic-sweet-bonanza", "title": "Sweet Bonanza"}],
            },
        )

    with make_mock_client(handler) as client:
        res = client.search_games(" sweet ")
        assert res["total_results"] == 2
        assert res["items"][0]["title"] == "Sweet Bonanza"


def test_calculate_wagering_payload_and_response():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/v1/calculate/wagering"
        body = json.loads(request.content.decode("utf-8"))
        assert body == {
            "deposit_amount": 100.0,
            "bonus_amount": 100.0,
            "wagering_multiplier": 35.0,
            "slot_rtp_percent": 96.2,
        }
        return httpx.Response(200, json={"total_turnover": 3500.0, "expected_value": -33.0})

    with make_mock_client(handler) as client:
        res = client.calculate_wagering(100, 100, 35, 96.2)
        assert res["total_turnover"] == 3500.0


def test_calculate_wagering_validation():
    with make_mock_client(lambda r: httpx.Response(200, json={})) as client:
        with pytest.raises(IGamingValidationError):
            client.calculate_wagering(-10, 100, 35, 96.0)
        with pytest.raises(IGamingValidationError):
            client.calculate_wagering(100, 100, 0, 96.0)
        with pytest.raises(IGamingValidationError):
            client.calculate_wagering(100, 100, 35, 105.0)


def test_http_error_raises_api_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"detail": "Country not found"})

    with make_mock_client(handler) as client:
        with pytest.raises(IGamingAPIError) as exc_info:
            client.get_geo("ZZ")
        assert exc_info.value.status_code == 404
        assert exc_info.value.payload == {"detail": "Country not found"}


def test_non_https_base_url_rejected():
    with pytest.raises(IGamingValidationError):
        IGamingMarketClient(base_url="http://example.com")


def test_cli_parser_commands():
    parser = build_parser()
    args = parser.parse_args(["geo", "BR"])
    assert args.command == "geo"
    assert args.country == "BR"

    w_args = parser.parse_args(
        ["wagering", "--deposit", "100", "--bonus", "50", "--multiplier", "30", "--rtp", "96.5"]
    )
    assert w_args.command == "wagering"
    assert w_args.deposit == 100.0
    assert w_args.rtp == 96.5
