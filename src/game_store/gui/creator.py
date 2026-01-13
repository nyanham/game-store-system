from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QTextEdit, QPushButton, QVBoxLayout, QPlainTextEdit, QMessageBox
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, sql_for_statement
from sqlalchemy import insert


class CreatorWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setup()

    def setup(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Creator - Manage your games"))
        self.title_in = QLineEdit()
        self.title_in.setPlaceholderText("Title")
        layout.addWidget(self.title_in)
        self.desc_in = QTextEdit()
        self.desc_in.setPlaceholderText("Description")
        layout.addWidget(self.desc_in)
        self.price_in = QLineEdit()
        self.price_in.setPlaceholderText("Price in dollars (e.g. 4.99)")
        layout.addWidget(self.price_in)
        btn = QPushButton("Add Game")
        btn.clicked.connect(self.add_game)
        layout.addWidget(btn)
        self.sql_view = QPlainTextEdit()
        self.sql_view.setReadOnly(True)
        font = QFont("Courier New")
        font.setStyleHint(QFont.Monospace)
        self.sql_view.setFont(font)
        self.sql_view.setMaximumHeight(120)
        layout.addWidget(self.sql_view)
        self.setLayout(layout)

    def add_game(self):
        title = self.title_in.text().strip()
        desc = self.desc_in.toPlainText().strip()
        try:
            price = float(self.price_in.text().strip())
        except Exception:
            price = 0.0
        cents = int(price * 100)
        db = SessionLocal()
        try:
            stmt = insert(Game.__table__).values(title=title, description=desc, price_cents=cents, owner_id=self.user_id)
            self.sql_view.setPlainText(sql_for_statement(stmt))
            db.execute(stmt)
            db.commit()
            QMessageBox.information(self, "Added", "Game added to store")
        finally:
            db.close()
