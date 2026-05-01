"""
Logging configuration for the trading bot.

Sets up structured logging to both console and a file (trading.log).
"""

import logging
import os


def setup_logging(log_file: str = "trading.log") -> logging.Logger:
    """
    Configure and return the application logger.

    Logs are written to:
      - Console (INFO level and above)
      - File   (DEBUG level and above)

    Args:
        log_file: Name of the log file. Defaults to 'trading.log'.

    Returns:
        Configured Logger instance.
    """
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Prevent adding duplicate handlers on repeated calls
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── File handler (captures everything) ──────────────────────────────
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # ── Console handler (info and above) ────────────────────────────────
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
