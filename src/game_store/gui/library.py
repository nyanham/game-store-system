from PySide6.QtWidgets import QWidget, QLabel, QListWidget, QTextEdit, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, Purchase, sql_for_statement


class LibraryWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.setup()

    def setup(self):
        # Minimalist library styling with better spacing
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
                color: #e0e0e0;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
            }
            QLabel#pageTitle {
                font-size: 22px;
                font-weight: 500;
                color: #ffffff;
                padding: 10px 0;
                letter-spacing: 1px;
            }
            QLabel#sectionLabel {
                font-weight: 500;
                font-size: 13px;
                color: #b0b0b0;
                padding: 8px 0;
            }
            QListWidget {
                background-color: #232338;
                border: 1px solid #2a2a3e;
                border-radius: 6px;
                padding: 8px;
                outline: none;
                font-size: 13px;
            }
            QListWidget::item {
                background-color: #2a2a3e;
                border: 1px solid #35354e;
                border-radius: 4px;
                padding: 14px 16px;
                margin: 4px 0;
                color: #ffffff;
            }
            QListWidget::item:hover {
                background-color: #32324a;
                border: 1px solid #6a5acd;
            }
            QListWidget::item:selected {
                background-color: #3a2a5e;
                border: 1px solid #6a5acd;
            }
            QTextEdit {
                background-color: #232338;
                border: 1px solid #2a2a3e;
                border-radius: 6px;
                padding: 16px;
                color: #d0d0d0;
                font-size: 13px;
                line-height: 1.8;
            }
            QPlainTextEdit {
                background-color: #1a1a2e;
                border: 1px solid #2a2a3e;
                border-radius: 4px;
                padding: 10px;
                color: #909090;
                font-size: 11px;
            }
            QFrame#separator {
                background-color: #2a2a3e;
            }
        """)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(12)
        
        # Title
        title = QLabel("Library")
        title.setObjectName("pageTitle")
        main_layout.addWidget(title)
        
        # Main content area (side by side)
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # Left panel - Games list
        left_panel = QVBoxLayout()
        left_panel.setSpacing(8)
        
        list_label = QLabel("Your Games")
        list_label.setObjectName("sectionLabel")
        left_panel.addWidget(list_label)
        
        self.list = QListWidget()
        self.list.itemClicked.connect(self.show_game)
        left_panel.addWidget(self.list, stretch=1)
        
        # Games count label
        self.count_label = QLabel("0 games in library")
        self.count_label.setStyleSheet("color: #808080; font-size: 12px; padding: 8px 0;")
        left_panel.addWidget(self.count_label)
        
        content_layout.addLayout(left_panel, stretch=1)
        
        # Separator
        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFixedWidth(1)
        content_layout.addWidget(separator)
        
        # Right panel - Game details
        right_panel = QVBoxLayout()
        right_panel.setSpacing(8)
        
        detail_label = QLabel("Game Details")
        detail_label.setObjectName("sectionLabel")
        right_panel.addWidget(detail_label)
        
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setHtml("<div style='color: #707070; padding: 20px;'>Select a game to view details</div>")
        right_panel.addWidget(self.detail, stretch=1)
        
        content_layout.addLayout(right_panel, stretch=1)
        
        main_layout.addLayout(content_layout, stretch=1)
        
        # SQL viewer at bottom
        sql_label = QLabel("SQL Query")
        sql_label.setStyleSheet("font-weight: 400; font-size: 11px; margin-top: 8px; color: #606060;")
        main_layout.addWidget(sql_label)
        
        self.sql_view = QPlainTextEdit()
        self.sql_view.setReadOnly(True)
        font = QFont()
        font.setFamily("Consolas")
        if font.family() != "Consolas":
            font.setFamily("Courier New")
        font.setStyleHint(QFont.Monospace)
        self.sql_view.setFont(font)
        self.sql_view.setMaximumHeight(70)
        main_layout.addWidget(self.sql_view)
        
        self.setLayout(main_layout)
        self.refresh()

    def refresh(self):
        db = SessionLocal()
        try:
            q = db.query(Purchase).filter(Purchase.user_id == self.user_id)
            self.sql_view.setPlainText(sql_for_statement(q))
            items = q.all()
            self.list.clear()
            game_count = 0
            for p in items:
                g = db.query(Game).get(p.game_id)
                if g:
                    self.list.addItem(f"{g.appid}: {g.title}")
                    game_count += 1
            self.count_label.setText(f"{game_count} game{'s' if game_count != 1 else ''} in library")
            self.detail.setHtml("<div style='color: #707070; padding: 20px;'>Select a game to view details</div>")
        finally:
            db.close()

    def show_game(self, item):
        gid = int(item.text().split(":")[0])
        db = SessionLocal()
        try:
            q = db.query(Game).filter(Game.appid == gid)
            self.sql_view.setPlainText(sql_for_statement(q))
            g = q.first()
            if g:
                # Format details with better organization
                details_html = f"""
                <div style='line-height: 1.9;'>
                    <h2 style='margin: 0 0 20px 0; color: #ffffff; font-size: 18px; font-weight: 500;'>{g.title}</h2>
                    
                    <div style='margin-bottom: 25px;'>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Developer:</span> {g.developer or 'Unknown'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Release Date:</span> {g.release_date or 'N/A'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Genres:</span> {g.genres or 'N/A'}</p>
                    </div>
                    
                    <div style='margin: 25px 0; padding: 20px; background-color: rgba(50, 50, 70, 0.3); border-radius: 4px;'>
                        <h3 style='margin: 0 0 12px 0; color: #ffffff; font-size: 14px; font-weight: 500;'>Description</h3>
                        <p style='margin: 0; color: #c0c0c0; line-height: 1.8;'>{g.description or 'No description available.'}</p>
                    </div>
                </div>
                """
                self.detail.setHtml(details_html)
        finally:
            db.close()
