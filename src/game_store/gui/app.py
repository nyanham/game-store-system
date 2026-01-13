from PySide6.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QHBoxLayout, QPushButton

from .login import LoginWidget
from .store import StoreWidget
from .library import LibraryWidget
from .creator import CreatorWidget


class AppMain(QWidget):
    def __init__(self):
        super().__init__()
        self.stack = QStackedWidget()
        layout = QVBoxLayout()

        # top navigation bar
        self.nav_bar = QHBoxLayout()
        self.store_btn = QPushButton("Store")
        self.store_btn.setEnabled(False)
        self.store_btn.clicked.connect(self.show_store)
        self.nav_bar.addWidget(self.store_btn)
        self.library_btn = QPushButton("Library")
        self.library_btn.setEnabled(False)
        self.library_btn.clicked.connect(self.show_library)
        self.nav_bar.addWidget(self.library_btn)
        self.creator_btn = QPushButton("Creator")
        self.creator_btn.setEnabled(False)
        self.creator_btn.clicked.connect(self.show_creator)
        self.nav_bar.addWidget(self.creator_btn)

        layout.addLayout(self.nav_bar)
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

    def show_store(self):
        if self.store:
            try:
                self.store.user_id = self.user_id
                self.store.refresh()
            except Exception:
                pass
            self.stack.setCurrentWidget(self.store)

    def show_library(self):
        if self.library:
            # refresh library for latest purchases
            try:
                self.library.user_id = self.user_id
                self.library.refresh()
            except Exception:
                pass
            self.stack.setCurrentWidget(self.library)

    def show_creator(self):
        if self.creator:
            try:
                self.creator.user_id = self.user_id
            except Exception:
                pass
            self.stack.setCurrentWidget(self.creator)
