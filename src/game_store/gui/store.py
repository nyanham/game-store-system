from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QComboBox,
    QToolButton,
    QCompleter,
    QSlider,
    QSpinBox,
    QDateEdit,
    QCheckBox,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QPlainTextEdit,
    QMessageBox,
    QLineEdit,
    QFrame,
    QHeaderView,
)
from PySide6.QtCore import Qt, QStringListModel
from PySide6.QtGui import QFont
from ..db.core import SessionLocal, Game, Purchase, sql_for_statement
from ..logging import get_logger
from sqlalchemy import insert, or_, func

logger = get_logger(__name__)

# Infinite scroll settings
ITEMS_PER_BATCH = 20


class StoreWidget(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.current_offset = 0
        self.total_count = 0
        self.search_query = ""
        self._sort_orders = {}
        self.sort_column = 0
        self.sort_order = Qt.SortOrder.AscendingOrder
        self.sort_key = "title"
        self._price_range_max = 0
        self._loading_more = False
        self._displayed_games = []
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
            QListView {
                background-color: #232338;
                border: 1px solid #4a9eff;
                border-radius: 4px;
                color: #ffffff;
                padding: 4px;
                outline: none;
            }
            QListView::item {
                padding: 6px 10px;
                border-radius: 2px;
            }
            QListView::item:hover {
                background-color: #3a3a4e;
            }
            QListView::item:selected {
                background-color: #4a9eff;
                color: #ffffff;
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

        # Advanced filters (collapsible)
        filter_header = QHBoxLayout()
        filter_label = QLabel("Filters")
        filter_label.setObjectName("sectionLabel")
        filter_header.addWidget(filter_label)
        filter_header.addStretch()

        self.filter_toggle = QToolButton()
        self.filter_toggle.setText("Show")
        self.filter_toggle.setCheckable(True)
        self.filter_toggle.setChecked(False)
        self.filter_toggle.clicked.connect(self.toggle_filters)
        filter_header.addWidget(self.filter_toggle)
        main_layout.addLayout(filter_header)

        self.filters_container = QWidget()
        filters_layout = QGridLayout()
        filters_layout.setHorizontalSpacing(12)
        filters_layout.setVerticalSpacing(8)

        # Price range sliders
        self.price_min_slider = QSlider(Qt.Orientation.Horizontal)
        self.price_max_slider = QSlider(Qt.Orientation.Horizontal)
        self.price_min_slider.setMinimum(0)
        self.price_max_slider.setMinimum(0)
        self.price_min_slider.valueChanged.connect(self.on_price_slider_changed)
        self.price_max_slider.valueChanged.connect(self.on_price_slider_changed)

        self.price_min_label = QLabel("Min $0")
        self.price_max_label = QLabel("Max $0")

        price_min_row = QHBoxLayout()
        price_min_row.addWidget(self.price_min_label)
        price_min_row.addWidget(self.price_min_slider)

        price_max_row = QHBoxLayout()
        price_max_row.addWidget(self.price_max_label)
        price_max_row.addWidget(self.price_max_slider)

        # Release date range
        self.release_filter_enabled = QCheckBox("Filter by release date")
        self.release_from_date = QDateEdit()
        self.release_from_date.setCalendarPopup(True)
        self.release_from_date.setDisplayFormat("yyyy-MM-dd")
        self.release_to_date = QDateEdit()
        self.release_to_date.setCalendarPopup(True)
        self.release_to_date.setDisplayFormat("yyyy-MM-dd")

        # Categories/Genres chips
        self.category_search_input = QLineEdit()
        self.category_search_input.setPlaceholderText("Search categories...")
        self.genre_search_input = QLineEdit()
        self.genre_search_input.setPlaceholderText("Search genres...")

        self.categories_chip_area = QScrollArea()
        self.categories_chip_area.setWidgetResizable(True)
        self.categories_chip_area.setFixedHeight(70)
        self.categories_chip_widget = QWidget()
        self.categories_chip_layout = QGridLayout()
        self.categories_chip_layout.setHorizontalSpacing(6)
        self.categories_chip_layout.setVerticalSpacing(6)
        self.categories_chip_widget.setLayout(self.categories_chip_layout)
        self.categories_chip_area.setWidget(self.categories_chip_widget)

        self.genres_chip_area = QScrollArea()
        self.genres_chip_area.setWidgetResizable(True)
        self.genres_chip_area.setFixedHeight(70)
        self.genres_chip_widget = QWidget()
        self.genres_chip_layout = QGridLayout()
        self.genres_chip_layout.setHorizontalSpacing(6)
        self.genres_chip_layout.setVerticalSpacing(6)
        self.genres_chip_widget.setLayout(self.genres_chip_layout)
        self.genres_chip_area.setWidget(self.genres_chip_widget)

        # Recommendations + sort
        self.min_recs_input = QSpinBox()
        self.min_recs_input.setRange(0, 1000000)
        self.min_recs_input.setPrefix("Min recs: ")

        self.sort_combo = QComboBox()
        self.sort_combo.addItem("Title", "title")
        self.sort_combo.addItem("Price", "price")
        self.sort_combo.addItem("Developer", "developer")
        self.sort_combo.addItem("Release Date", "release_date")
        self.sort_combo.addItem("Recommendations", "recommendations")

        self.order_combo = QComboBox()
        self.order_combo.addItem("Ascending", Qt.SortOrder.AscendingOrder)
        self.order_combo.addItem("Descending", Qt.SortOrder.DescendingOrder)

        apply_btn = QPushButton("Apply Filters")
        apply_btn.clicked.connect(self.apply_filters)
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear_filters)

        filters_layout.addLayout(price_min_row, 0, 0)
        filters_layout.addLayout(price_max_row, 0, 1)
        filters_layout.addWidget(self.release_filter_enabled, 0, 2)
        filters_layout.addWidget(self.release_from_date, 0, 3)
        filters_layout.addWidget(self.release_to_date, 0, 4)
        filters_layout.addWidget(QLabel("Categories"), 1, 0)
        filters_layout.addWidget(self.category_search_input, 1, 1)
        filters_layout.addWidget(self.categories_chip_area, 2, 0, 1, 2)
        filters_layout.addWidget(QLabel("Genres"), 1, 2)
        filters_layout.addWidget(self.genre_search_input, 1, 3)
        filters_layout.addWidget(self.genres_chip_area, 2, 2, 1, 2)
        filters_layout.addWidget(self.min_recs_input, 1, 4)
        filters_layout.addWidget(self.sort_combo, 2, 4)
        filters_layout.addWidget(self.order_combo, 2, 5)
        filters_layout.addWidget(apply_btn, 0, 5)
        filters_layout.addWidget(clear_btn, 1, 5)

        self.filters_container.setLayout(filters_layout)
        self.filters_container.setVisible(False)
        main_layout.addWidget(self.filters_container)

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
        self.table.verticalScrollBar().valueChanged.connect(self._on_scroll)
        left_panel.addWidget(self.table, stretch=1)

        # Status label for infinite scroll
        self.status_label = QLabel("Loading...")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #808080; font-size: 12px; padding: 4px;")
        left_panel.addWidget(self.status_label)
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

    def apply_filters(self):
        self.sort_key = self.sort_combo.currentData()
        self.sort_order = self.order_combo.currentData()
        self._reset_and_refresh()

    def clear_filters(self):
        self.price_min_slider.setValue(0)
        self.price_max_slider.setValue(self._price_range_max)
        self.release_filter_enabled.setChecked(False)
        self.release_from_date.setDate(self.release_from_date.minimumDate())
        self.release_to_date.setDate(self.release_to_date.minimumDate())
        self._clear_chip_layout(self.categories_chip_layout, self.category_buttons)
        self._clear_chip_layout(self.genres_chip_layout, self.genre_buttons)
        self.category_search_input.clear()
        self.genre_search_input.clear()
        self.min_recs_input.setValue(0)
        self.sort_combo.setCurrentIndex(0)
        self.order_combo.setCurrentIndex(0)
        self.sort_key = "title"
        self.sort_order = Qt.SortOrder.AscendingOrder
        self.current_page = 1
        self.refresh()
        self.table.scrollToTop()

    def toggle_filters(self):
        is_open = self.filter_toggle.isChecked()
        self.filters_container.setVisible(is_open)
        self.filter_toggle.setText("Hide" if is_open else "Show")

    def on_price_slider_changed(self):
        min_val = self.price_min_slider.value()
        max_val = self.price_max_slider.value()
        if min_val > max_val:
            if self.sender() == self.price_min_slider:
                self.price_max_slider.setValue(min_val)
                max_val = min_val
            else:
                self.price_min_slider.setValue(max_val)
                min_val = max_val
        self.price_min_label.setText(f"Min ${min_val}")
        self.price_max_label.setText(f"Max ${max_val}")

    def _split_multi_values(self, raw_value: str):
        if not raw_value:
            return []
        normalized = raw_value.replace(";", ",")
        return [v.strip() for v in normalized.split(",") if v.strip()]

    def _setup_completer(self, items, input_widget, on_selected):
        model = QStringListModel(items)
        completer = QCompleter(items, self)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        completer.setMaxVisibleItems(12)
        
        # Style the popup explicitly
        popup = completer.popup()
        popup.setStyleSheet("""
            QListView {
                background-color: #232338;
                border: 1px solid #4a9eff;
                border-radius: 4px;
                color: #ffffff;
                padding: 4px;
                outline: none;
            }
            QListView::item {
                padding: 6px 10px;
                border-radius: 2px;
            }
            QListView::item:hover {
                background-color: #3a3a4e;
            }
            QListView::item:selected {
                background-color: #4a9eff;
                color: #ffffff;
            }
        """)
        
        input_widget.setCompleter(completer)
        completer.activated.connect(on_selected)
        
        # Show all items when empty, filter when typing
        def on_text_changed(text):
            if not text:
                completer.setCompletionPrefix("")
            completer.complete()
        
        input_widget.textEdited.connect(on_text_changed)
        
        # Show dropdown when input gets focus
        original_focus_in = input_widget.focusInEvent
        def focus_in_handler(event):
            original_focus_in(event)
            completer.setCompletionPrefix(input_widget.text())
            completer.complete()
        input_widget.focusInEvent = focus_in_handler
        
        return completer


    def _add_chip_button(self, layout, buttons, text):
        for btn in buttons:
            if btn.text().lower() == text.lower():
                btn.setChecked(True)
                return
        btn = QToolButton()
        btn.setText(text)
        btn.setCheckable(True)
        btn.setChecked(True)
        btn.setStyleSheet(
            "QToolButton { background-color: #2a2a3e; color: #ffffff; border: 1px solid #35354e; border-radius: 12px; padding: 4px 10px; }"
            "QToolButton:checked { background-color: #4a9eff; border: 1px solid #4a9eff; }"
        )
        btn.toggled.connect(
            lambda checked, b=btn: self._on_chip_toggled(checked, b, buttons, layout)
        )
        row = len(buttons) // 4
        col = len(buttons) % 4
        layout.addWidget(btn, row, col)
        buttons.append(btn)

    def _on_chip_toggled(self, checked, btn, buttons, layout):
        if checked:
            return
        layout.removeWidget(btn)
        if btn in buttons:
            buttons.remove(btn)
        btn.deleteLater()

    def _clear_chip_layout(self, layout, buttons):
        for btn in list(buttons):
            layout.removeWidget(btn)
            btn.deleteLater()
        buttons.clear()

    def _load_filter_chips(self, db):
        # Populate category and genre chips once
        if hasattr(self, "category_buttons") and hasattr(self, "genre_buttons"):
            return

        self.category_buttons = []
        self.genre_buttons = []

        categories_set = set()
        genres_set = set()
        rows = db.query(Game.categories, Game.genres).all()
        for cat, gen in rows:
            if cat:
                categories_set.update(self._split_multi_values(cat))
            if gen:
                genres_set.update(self._split_multi_values(gen))

        self.all_categories = sorted(categories_set)
        self.all_genres = sorted(genres_set)

        self.category_completer = self._setup_completer(
            self.all_categories,
            self.category_search_input,
            self.on_category_selected,
        )
        self.genre_completer = self._setup_completer(
            self.all_genres,
            self.genre_search_input,
            self.on_genre_selected,
        )


    def on_category_selected(self, text):
        if not text:
            return
        self._add_chip_button(self.categories_chip_layout, self.category_buttons, text)
        self.category_search_input.clear()

    def on_genre_selected(self, text):
        if not text:
            return
        self._add_chip_button(self.genres_chip_layout, self.genre_buttons, text)
        self.genre_search_input.clear()

    def on_search(self):
        self.search_query = self.search_input.text().strip()
        self._reset_and_refresh()

    def _reset_and_refresh(self):
        """Reset scroll state and refresh from beginning."""
        self.current_offset = 0
        self._displayed_games = []
        self.table.setRowCount(0)
        self.table.scrollToTop()
        self.refresh()

    def _on_scroll(self, value):
        """Handle scroll events for infinite loading."""
        if self._loading_more:
            return
        scrollbar = self.table.verticalScrollBar()
        # Load more when scrolled past 80% of content
        if scrollbar.maximum() > 0:
            scroll_ratio = value / scrollbar.maximum()
            if scroll_ratio > 0.8 and self.current_offset < self.total_count:
                self._load_more()

    def refresh(self):
        db = SessionLocal()
        try:
            self._load_filter_chips(db)
            max_price_cents = db.query(func.max(Game.price_cents)).scalar() or 0
            max_price_dollars = max(0, int(max_price_cents / 100))
            if max_price_dollars != self._price_range_max:
                self._price_range_max = max_price_dollars
                self.price_min_slider.setMaximum(self._price_range_max)
                self.price_max_slider.setMaximum(self._price_range_max)
                self.price_max_slider.setValue(self._price_range_max)
                self.on_price_slider_changed()

            q = self._build_query(db)
            self.total_count = q.count()

            sort_field_map = {
                "title": Game.title,
                "price": Game.price_cents,
                "developer": Game.developer,
                "release_date": Game.release_date,
                "recommendations": Game.recommendations,
            }
            sort_field = sort_field_map.get(self.sort_key, Game.title)
            if self.sort_order == Qt.SortOrder.DescendingOrder:
                q = q.order_by(sort_field.desc())
            else:
                q = q.order_by(sort_field.asc())

            q_batch = q.offset(self.current_offset).limit(ITEMS_PER_BATCH)
            self.sql_view.setPlainText(sql_for_statement(q_batch))

            games = q_batch.all()
            self._append_games_to_table(games)
            self.current_offset += len(games)

            self._update_status_label()

            if self.sort_key in ("title", "price", "developer"):
                sort_column_map = {"title": 0, "price": 1, "developer": 2}
                self.sort_column = sort_column_map[self.sort_key]
                self.table.horizontalHeader().setSortIndicator(
                    self.sort_column, self.sort_order
                )

            self.detail.setHtml(
                "<div style='color: #707070; padding: 20px;'>Select a game to view details</div>"
            )
        finally:
            db.close()

    def _build_query(self, db):
        """Build the filtered query without sorting/pagination."""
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

        min_cents = int(self.price_min_slider.value() * 100)
        max_cents = int(self.price_max_slider.value() * 100)
        if min_cents > 0:
            q = q.filter(Game.price_cents >= min_cents)
        if max_cents > 0:
            q = q.filter(Game.price_cents <= max_cents)

        if self.release_filter_enabled.isChecked():
            release_from = self.release_from_date.date().toString("yyyy-MM-dd")
            release_to = self.release_to_date.date().toString("yyyy-MM-dd")
            q = q.filter(Game.release_date >= release_from)
            q = q.filter(Game.release_date <= release_to)

        selected_categories = [btn.text() for btn in self.category_buttons if btn.isChecked()]
        if selected_categories:
            q = q.filter(or_(*[Game.categories.ilike(f"%{c}%") for c in selected_categories]))

        selected_genres = [btn.text() for btn in self.genre_buttons if btn.isChecked()]
        if selected_genres:
            q = q.filter(or_(*[Game.genres.ilike(f"%{g}%") for g in selected_genres]))

        min_recs = self.min_recs_input.value()
        if min_recs > 0:
            q = q.filter(Game.recommendations >= min_recs)

        return q

    def _append_games_to_table(self, games):
        """Append games to the table (for infinite scroll)."""
        self.table.setSortingEnabled(False)
        start_row = self.table.rowCount()
        self.table.setRowCount(start_row + len(games))
        for i, g in enumerate(games):
            row = start_row + i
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
            self._displayed_games.append(g.appid)
        self.table.setSortingEnabled(False)

    def _update_status_label(self):
        """Update the status label with current count info."""
        displayed = len(self._displayed_games)
        if displayed >= self.total_count:
            self.status_label.setText(f"Showing all {self.total_count} games")
        else:
            self.status_label.setText(f"Showing {displayed} of {self.total_count} games (scroll for more)")

    def _load_more(self):
        """Load more items when scrolling."""
        if self._loading_more or self.current_offset >= self.total_count:
            return
        self._loading_more = True
        self.status_label.setText("Loading more...")
        
        db = SessionLocal()
        try:
            q = self._build_query(db)
            
            sort_field_map = {
                "title": Game.title,
                "price": Game.price_cents,
                "developer": Game.developer,
                "release_date": Game.release_date,
                "recommendations": Game.recommendations,
            }
            sort_field = sort_field_map.get(self.sort_key, Game.title)
            if self.sort_order == Qt.SortOrder.DescendingOrder:
                q = q.order_by(sort_field.desc())
            else:
                q = q.order_by(sort_field.asc())

            q_batch = q.offset(self.current_offset).limit(ITEMS_PER_BATCH)
            self.sql_view.setPlainText(sql_for_statement(q_batch))

            games = q_batch.all()
            self._append_games_to_table(games)
            self.current_offset += len(games)
            self._update_status_label()
        finally:
            db.close()
            self._loading_more = False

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
        sort_column_map = {0: "title", 1: "price", 2: "developer"}
        self.sort_key = sort_column_map.get(column, "title")
        self.sort_combo.setCurrentIndex(
            self.sort_combo.findData(self.sort_key)
        )
        self.order_combo.setCurrentIndex(
            0 if self.sort_order == Qt.SortOrder.AscendingOrder else 1
        )
        self._reset_and_refresh()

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
        logger.debug(f"Purchasing game (appid={gid})")
        db = SessionLocal()
        try:
            stmt = insert(Purchase.__table__).values(user_id=self.user_id, game_id=int(gid))
            self.sql_view.setPlainText(sql_for_statement(stmt))
            db.execute(stmt)
            db.commit()
            logger.info(f"Game purchased: appid={gid}, user_id={self.user_id}")
            QMessageBox.information(self, "Purchased", "Purchase recorded in your library.")
        except Exception as e:
            logger.error(f"Purchase failed: {e}")
            QMessageBox.warning(self, "Error", f"Purchase failed: {e}")
        finally:
            db.close()
