import sys
from PySide6.QtWidgets import QApplication
from .db.core import init_db
from .gui.app import AppMain


def main():
    init_db()
    app = QApplication(sys.argv)
    window = AppMain()
    window.setWindowTitle("Game Store System")
    window.resize(800, 600)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
