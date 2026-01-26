from PySide6.QtWidgets import QWidget, QLabel, QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QFrame, QHeaderView
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, Purchase, sql_for_statement
from ..logging import get_logger

logger = get_logger(__name__)


class LibraryWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        logger.debug(f"Initializing Library for user_id={user_id}")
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
            QTableWidget {
                background-color: #232338;
                border: 1px solid #2a2a3e;
                border-radius: 6px;
                padding: 6px;
                outline: none;
                font-size: 13px;
                gridline-color: #2f2f45;
                selection-background-color: #3a2a5e;
                selection-color: #ffffff;
                alternate-background-color: #26263a;
            }
            QHeaderView::section {
                background-color: #1f1f2e;
                color: #b0b0b0;
                padding: 8px 10px;
                border: none;
                border-bottom: 1px solid #2a2a3e;
                font-weight: 500;
            }
            QTableWidget::item {
                background-color: #2a2a3e;
                color: #ffffff;
                padding: 10px 12px;
            }
            QTableWidget::item:selected {
                background-color: #3a2a5e;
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
        
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Title", "Developer", "Release"])
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        self.table.itemSelectionChanged.connect(self.show_game_from_selection)
        left_panel.addWidget(self.table, stretch=1)
        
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
            self.table.setSortingEnabled(False)
            self.table.setRowCount(0)
            game_count = 0
            for p in items:
                g = db.query(Game).get(p.game_id)
                if g:
                    row = self.table.rowCount()
                    self.table.insertRow(row)
                    title_item = QTableWidgetItem(g.title or "")
                    title_item.setData(Qt.ItemDataRole.UserRole, g.appid)
                    developer_item = QTableWidgetItem(g.developer or "Unknown")
                    release_item = QTableWidgetItem(g.release_date or "N/A")
                    release_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(row, 0, title_item)
                    self.table.setItem(row, 1, developer_item)
                    self.table.setItem(row, 2, release_item)
                    game_count += 1
            self.table.setSortingEnabled(True)
            self.count_label.setText(f"{game_count} game{'s' if game_count != 1 else ''} in library")
            self.detail.setHtml("<div style='color: #707070; padding: 20px;'>Select a game to view details</div>")
        finally:
            db.close()

    def show_game_from_selection(self):
        row = self.table.currentRow()
        if row < 0:
            return
        title_item = self.table.item(row, 0)
        if not title_item:
            return
        gid = title_item.data(Qt.ItemDataRole.UserRole)
        if not gid:
            return
        self.show_game_by_id(int(gid))

    def show_game_by_id(self, gid: int):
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
