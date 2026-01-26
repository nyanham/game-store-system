"""
Colored logging configuration for Game Store System.

Usage:
    from game_store.logging import get_logger
    
    logger = get_logger(__name__)
    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

# ANSI color codes
class Colors:
    """ANSI escape codes for terminal colors."""
    
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    # Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    # Bright foreground colors
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"


# Log level to color mapping
LEVEL_COLORS = {
    logging.DEBUG: Colors.BRIGHT_BLACK,
    logging.INFO: Colors.BRIGHT_CYAN,
    logging.WARNING: Colors.BRIGHT_YELLOW,
    logging.ERROR: Colors.BRIGHT_RED,
    logging.CRITICAL: Colors.BOLD + Colors.BRIGHT_RED,
}

# Log level to label mapping (fixed width for alignment)
LEVEL_LABELS = {
    logging.DEBUG: "DEBUG",
    logging.INFO: "INFO ",
    logging.WARNING: "WARN ",
    logging.ERROR: "ERROR",
    logging.CRITICAL: "CRIT ",
}


class ColoredFormatter(logging.Formatter):
    """
    Custom formatter that adds colors to log output.
    
    Format: [timestamp] LEVEL | module: message
    """
    
    def __init__(self, use_colors: bool = True):
        super().__init__()
        self.use_colors = use_colors
    
    def format(self, record: logging.LogRecord) -> str:
        timestamp = self.formatTime(record, "%Y-%m-%d %H:%M:%S")
        level_color = LEVEL_COLORS.get(record.levelno, "")
        level_label = LEVEL_LABELS.get(record.levelno, record.levelname[:5])
        
        # Truncate long module names to keep log lines aligned
        module = record.name
        if len(module) > 20:
            module = "..." + module[-17:]
        module = module.ljust(20)
        
        message = record.getMessage()
        
        if record.exc_info:
            if not record.exc_text:
                record.exc_text = self.formatException(record.exc_info)
            message = f"{message}\n{record.exc_text}"
        
        if self.use_colors:
            return (
                f"{Colors.DIM}[{timestamp}]{Colors.RESET} "
                f"{level_color}{level_label}{Colors.RESET} "
                f"{Colors.BRIGHT_BLACK}│{Colors.RESET} "
                f"{Colors.DIM}{module}{Colors.RESET} "
                f"{Colors.BRIGHT_BLACK}│{Colors.RESET} "
                f"{message}"
            )
        else:
            return f"[{timestamp}] {level_label} | {module} | {message}"


# Module-level state
_initialized = False
_root_logger: Optional[logging.Logger] = None


def setup_logging(
    level: int = logging.DEBUG,
    use_colors: bool = True,
    log_file: Optional[str] = None,
    enable_file_logging: bool = True,
) -> None:
    """
    Configure the logging system for the application.
    
    Args:
        level: Minimum log level to display (default: DEBUG)
        use_colors: Whether to use colored output in console (default: True)
        log_file: Optional file path to write logs to
        enable_file_logging: Whether to enable file logging (default: True)
    """
    global _initialized, _root_logger
    
    if _initialized:
        return
    
    _root_logger = logging.getLogger("game_store")
    _root_logger.setLevel(level)
    _root_logger.propagate = False  # Avoid duplicate logs from root logger
    _root_logger.handlers.clear()
    
    # Console output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(ColoredFormatter(use_colors=use_colors))
    _root_logger.addHandler(console_handler)
    
    # File output (auto-create timestamped file if enabled)
    if enable_file_logging and log_file is None:
        logs_dir = Path(__file__).parent.parent.parent / "logs"
        logs_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        log_file = str(logs_dir / f"game_store_{timestamp}.log")
    
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(ColoredFormatter(use_colors=False))
        _root_logger.addHandler(file_handler)
    
    _initialized = True
    _root_logger.debug("Logging initialized")


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for the given module name.
    
    Args:
        name: Module name (typically __name__)
    
    Returns:
        Configured logger instance
    
    Example:
        logger = get_logger(__name__)
        logger.info("Application started")
    """
    if not _initialized:
        setup_logging()
    
    # Ensure all loggers are under the game_store namespace
    if name.startswith("game_store"):
        return logging.getLogger(name)
    return logging.getLogger(f"game_store.{name}")


