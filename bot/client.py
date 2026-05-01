"""
Binance Futures Testnet client factory.

Loads API credentials from a .env file and returns a configured
python-binance Client pointing at the USDT-M Futures testnet.
"""

import os
import logging

from dotenv import load_dotenv
from binance.client import Client

logger = logging.getLogger("trading_bot")

# Binance Futures Testnet base URL
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


def create_client() -> Client:
    """
    Create and return a Binance Client configured for the Futures Testnet.

    Environment variables read from .env:
        BINANCE_API_KEY    – Your testnet API key.
        BINANCE_API_SECRET – Your testnet API secret.

    Raises:
        EnvironmentError: If API key or secret is missing.
        Exception: If the client cannot connect to the testnet.

    Returns:
        A configured binance.client.Client instance.
    """
    load_dotenv()

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        logger.error("BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env")
        raise EnvironmentError(
            "Missing API credentials. "
            "Please set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
        )

    logger.info("Initializing Binance Futures Testnet client …")
    logger.debug("Testnet URL: %s", FUTURES_TESTNET_URL)

    client = Client(api_key, api_secret, testnet=True)

    # Point futures endpoints at the testnet
    client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"

    logger.info("Binance Futures Testnet client ready.")
    return client
