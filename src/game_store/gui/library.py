from PySide6.QtWidgets import QWidget, QLabel, QListWidget, QTextEdit, QVBoxLayout, QPlainTextEdit
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, Purchase, sql_for_statement


class LibraryWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setup()

    def setup(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Library"))
        self.list = QListWidget()
        self.list.itemClicked.connect(self.show_game)
        layout.addWidget(self.list)
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        layout.addWidget(self.detail)
        self.sql_view = QPlainTextEdit()
        self.sql_view.setReadOnly(True)
        font = QFont("Courier New")
        font.setStyleHint(QFont.Monospace)
        self.sql_view.setFont(font)
        self.sql_view.setMaximumHeight(120)
        layout.addWidget(self.sql_view)
        self.setLayout(layout)
        self.refresh()

    def refresh(self):
        db = SessionLocal()
        try:
            q = db.query(Purchase).filter(Purchase.user_id == self.user_id)
            self.sql_view.setPlainText(sql_for_statement(q))
            items = q.all()
            self.list.clear()
            for p in items:
                g = db.query(Game).get(p.game_id)
                if g:
                    self.list.addItem(f"{g.id}: {g.title}")
        finally:
            db.close()

    def show_game(self, item):
        gid = int(item.text().split(":")[0])
        db = SessionLocal()
        try:
            q = db.query(Game).filter(Game.id == gid)
            self.sql_view.setPlainText(sql_for_statement(q))
            g = q.first()
            if g:
                self.detail.setPlainText(f"Title: {g.title}\n\n{g.description or ''}")
        finally:
            db.close()
