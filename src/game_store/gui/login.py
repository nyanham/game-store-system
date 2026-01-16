from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
from PySide6.QtCore import Slot, Qt
from PySide6.QtGui import QFont
from ..auth.core import authenticate, create_user


class LoginWidget(QWidget):
    def __init__(self, switch_to_store):
        super().__init__()
        self.switch_to_store = switch_to_store
        self.setup()

    def setup(self):
        # Modern styling with better colors and spacing
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
                color: #eee;
            }
            QLabel {
                color: #e0e0e0;
                font-size: 13px;
                font-weight: 500;
                padding: 4px 0;
            }
            QLineEdit {
                background-color: #2a2a3e;
                border: 2px solid #3a3a5e;
                border-radius: 8px;
                padding: 12px 16px;
                color: #ffffff;
                font-size: 14px;
                min-height: 20px;
            }
            QLineEdit:focus {
                border: 2px solid #4a9eff;
                background-color: #32324e;
            }
            QLineEdit:hover {
                border: 2px solid #5a5a7e;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #4a9eff, stop:1 #2e7ed8);
                border: none;
                border-radius: 8px;
                padding: 14px 28px;
                color: white;
                font-size: 14px;
                font-weight: 600;
                min-width: 120px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5aafff, stop:1 #3e8ee8);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #3a8eef, stop:1 #1e6ec8);
            }
            QPushButton#registerBtn {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6a5acd, stop:1 #483d8b);
            }
            QPushButton#registerBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7a6add, stop:1 #584d9b);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(60, 80, 60, 80)
        layout.setSpacing(16)
        
        # Title
        title = QLabel("Game Store")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(28)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #ffffff; margin-bottom: 10px; font-size: 28px; letter-spacing: 2px;")
        layout.addWidget(title)
        
        subtitle = QLabel("Welcome back! Please login to continue")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #b0b0b0; font-size: 14px; margin-bottom: 30px;")
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Identifier field
        id_label = QLabel("Username / Email / Phone")
        layout.addWidget(id_label)
        self.identifier = QLineEdit()
        self.identifier.setPlaceholderText("Enter your identifier...")
        layout.addWidget(self.identifier)
        
        layout.addSpacing(10)
        
        # Password field
        pw_label = QLabel("Password")
        layout.addWidget(pw_label)
        self.password = QLineEdit()
        self.password.setPlaceholderText("Enter your password...")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.returnPressed.connect(self.on_login)
        layout.addWidget(self.password)
        
        layout.addSpacing(20)

        # Buttons
        btns = QHBoxLayout()
        btns.setSpacing(12)
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.on_login)
        btns.addWidget(login_btn)
        register_btn = QPushButton("Create Account")
        register_btn.setObjectName("registerBtn")
        register_btn.clicked.connect(self.on_create)
        btns.addWidget(register_btn)
        layout.addLayout(btns)
        
        layout.addStretch()
        self.setLayout(layout)

    @Slot()
    def on_login(self):
        ident = self.identifier.text().strip()
        pw = self.password.text()
        user = authenticate(ident, pw)
        if not user:
            QMessageBox.warning(self, "Login failed", "Invalid credentials")
            return
        self.switch_to_store(user.id)

    @Slot()
    def on_create(self):
        ident = self.identifier.text().strip()
        pw = self.password.text()
        if not ident or not pw:
            QMessageBox.warning(self, "Input required", "Please provide identifier and password")
            return
        user = create_user(username=ident, password=pw, email=None)
        QMessageBox.information(self, "Created", f"User {user.username} created. You can login now.")
