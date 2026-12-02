# igaming-market-sdk

[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17288/badge)](https://www.bestpractices.dev/projects/17288)

Official lightweight Python SDK and CLI for the public **2WinPower iGaming Market Compliance, Payment Rails, Slot Metadata & Wagering API** (`https://api.2wpower.com`), maintained by [2WinPower](https://2wpower.com).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17288/badge)](https://www.bestpractices.dev/projects/17288)

## Features

- **Keyless Public API:** No API key required; communicates strictly over HTTPS.
- **Global Market & Compliance Profiles (`40+` countries):** Regulatory status, GGR tax benchmarks, legal age limits, and dominant local payment rails (PIX, UPI, Interac, OPay, Bizum, Blik, M-Pesa, etc.).
- **Game & Studio Directory:** Provider licenses, flagship slot metadata, default RTP, volatility tiers, and game mechanics.
- **Bonus Wagering & EV Calculator:** Mathematical computation of required turnover, house edge, theoretical GGR, and expected value.
- **Zero Heavy Dependencies:** Built solely on `httpx` with full offline unit-test coverage and a built-in CLI.

## Installation

```bash
pip install igaming-market-sdk
```

Or install directly from GitHub:

```bash
pip install "git+https://github.com/2winpower-dev/igaming-market-sdk.git"
```

## Quick Start (Python)

```python
from igaming_market_sdk import IGamingMarketClient

with IGamingMarketClient() as client:
    # 1. Fetch compliance & payment profile for Brazil
    brazil = client.get_geo("BR")
    print(brazil["regulation"]["tax_ggr_percent"], brazil["payments"]["top_methods"])

    # 2. Search slot metadata
    slots = client.search_games("sweet")
    print(slots["total_results"], [item["title"] for item in slots["items"]])

    # 3. Calculate wagering turnover and expected value
    ev = client.calculate_wagering(
        deposit_amount=100,
        bonus_amount=100,
        wagering_multiplier=35,
        slot_rtp_percent=96.2,
    )
    print(ev)
```

## CLI Usage

```bash
igaming-market geo BR
igaming-market markets
igaming-market providers
igaming-market search sweet
igaming-market wagering --deposit 100 --bonus 100 --multiplier 35 --rtp 96.2
```

## API Endpoints Covered

| SDK Method | HTTP Endpoint | Description |
| :--- | :--- | :--- |
| `list_markets()` | `GET /v1/markets` | List all supported market profiles |
| `get_geo(country_code)` | `GET /v1/geo?country=BR` | Compliance, tax, and payment rails for an ISO-2 country |
| `list_providers()` | `GET /v1/providers` | Game provider directory and licensing metadata |
| `search_games(query)` | `GET /v1/games/search?q=...` | Search games by title, provider, or category |
| `calculate_wagering(...)` | `POST /v1/calculate/wagering` | Bonus turnover, house edge, and EV calculator |

## Related Resources

- **Official Website:** [2WinPower](https://2wpower.com)
- **Interactive Swagger Documentation:** [api.2wpower.com/docs](https://api.2wpower.com/docs)
- **OpenAPI 3.0 Specification:** [api.2wpower.com/openapi.json](https://api.2wpower.com/openapi.json)
- **Open Regulatory Dataset (Zenodo DOI):** [10.5281/zenodo.24585730](https://doi.org/10.5281/zenodo.24585730)

## Development & Testing

```bash
pip install -e ".[dev]"
ruff check src tests
bandit -r src -ll
pytest -v
```

## Security & License

- Security vulnerability reporting policy: see [SECURITY.md](SECURITY.md).
- Released under the [MIT License](LICENSE).
