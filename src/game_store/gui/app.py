from PySide6.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from .login import LoginWidget
from .store import StoreWidget
from .library import LibraryWidget
from .creator import CreatorWidget


class AppMain(QWidget):
    def __init__(self):
        super().__init__()
        self.stack = QStackedWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Modern navigation bar styling
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
            }
            QPushButton {
                background-color: transparent;
                border: none;
                border-bottom: 3px solid transparent;
                padding: 16px 32px;
                color: #b0b0b0;
                font-size: 15px;
                font-weight: 600;
                text-align: center;
            }
            QPushButton:hover:enabled {
                background-color: #252540;
                color: #ffffff;
            }
            QPushButton:pressed:enabled {
                background-color: #2a2a4a;
            }
            QPushButton:disabled {
                color: #505060;
            }
            QPushButton#active {
                color: #4a9eff;
                border-bottom: 3px solid #4a9eff;
                background-color: #1f1f38;
            }
        """)

        # top navigation bar
        nav_container = QWidget()
        nav_container.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1a2e, stop:1 #16213e); border-bottom: 1px solid #2a2a3e;")
        self.nav_bar = QHBoxLayout()
        self.nav_bar.setContentsMargins(0, 0, 0, 0)
        self.nav_bar.setSpacing(0)
        
        self.store_btn = QPushButton("STORE")
        self.store_btn.setEnabled(False)
        self.store_btn.clicked.connect(self.show_store)
        self.nav_bar.addWidget(self.store_btn)
        
        self.library_btn = QPushButton("LIBRARY")
        self.library_btn.setEnabled(False)
        self.library_btn.clicked.connect(self.show_library)
        self.nav_bar.addWidget(self.library_btn)
        
        self.creator_btn = QPushButton("CREATOR")
        self.creator_btn.setEnabled(False)
        self.creator_btn.clicked.connect(self.show_creator)
        self.nav_bar.addWidget(self.creator_btn)
        
        self.nav_bar.addStretch()
        nav_container.setLayout(self.nav_bar)

        layout.addWidget(nav_container)
        layout.addWidget(self.stack)
        self.setLayout(layout)

        self.login = LoginWidget(self.on_logged_in)
        self.stack.addWidget(self.login)

        self.user_id = None
        self.store = None
        self.library = None
        self.creator = None

    def on_logged_in(self, user_id):
        self.user_id = user_id
        # enable nav
        self.store_btn.setEnabled(True)
        self.library_btn.setEnabled(True)
        self.creator_btn.setEnabled(True)

        # create pages once and reuse
        if not self.store:
            self.store = StoreWidget(user_id)
            self.stack.addWidget(self.store)
        if not self.library:
            self.library = LibraryWidget(user_id)
            self.stack.addWidget(self.library)
        if not self.creator:
            self.creator = CreatorWidget(user_id)
            self.stack.addWidget(self.creator)

        self.stack.setCurrentWidget(self.store)
        self._update_nav_state(self.store_btn)

    def show_store(self):
        if self.store:
            try:
                self.store.user_id = self.user_id
                self.store.refresh()
            except Exception:
                pass
            self.stack.setCurrentWidget(self.store)
            self._update_nav_state(self.store_btn)

    def show_library(self):
        if self.library:
            # refresh library for latest purchases
            try:
                self.library.user_id = self.user_id
                self.library.refresh()
            except Exception:
                pass
            self.stack.setCurrentWidget(self.library)
            self._update_nav_state(self.library_btn)

    def show_creator(self):
        if self.creator:
            try:
                self.creator.user_id = self.user_id
            except Exception:
                pass
            self.stack.setCurrentWidget(self.creator)
            self._update_nav_state(self.creator_btn)
    
    def _update_nav_state(self, active_btn):
        """Update navigation button states to show active tab"""
        for btn in [self.store_btn, self.library_btn, self.creator_btn]:
            if btn == active_btn:
                btn.setObjectName("active")
            else:
                btn.setObjectName("")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
