"""
Logger — Structured Logging Configuration

This module sets up a consistent logging format across the entire application.
Instead of using `print()` statements, we use Python's built-in `logging`
module which provides:

    - Log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    - Timestamps on every message
    - Module name identification (which file logged the message)
    - Color-coded console output for readability
    - Easy to redirect to files in production

Usage:
    from app.utils.logger import get_logger
    
    logger = get_logger(__name__)
    logger.info("Study plan created successfully")
    logger.error("Failed to generate topics", exc_info=True)
"""

import logging
import sys
from typing import Optional


# ============================================================
# Custom colored formatter for console output
# ============================================================
class ColoredFormatter(logging.Formatter):
    """
    A log formatter that adds colors to console output.
    
    Colors make it much easier to scan logs visually:
    - DEBUG:    Cyan     (low-priority diagnostic info)
    - INFO:     Green    (normal operation messages)
    - WARNING:  Yellow   (something unusual but not broken)
    - ERROR:    Red      (something failed)
    - CRITICAL: Bold Red (system is in trouble)
    """

    # ANSI color codes for terminal output
    COLORS = {
        logging.DEBUG: "\033[36m",     # Cyan
        logging.INFO: "\033[32m",      # Green
        logging.WARNING: "\033[33m",   # Yellow
        logging.ERROR: "\033[31m",     # Red
        logging.CRITICAL: "\033[1;31m",  # Bold Red
    }
    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        """Add color codes around the log level name."""
        color = self.COLORS.get(record.levelno, self.RESET)
        record.levelname = f"{color}{record.levelname:>8}{self.RESET}"
        return super().format(record)


# ============================================================
# Logger factory function
# ============================================================
def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:
    """
    Create and configure a logger instance.
    
    Args:
        name: Usually __name__ — identifies which module is logging.
        level: Override log level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
               Defaults to DEBUG for development.
    
    Returns:
        A configured logging.Logger instance.
    
    Example:
        logger = get_logger(__name__)
        logger.info("Server started on port 8000")
    """
    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers if logger already exists
    if logger.handlers:
        return logger

    # Set the log level
    log_level = getattr(logging, (level or "DEBUG").upper(), logging.DEBUG)
    logger.setLevel(log_level)

    # ---- Console Handler (colored output) ----
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    # Format: timestamp | LEVEL | module | message
    formatter = ColoredFormatter(
        fmt="%(asctime)s │ %(levelname)s │ %(name)-30s │ %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # Prevent log messages from propagating to parent loggers
    logger.propagate = False

    return logger


# ============================================================
# Pre-configured application logger
# ============================================================
app_logger = get_logger("study_planner")
