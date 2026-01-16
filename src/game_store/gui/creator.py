from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QTextEdit, QPushButton, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QMessageBox, QScrollArea, QGridLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, sql_for_statement
from sqlalchemy import insert
from sqlalchemy import func


class CreatorWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setup()

    def setup(self):
        # Modern creator styling
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
                color: #e0e0e0;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
                font-weight: 500;
                padding: 4px 0;
            }
            QLabel#pageTitle {
                font-size: 22px;
                font-weight: 500;
                color: #ffffff;
                padding: 20px 0 10px 0;
                letter-spacing: 1px;
            }
            QLabel#sectionTitle {
                font-size: 14px;
                font-weight: 500;
                color: #4a9eff;
                padding: 8px 0;
                margin-top: 15px;
            }
            QLineEdit {
                background-color: #2a2a3e;
                border: 2px solid #3a3a5e;
                border-radius: 6px;
                padding: 10px 12px;
                color: #ffffff;
                font-size: 13px;
                min-height: 16px;
            }
            QLineEdit:focus {
                border: 2px solid #4a9eff;
                background-color: #32324e;
            }
            QTextEdit {
                background-color: #2a2a3e;
                border: 2px solid #3a3a5e;
                border-radius: 6px;
                padding: 10px 12px;
                color: #ffffff;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 2px solid #4a9eff;
                background-color: #32324e;
            }
            QPlainTextEdit {
                background-color: #1f1f2e;
                border: 1px solid #3a3a5e;
                border-radius: 8px;
                padding: 12px;
                color: #a0a0a0;
                font-size: 11px;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a9eff, stop:1 #2e7ed8);
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                color: white;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5aafff, stop:1 #3e8ee8);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3a8eef, stop:1 #1e6ec8);
            }
            QPushButton#updateBtn {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6a5acd, stop:1 #483d8b);
            }
            QPushButton#updateBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7a6add, stop:1 #584d9b);
            }
        """)
        
        # Main scroll area for form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")
        
        content_widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("Creator Studio")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        
        # Your games section
        games_section = QLabel("Your Published Games")
        games_section.setObjectName("sectionTitle")
        layout.addWidget(games_section)
        
        self.games_list = QPlainTextEdit()
        self.games_list.setReadOnly(True)
        self.games_list.setMaximumHeight(120)
        self.games_list.setPlaceholderText("Your games will appear here...")
        layout.addWidget(self.games_list)
        
        # Form section
        form_section = QLabel("Game Information")
        form_section.setObjectName("sectionTitle")
        layout.addWidget(form_section)
        
        # Form grid layout for better organization
        form_grid = QGridLayout()
        form_grid.setSpacing(10)
        
        # Row 0: AppID and Title
        form_grid.addWidget(QLabel("App ID (optional):"), 0, 0)
        self.appid_in = QLineEdit()
        self.appid_in.setPlaceholderText("Auto-generated if left blank")
        form_grid.addWidget(self.appid_in, 1, 0)
        
        form_grid.addWidget(QLabel("Title:"), 0, 1)
        self.title_in = QLineEdit()
        self.title_in.setPlaceholderText("Enter game title...")
        form_grid.addWidget(self.title_in, 1, 1)
        
        layout.addLayout(form_grid)
        
        # Description (full width)
        layout.addWidget(QLabel("Description:"))
        self.desc_in = QTextEdit()
        self.desc_in.setPlaceholderText("Enter game description...")
        self.desc_in.setMaximumHeight(100)
        layout.addWidget(self.desc_in)
        
        # Additional fields grid
        details_grid = QGridLayout()
        details_grid.setSpacing(10)
        
        # Row 0: Price and Release Date
        details_grid.addWidget(QLabel("Price (USD):"), 0, 0)
        self.price_in = QLineEdit()
        self.price_in.setPlaceholderText("e.g., 19.99")
        details_grid.addWidget(self.price_in, 1, 0)
        
        details_grid.addWidget(QLabel("Release Date:"), 0, 1)
        self.release_in = QLineEdit()
        self.release_in.setPlaceholderText("e.g., 2026-01-15")
        details_grid.addWidget(self.release_in, 1, 1)
        
        # Row 2: Developer and Publisher
        details_grid.addWidget(QLabel("Developer:"), 2, 0)
        self.developer_in = QLineEdit()
        self.developer_in.setPlaceholderText("Developer name")
        details_grid.addWidget(self.developer_in, 3, 0)
        
        details_grid.addWidget(QLabel("Publisher:"), 2, 1)
        self.publisher_in = QLineEdit()
        self.publisher_in.setPlaceholderText("Publisher name")
        details_grid.addWidget(self.publisher_in, 3, 1)
        
        # Row 4: Genres and Categories
        details_grid.addWidget(QLabel("Genres:"), 4, 0)
        self.genres_in = QLineEdit()
        self.genres_in.setPlaceholderText("Action, RPG, Adventure...")
        details_grid.addWidget(self.genres_in, 5, 0)
        
        details_grid.addWidget(QLabel("Categories:"), 4, 1)
        self.categories_in = QLineEdit()
        self.categories_in.setPlaceholderText("Single-player, Multi-player...")
        details_grid.addWidget(self.categories_in, 5, 1)
        
        # Row 6: Recommendations and Edit ID
        details_grid.addWidget(QLabel("Recommendations:"), 6, 0)
        self.recommendations_in = QLineEdit()
        self.recommendations_in.setPlaceholderText("0")
        details_grid.addWidget(self.recommendations_in, 7, 0)
        
        details_grid.addWidget(QLabel("Edit Game ID:"), 6, 1)
        self.id_in = QLineEdit()
        self.id_in.setPlaceholderText("Enter ID to edit existing game")
        details_grid.addWidget(self.id_in, 7, 1)
        
        layout.addLayout(details_grid)
        
        layout.addSpacing(10)
        
        # Action buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        btn = QPushButton("Add New Game")
        btn.clicked.connect(self.add_game)
        btn_layout.addWidget(btn)
        
        update_btn = QPushButton("Update Selected")
        update_btn.setObjectName("updateBtn")
        update_btn.clicked.connect(self.update_game)
        btn_layout.addWidget(update_btn)
        
        layout.addLayout(btn_layout)
        
        # SQL viewer
        sql_label = QLabel("SQL Query")
        sql_label.setStyleSheet("font-weight: 400; font-size: 11px; margin-top: 15px; color: #707070;")
        layout.addWidget(sql_label)
        
        self.sql_view = QPlainTextEdit()
        self.sql_view.setReadOnly(True)
        font = QFont()
        font.setFamily("Consolas")
        if font.family() != "Consolas":
            font.setFamily("Courier New")
        font.setStyleHint(QFont.Monospace)
        self.sql_view.setFont(font)
        self.sql_view.setMaximumHeight(90)
        layout.addWidget(self.sql_view)
        
        content_widget.setLayout(layout)
        scroll.setWidget(content_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        self.setLayout(main_layout)
        
        self.refresh()

    def add_game(self):
        # determine appid: use provided or auto-generate next integer
        appid_text = self.appid_in.text().strip()
        title = self.title_in.text().strip()
        desc = self.desc_in.toPlainText().strip()
        release_date = self.release_in.text().strip()
        genres = self.genres_in.text().strip()
        categories = self.categories_in.text().strip()
        developer = self.developer_in.text().strip()
        publisher = self.publisher_in.text().strip()
        try:
            recommendations = int(self.recommendations_in.text().strip() or 0)
        except Exception:
            recommendations = 0
        try:
            price = float(self.price_in.text().strip())
        except Exception:
            price = 0.0
        cents = int(price * 100)
        db = SessionLocal()
        try:
            if appid_text:
                appid_val = int(appid_text)
            else:
                # find max appid and add 1
                max_appid = db.query(func.max(Game.appid)).scalar() or 0
                appid_val = int(max_appid) + 1

            stmt = insert(Game.__table__).values(appid=appid_val, title=title, description=desc, price_cents=cents, owner_id=self.user_id, release_date=release_date, genres=genres, categories=categories, developer=developer, publisher=publisher, recommendations=recommendations)
            self.sql_view.setPlainText(sql_for_statement(stmt))
            db.execute(stmt)
            db.commit()
            QMessageBox.information(self, "Added", "Game added to store")
            self.refresh()
        finally:
            db.close()

    def refresh(self):
        db = SessionLocal()
        try:
            q = db.query(Game).filter(Game.owner_id == self.user_id)
            self.sql_view.setPlainText(sql_for_statement(q))
            games = q.all()
            lines = []
            for g in games:
                price = f"${g.price_cents/100:.2f}" if g.price_cents else "Free"
                lines.append(f"{g.appid}: {g.title} - {price} - {g.developer or 'Unknown'}")
            self.games_list.setPlainText("\n".join(lines))
        finally:
            db.close()

    def update_game(self):
        gid_text = self.id_in.text().strip()
        if not gid_text:
            QMessageBox.warning(self, "No ID", "Enter a Game ID to update")
            return
        try:
            gid = int(gid_text)
        except Exception:
            QMessageBox.warning(self, "Invalid ID", "Game ID must be an integer")
            return
        title = self.title_in.text().strip()
        desc = self.desc_in.toPlainText().strip()
        release_date = self.release_in.text().strip()
        genres = self.genres_in.text().strip()
        categories = self.categories_in.text().strip()
        developer = self.developer_in.text().strip()
        publisher = self.publisher_in.text().strip()
        try:
            recommendations = int(self.recommendations_in.text().strip() or 0)
        except Exception:
            recommendations = 0
        try:
            price = float(self.price_in.text().strip())
        except Exception:
            price = 0.0
        cents = int(price * 100)
        db = SessionLocal()
        try:
            g = db.query(Game).filter(Game.appid == gid, Game.owner_id == self.user_id).first()
            if not g:
                QMessageBox.warning(self, "Not found", "Game not found or you are not the owner")
                return
            g.title = title or g.title
            g.description = desc or g.description
            g.price_cents = cents or g.price_cents
            g.release_date = release_date or g.release_date
            g.genres = genres or g.genres
            g.categories = categories or g.categories
            g.developer = developer or g.developer
            g.publisher = publisher or g.publisher
            g.recommendations = recommendations or g.recommendations
            db.add(g)
            db.commit()
            QMessageBox.information(self, "Updated", "Game updated")
            self.refresh()
        finally:
            db.close()
