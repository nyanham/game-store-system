from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QListWidget, QTextEdit, QPlainTextEdit, QMessageBox
from PySide6.QtCore import Slot
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, Purchase, sql_for_statement
from sqlalchemy import insert


class StoreWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setup()

    def setup(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Store"))

        self.list = QListWidget()
        self.list.itemClicked.connect(self.show_game)
        layout.addWidget(self.list)

        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        layout.addWidget(self.detail)

        # SQL viewer (raw SQL)
        self.sql_view = QPlainTextEdit()
        self.sql_view.setReadOnly(True)
        font = QFont("Courier New")
        font.setStyleHint(QFont.Monospace)
        self.sql_view.setFont(font)
        self.sql_view.setMaximumHeight(120)
        layout.addWidget(self.sql_view)

        buy_btn = QPushButton("Buy")
        buy_btn.clicked.connect(self.buy_selected)
        layout.addWidget(buy_btn)

        self.setLayout(layout)
        self.refresh()

    def refresh(self):
        db = SessionLocal()
        try:
            q = db.query(Game)
            self.sql_view.setPlainText(sql_for_statement(q))
            games = q.all()
            self.list.clear()
            for g in games:
                self.list.addItem(f"{g.id}: {g.title} - ${g.price_cents/100:.2f}")
        finally:
            db.close()

    def show_game(self, item):
        text = item.text()
        gid = int(text.split(":")[0])
        db = SessionLocal()
        try:
            q = db.query(Game).filter(Game.id == gid)
            self.sql_view.setPlainText(sql_for_statement(q))
            g = q.first()
            if g:
                self.detail.setPlainText(f"Title: {g.title}\n\n{g.description or ''}\n\nPrice: ${g.price_cents/100:.2f}")
        finally:
            db.close()

    def buy_selected(self):
        item = self.list.currentItem()
        if not item:
            return
        gid = int(item.text().split(":")[0])
        db = SessionLocal()
        try:
            stmt = insert(Purchase.__table__).values(user_id=self.user_id, game_id=gid)
            self.sql_view.setPlainText(sql_for_statement(stmt))
            db.execute(stmt)
            db.commit()
            QMessageBox.information(self, "Purchased", "Purchase recorded in your library.")
        finally:
            db.close()
