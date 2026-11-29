# Changelog

All notable changes to `igaming-market-sdk` will be documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-11-29

### Added
- Initial public release of `IGamingMarketClient` with full support for `/v1/markets`, `/v1/geo`, `/v1/providers`, `/v1/games/search`, and `/v1/calculate/wagering`.
- Built-in CLI entrypoint (`igaming-market`).
- Strict local input validation (`IGamingValidationError`) and structured HTTP error handling (`IGamingAPIError`).
- Offline unit test suite using `httpx.MockTransport` and GitHub Actions CI (`pytest`, `ruff`, `bandit`).
