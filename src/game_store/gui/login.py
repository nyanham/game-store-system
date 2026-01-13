from PySide6.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
from PySide6.QtCore import Slot
from ..auth.core import authenticate, create_user


class LoginWidget(QWidget):
    def __init__(self, switch_to_store):
        super().__init__()
        self.switch_to_store = switch_to_store
        self.setup()

    def setup(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Identifier (username/email/phone):"))
        self.identifier = QLineEdit()
        layout.addWidget(self.identifier)
        layout.addWidget(QLabel("Password:"))
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password)

        btns = QHBoxLayout()
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.on_login)
        btns.addWidget(login_btn)
        register_btn = QPushButton("Create Account")
        register_btn.clicked.connect(self.on_create)
        btns.addWidget(register_btn)
        layout.addLayout(btns)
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
