"""
Input validators for CLI arguments.

All validation helpers raise ValueError with a clear message on failure.
"""

import logging
from typing import Optional

logger = logging.getLogger("trading_bot")

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT")


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise the trading symbol.

    Rules:
      - Must be a non-empty string.
      - Converted to uppercase.

    Returns:
        The normalised symbol string (e.g. "BTCUSDT").
    """
    if not symbol or not symbol.strip():
        raise ValueError("❌ --symbol is required and cannot be empty.")

    normalised = symbol.strip().upper()

    if not normalised.isalpha():
        raise ValueError(
            f"❌ Invalid symbol '{symbol}'. Symbol must contain only letters (e.g. BTCUSDT)."
        )

    logger.debug("Validated symbol: %s", normalised)
    return normalised


def validate_side(side: str) -> str:
    """
    Validate the order side.

    Must be one of: BUY, SELL (case-insensitive).
    """
    if not side:
        raise ValueError("❌ --side is required.")

    normalised = side.strip().upper()

    if normalised not in VALID_SIDES:
        raise ValueError(
            f"❌ Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )

    logger.debug("Validated side: %s", normalised)
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate the order type.

    Must be one of: MARKET, LIMIT (case-insensitive).
    """
    if not order_type:
        raise ValueError("❌ --type is required.")

    normalised = order_type.strip().upper()

    if normalised not in VALID_ORDER_TYPES:
        raise ValueError(
            f"❌ Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )

    logger.debug("Validated order type: %s", normalised)
    return normalised


def validate_quantity(quantity: float) -> float:
    """
    Validate the order quantity.

    Must be a positive number.  Rounded to 3 decimal places to satisfy
    Binance precision requirements (prevents "Invalid quantity precision").
    """
    if quantity is None:
        raise ValueError("❌ --quantity is required.")

    if quantity <= 0:
        raise ValueError(
            f"❌ Invalid quantity '{quantity}'. Must be a positive number."
        )

    # Round to 3 decimal places to avoid Binance precision rejections
    rounded = round(quantity, 3)
    if rounded != quantity:
        logger.info(
            "Quantity adjusted for precision: %s → %s", quantity, rounded,
        )

    logger.debug("Validated quantity: %s", rounded)
    return rounded


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the price argument.

    - Required for LIMIT orders (rounded to 2 decimal places).
    - Ignored for MARKET orders.

    Returns:
        The validated price or None for MARKET orders.
    """
    if order_type == "LIMIT":
        if price is None or price <= 0:
            raise ValueError(
                "❌ --price is required for LIMIT orders and must be a positive number."
            )

        # Round to 2 decimal places to satisfy Binance tick size
        rounded = round(price, 2)
        if rounded != price:
            logger.info("Price adjusted for precision: %s → %s", price, rounded)

        logger.debug("Validated price: %s", rounded)
        return rounded

    # MARKET orders don't use a price
    if price is not None:
        logger.info("--price is ignored for MARKET orders.")

    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
) -> dict:
    """
    Run every validator and return a clean, normalised parameter dict.

    Raises:
        ValueError: On any validation failure.

    Returns:
        Dict with keys: symbol, side, order_type, quantity, price.
    """
    validated_type = validate_order_type(order_type)

    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
    }
