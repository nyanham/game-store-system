import sys
from PySide6.QtWidgets import QApplication
from .db.core import init_db
from .gui.app import AppMain
from .logging import setup_logging, get_logger

logger = get_logger(__name__)


def main():
    # Initialize logging first
    setup_logging()
    logger.info("Starting Game Store System")
    
    # Initialize database
    logger.debug("Initializing database...")
    init_db()
    logger.info("Database initialized")
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    logger.debug("Qt application created with Fusion style")
    
    # Create and show main window
    window = AppMain()
    window.setWindowTitle("Game Store System")
    window.resize(1000, 700)
    window.show()
    logger.info("Main window displayed")
    
    # Run event loop
    exit_code = app.exec()
    logger.info(f"Application exiting with code {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
