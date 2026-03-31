from __future__ import annotations

import logging


def get_logger(verbose: bool) -> logging.Logger:
    logger = logging.getLogger("vocab_tool")
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        logger.addHandler(handler)
    return logger

