"""
Order placement functions for Binance Futures Testnet (USDT-M).

Each function logs the request / response, waits for fill confirmation,
and returns the fully-resolved order dict.
"""

import time
import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot")

# Max attempts to poll for a filled status on MARKET orders
_FILL_POLL_ATTEMPTS = 3
_FILL_POLL_DELAY_S = 1.0


def _fetch_confirmed_order(
    client: Client,
    symbol: str,
    order_id: int,
    order_type: str,
    original_response: dict,
) -> dict:
    """
    Re-fetch order details from the API to get the true fill status.

    For MARKET orders the initial response often shows status=NEW before the
    matching engine fills it.  This helper polls up to ``_FILL_POLL_ATTEMPTS``
    times (with a small delay) to capture the FILLED state.

    If the API returns -2013 ("Order does not exist") — which happens on the
    Futures Testnet when a MARKET order fills and clears instantly — the
    original create-response is returned with ``status`` set to ``FILLED``.

    For LIMIT orders a single fetch is performed (they may stay NEW).

    Args:
        client:            Authenticated Binance Client.
        symbol:            Trading pair.
        order_id:          The orderId returned by the create call.
        order_type:        "MARKET" or "LIMIT".
        original_response: The raw dict returned by futures_create_order.

    Returns:
        The most-recent order dict from the API, or the patched original.
    """
    attempts = _FILL_POLL_ATTEMPTS if order_type == "MARKET" else 1

    for attempt in range(1, attempts + 1):
        if attempt > 1:
            logger.info(
                "Waiting %.1fs before re-checking order status (attempt %d/%d)…",
                _FILL_POLL_DELAY_S, attempt, attempts,
            )
            time.sleep(_FILL_POLL_DELAY_S)

        try:
            updated = client.futures_get_order(symbol=symbol, orderId=order_id)
        except BinanceAPIException as api_err:
            if api_err.code == -2013:
                # Order filled & cleared so fast it's no longer queryable.
                # Treat as successfully filled and return the original response.
                logger.info(
                    "Order %s not found on re-fetch (likely filled instantly). "
                    "Using original create response.",
                    order_id,
                )
                patched = dict(original_response)
                if order_type == "MARKET":
                    patched["status"] = "FILLED"
                return patched
            raise  # unexpected API error — propagate

        status = updated.get("status", "UNKNOWN")
        logger.debug("Poll attempt %d – status=%s", attempt, status)

        if status == "FILLED":
            logger.info("Order %s confirmed FILLED.", order_id)
            return updated

    logger.info(
        "Order %s latest status after polling: %s",
        order_id, updated.get("status"),
    )
    return updated


def place_market_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
) -> dict:
    """
    Place a MARKET order on Binance Futures Testnet.

    After placement the order is re-fetched so the caller receives
    the true fill status and average price.

    Args:
        client:   Authenticated Binance Client.
        symbol:   Trading pair (e.g. "BTCUSDT").
        side:     "BUY" or "SELL".
        quantity: Order quantity.

    Returns:
        Confirmed API response dict.

    Raises:
        BinanceAPIException: On API-level errors.
        BinanceRequestException: On network-level errors.
        Exception: Any unexpected error.
    """
    logger.info(
        "Placing MARKET %s order | symbol=%s | qty=%s",
        side, symbol, quantity,
    )

    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
        logger.info("MARKET order created: %s", response)

        # Re-fetch to get confirmed fill status & avg price
        confirmed = _fetch_confirmed_order(
            client, symbol, response["orderId"], "MARKET", response,
        )
        return confirmed

    except BinanceAPIException as e:
        logger.error("Binance API error: %s (code %s)", e.message, e.code)
        raise
    except BinanceRequestException as e:
        logger.error("Binance request/network error: %s", e)
        raise
    except Exception as e:
        logger.error("Unexpected error placing MARKET order: %s", e)
        raise


def place_limit_order(
    client: Client,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict:
    """
    Place a LIMIT order on Binance Futures Testnet.

    After placement the order is re-fetched once so the response
    reflects any immediate fills.

    Args:
        client:   Authenticated Binance Client.
        symbol:   Trading pair (e.g. "BTCUSDT").
        side:     "BUY" or "SELL".
        quantity: Order quantity.
        price:    Limit price.

    Returns:
        Confirmed API response dict.

    Raises:
        BinanceAPIException: On API-level errors.
        BinanceRequestException: On network-level errors.
        Exception: Any unexpected error.
    """
    logger.info(
        "Placing LIMIT %s order | symbol=%s | qty=%s | price=%s",
        side, symbol, quantity, price,
    )

    try:
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=str(price),
            timeInForce="GTC",  # Good-Till-Cancelled
        )
        logger.info("LIMIT order created: %s", response)

        # Single re-fetch for LIMIT (may legitimately stay NEW)
        confirmed = _fetch_confirmed_order(
            client, symbol, response["orderId"], "LIMIT", response,
        )
        return confirmed

    except BinanceAPIException as e:
        logger.error("Binance API error: %s (code %s)", e.message, e.code)
        raise
    except BinanceRequestException as e:
        logger.error("Binance request/network error: %s", e)
        raise
    except Exception as e:
        logger.error("Unexpected error placing LIMIT order: %s", e)
        raise
