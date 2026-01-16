from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QPlainTextEdit,
    QMessageBox,
    QLineEdit,
    QFrame,
    QHeaderView,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, Purchase, sql_for_statement
from sqlalchemy import insert, or_

# Pagination settings
ITEMS_PER_PAGE = 20


class StoreWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.current_page = 1
        self.total_pages = 1
        self.search_query = ""
        self._sort_orders = {}
        self.sort_column = 0
        self.sort_order = Qt.SortOrder.AscendingOrder
        self.setup()

    def setup(self):
        # Minimalist store styling with better spacing
        self.setStyleSheet(
            """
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
            QLineEdit {
                background-color: #232338;
                border: 1px solid #2a2a3e;
                border-radius: 4px;
                padding: 10px 14px;
                color: #ffffff;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #4a9eff;
            }
            QTableWidget {
                background-color: #232338;
                border: 1px solid #2a2a3e;
                border-radius: 6px;
                padding: 6px;
                outline: none;
                font-size: 13px;
                gridline-color: #2f2f45;
                selection-background-color: #2e3a52;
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
                background-color: #2e3a52;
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
            QPushButton {
                background-color: #4a9eff;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                color: white;
                font-size: 13px;
                font-weight: 500;
                letter-spacing: 0.5px;
            }
            QPushButton:hover {
                background-color: #5aafff;
            }
            QPushButton:pressed {
                background-color: #3a8eef;
            }
            QPushButton:disabled {
                background-color: #3a3a4e;
                color: #707070;
            }
            QPushButton#navBtn {
                background-color: #2a2a3e;
                min-width: 40px;
                padding: 8px 16px;
            }
            QPushButton#navBtn:hover {
                background-color: #3a3a4e;
            }
            QPushButton#navBtn:disabled {
                background-color: #1a1a2e;
                color: #505050;
            }
            QFrame#separator {
                background-color: #2a2a3e;
            }
            """
        )

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Store")
        title.setObjectName("pageTitle")
        header.addWidget(title)
        header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search games...")
        self.search_input.setFixedWidth(280)
        self.search_input.returnPressed.connect(self.on_search)
        header.addWidget(self.search_input)

        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.on_search)
        search_btn.setFixedWidth(80)
        header.addWidget(search_btn)

        main_layout.addLayout(header)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(8)

        list_label = QLabel("Available Games")
        list_label.setObjectName("sectionLabel")
        left_panel.addWidget(list_label)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Title", "Price", "Developer"])
        self.table.setShowGrid(True)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSortIndicatorShown(True)
        self.table.itemSelectionChanged.connect(self.show_game_from_selection)
        self.table.horizontalHeader().sectionClicked.connect(self.on_header_clicked)
        left_panel.addWidget(self.table, stretch=1)

        pagination = QHBoxLayout()
        pagination.setSpacing(8)

        self.prev_btn = QPushButton("<")
        self.prev_btn.setObjectName("navBtn")
        self.prev_btn.clicked.connect(self.prev_page)
        self.prev_btn.setFixedWidth(40)
        pagination.addWidget(self.prev_btn)

        self.page_label = QLabel("Page 1 of 1")
        self.page_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.page_label.setStyleSheet("color: #808080; font-size: 12px;")
        pagination.addWidget(self.page_label, stretch=1)

        self.next_btn = QPushButton(">")
        self.next_btn.setObjectName("navBtn")
        self.next_btn.clicked.connect(self.next_page)
        self.next_btn.setFixedWidth(40)
        pagination.addWidget(self.next_btn)

        left_panel.addLayout(pagination)
        content_layout.addLayout(left_panel, stretch=1)

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFixedWidth(1)
        content_layout.addWidget(separator)

        right_panel = QVBoxLayout()
        right_panel.setSpacing(8)

        detail_label = QLabel("Game Details")
        detail_label.setObjectName("sectionLabel")
        right_panel.addWidget(detail_label)

        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setHtml(
            "<div style='color: #707070; padding: 20px;'>Select a game to view details</div>"
        )
        right_panel.addWidget(self.detail, stretch=1)

        buy_btn = QPushButton("Purchase Game")
        buy_btn.clicked.connect(self.buy_selected)
        right_panel.addWidget(buy_btn)

        content_layout.addLayout(right_panel, stretch=1)
        main_layout.addLayout(content_layout, stretch=1)

        sql_label = QLabel("SQL Query")
        sql_label.setStyleSheet(
            "font-weight: 400; font-size: 11px; margin-top: 8px; color: #606060;"
        )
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

    def on_search(self):
        self.search_query = self.search_input.text().strip()
        self.current_page = 1
        self.refresh()

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.refresh()
            self.table.scrollToTop()

    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.refresh()
            self.table.scrollToTop()

    def refresh(self):
        db = SessionLocal()
        try:
            q = db.query(Game)
            if self.search_query:
                search_term = f"%{self.search_query}%"
                q = q.filter(
                    or_(
                        Game.title.ilike(search_term),
                        Game.developer.ilike(search_term),
                        Game.publisher.ilike(search_term),
                        Game.genres.ilike(search_term),
                        Game.description.ilike(search_term),
                    )
                )

            total_count = q.count()
            self.total_pages = max(1, (total_count + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)
            if self.current_page > self.total_pages:
                self.current_page = self.total_pages

            sort_field_map = {
                0: Game.title,
                1: Game.price_cents,
                2: Game.developer,
            }
            sort_field = sort_field_map.get(self.sort_column, Game.title)
            if self.sort_order == Qt.SortOrder.DescendingOrder:
                q = q.order_by(sort_field.desc())
            else:
                q = q.order_by(sort_field.asc())

            offset = (self.current_page - 1) * ITEMS_PER_PAGE
            q_paginated = q.offset(offset).limit(ITEMS_PER_PAGE)

            self.sql_view.setPlainText(sql_for_statement(q_paginated))

            games = q_paginated.all()
            self.table.setSortingEnabled(False)
            self.table.setRowCount(len(games))
            for row, g in enumerate(games):
                display_price = (
                    f"${g.price_cents/100:.2f}" if g.price_cents is not None else "Free"
                )
                title_item = QTableWidgetItem(g.title or "")
                title_item.setData(Qt.ItemDataRole.UserRole, g.appid)
                price_item = QTableWidgetItem(display_price)
                price_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
                )
                developer_item = QTableWidgetItem(g.developer or "Unknown")
                developer_item.setTextAlignment(
                    Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                )
                self.table.setItem(row, 0, title_item)
                self.table.setItem(row, 1, price_item)
                self.table.setItem(row, 2, developer_item)
            self.table.setSortingEnabled(True)
            self.table.horizontalHeader().setSortIndicator(self.sort_column, self.sort_order)

            self.page_label.setText(
                f"Page {self.current_page} of {self.total_pages} ({total_count} games)"
            )
            self.prev_btn.setEnabled(self.current_page > 1)
            self.next_btn.setEnabled(self.current_page < self.total_pages)

            self.detail.setHtml(
                "<div style='color: #707070; padding: 20px;'>Select a game to view details</div>"
            )
        finally:
            db.close()

    def on_header_clicked(self, column):
        current = self._sort_orders.get(column, Qt.SortOrder.AscendingOrder)
        new_order = (
            Qt.SortOrder.DescendingOrder
            if current == Qt.SortOrder.AscendingOrder
            else Qt.SortOrder.AscendingOrder
        )
        self._sort_orders[column] = new_order
        self.sort_column = column
        self.sort_order = new_order
        self.current_page = 1
        self.refresh()
        self.table.scrollToTop()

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
                details_html = f"""
                <div style='line-height: 1.9;'>
                    <h2 style='margin: 0 0 20px 0; color: #ffffff; font-size: 18px; font-weight: 500;'>{g.title}</h2>
                    
                    <div style='margin-bottom: 25px;'>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Developer:</span> {g.developer or 'Unknown'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Publisher:</span> {g.publisher or 'Unknown'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Release Date:</span> {g.release_date or 'N/A'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Genres:</span> {g.genres or 'N/A'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Categories:</span> {g.categories or 'N/A'}</p>
                        <p style='margin: 8px 0; color: #b0b0b0;'><span style='color: #808080; min-width: 120px; display: inline-block;'>Recommendations:</span> {g.recommendations or 0}</p>
                    </div>
                    
                    <div style='margin: 25px 0; padding: 20px; background-color: rgba(50, 50, 70, 0.3); border-radius: 4px;'>
                        <h3 style='margin: 0 0 12px 0; color: #ffffff; font-size: 14px; font-weight: 500;'>Description</h3>
                        <p style='margin: 0; color: #c0c0c0; line-height: 1.8;'>{g.description or 'No description available.'}</p>
                    </div>
                    
                    <div style='margin-top: 25px; padding-top: 20px; border-top: 1px solid #35354e;'>
                        <p style='margin: 0; font-size: 20px; font-weight: 500; color: #4a9eff;'>{'${:.2f}'.format(g.price_cents/100) if g.price_cents else 'Free'}</p>
                    </div>
                </div>
                """
                self.detail.setHtml(details_html)
        finally:
            db.close()

    def buy_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        title_item = self.table.item(row, 0)
        if not title_item:
            return
        gid = title_item.data(Qt.ItemDataRole.UserRole)
        if not gid:
            return
        db = SessionLocal()
        try:
            stmt = insert(Purchase.__table__).values(user_id=self.user_id, game_id=int(gid))
            self.sql_view.setPlainText(sql_for_statement(stmt))
            db.execute(stmt)
            db.commit()
            QMessageBox.information(self, "Purchased", "Purchase recorded in your library.")
        finally:
            db.close()
