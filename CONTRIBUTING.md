# Contributing to igaming-market-sdk

Contributions, bug reports, and documentation improvements are welcome.

## Reporting Bugs or Requesting Features

Please open an issue in [GitHub Issues](https://github.com/2winpower-dev/igaming-market-sdk/issues) with:
- Python version and OS
- Minimal reproduction snippet
- Expected vs. actual behavior

## Pull Request Workflow

1. Fork the repository and create a feature branch from `main`.
2. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```
3. Add or update unit tests in `tests/` for any behavioral changes.
4. Ensure linting, static security analysis, and tests pass locally:
   ```bash
   ruff check src tests
   bandit -r src -ll
   pytest -v
   ```
5. Open a Pull Request describing your changes clearly.
