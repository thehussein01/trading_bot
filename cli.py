#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 3500.00
"""

import argparse
import sys

from bot.logging_config import setup_logging
from bot.validators import validate_all
from bot.client import create_client
from bot.orders import place_market_order, place_limit_order


# ── Helpers ─────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot – place MARKET and LIMIT orders.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.01\n"
            "  python cli.py --symbol ETHUSDT --side SELL --type LIMIT  --quantity 0.5 --price 3500\n"
        ),
    )
    parser.add_argument("--symbol",   required=True,  help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("--side",     required=True,  help="Order side: BUY or SELL")
    parser.add_argument("--type",     required=True,  dest="order_type", help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", required=True,  type=float, help="Order quantity (e.g. 0.01)")
    parser.add_argument("--price",    required=False, type=float, default=None, help="Limit price (required for LIMIT orders)")

    return parser


def print_order_summary(params: dict) -> None:
    """Pretty-print the order summary before placement."""
    print("\n" + "=" * 50)
    print("  ORDER SUMMARY")
    print("=" * 50)
    print(f"  Type     : {params['order_type']}")
    print(f"  Side     : {params['side']}")
    print(f"  Symbol   : {params['symbol']}")
    print(f"  Quantity : {params['quantity']}")
    if params["price"] is not None:
        print(f"  Price    : {params['price']}")
    print("=" * 50)


def print_order_response(response: dict) -> None:
    """Pretty-print the confirmed API order response."""
    print("\n" + "-" * 50)
    print("  CONFIRMED ORDER")
    print("-" * 50)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    print(f"  Avg Price    : {response.get('avgPrice', 'N/A')}")
    cum_quote = response.get("cumQuote") or response.get("cumBase")
    if cum_quote:
        print(f"  Total Cost   : {cum_quote}")
    print("-" * 50)


# ── Main ────────────────────────────────────────────────────────────────

def main() -> None:
    """Parse arguments, validate, connect, and place the order."""
    logger = setup_logging()

    parser = build_parser()
    args = parser.parse_args()

    # ── Validate inputs ─────────────────────────────────────────────────
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValueError as e:
        logger.error("Validation error: %s", e)
        print(f"\n❌  Validation Error: {e}")
        sys.exit(1)

    print_order_summary(params)

    # ── Create Binance client ───────────────────────────────────────────
    try:
        client = create_client()
    except EnvironmentError as e:
        logger.error("Client setup failed: %s", e)
        print(f"\n❌  Setup Error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error("Unexpected client error: %s", e)
        print(f"\n❌  Connection Error: {e}")
        sys.exit(1)

    # ── Place order ─────────────────────────────────────────────────────
    try:
        if params["order_type"] == "MARKET":
            response = place_market_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
            )
        else:
            response = place_limit_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
            )

        print_order_response(response)
        print("\n✅  Order placed successfully!\n")
        logger.info("Order placed successfully. orderId=%s", response.get("orderId"))

    except Exception as e:
        logger.error("Order placement failed: %s", e)
        print(f"\n❌  Order Failed: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
