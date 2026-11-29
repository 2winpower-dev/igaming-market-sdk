"""Command-line interface for igaming-market-sdk."""

import argparse
import json
import sys
from typing import List, Optional

from .client import DEFAULT_BASE_URL, IGamingMarketClient
from .exceptions import IGamingAPIError, IGamingValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="igaming-market",
        description="CLI for the 2WinPower iGaming Market Compliance & Slot Metadata API.",
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help=f"API base URL (default: {DEFAULT_BASE_URL})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("markets", help="List all supported countries")

    geo_p = sub.add_parser("geo", help="Fetch compliance and payment profile for a country")
    geo_p.add_argument("country", help="ISO-2 country code (e.g. BR, DE, CA)")

    sub.add_parser("providers", help="List game providers")

    search_p = sub.add_parser("search", help="Search games by title or provider")
    search_p.add_argument("query", nargs="?", default="", help="Search term (e.g. sweet)")

    wag_p = sub.add_parser("wagering", help="Calculate bonus wagering turnover and EV")
    wag_p.add_argument("--deposit", type=float, required=True, help="Deposit amount")
    wag_p.add_argument("--bonus", type=float, required=True, help="Bonus amount")
    wag_p.add_argument("--multiplier", type=float, required=True, help="Wagering multiplier")
    wag_p.add_argument("--rtp", type=float, default=96.0, help="Slot RTP percent (default: 96.0)")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        with IGamingMarketClient(base_url=args.base_url) as client:
            if args.command == "markets":
                result = client.list_markets()
            elif args.command == "geo":
                result = client.get_geo(args.country)
            elif args.command == "providers":
                result = client.list_providers()
            elif args.command == "search":
                result = client.search_games(args.query)
            elif args.command == "wagering":
                result = client.calculate_wagering(
                    deposit_amount=args.deposit,
                    bonus_amount=args.bonus,
                    wagering_multiplier=args.multiplier,
                    slot_rtp_percent=args.rtp,
                )
            else:
                parser.error(f"Unknown command: {args.command}")
                return 2
    except (IGamingValidationError, IGamingAPIError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
