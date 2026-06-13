import os
import sys
from loguru import logger

_is_configured = False


def _configure_logger():
    global _is_configured
    if _is_configured:
        return

    log_level = os.environ.get("LOG_LEVEL", "INFO")
    log_format = "{time:YYYY-MM-DD HH:mm:ss} | {level} | {name} | {message}"

    logger.remove()
    logger.add(sys.stderr, format=log_format, level=log_level)

    # Locate logs directory in backend
    # __file__ is backend/src/utils/logger.py
    backend_dir = os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    log_file_path = os.path.join(backend_dir, "logs", "app.log")

    logger.add(log_file_path, format=log_format,
               level=log_level, rotation="10 MB")
    _is_configured = True


def get_logger(name: str):
    _configure_logger()
    return logger.bind(name=name)
