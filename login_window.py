# login_window.py
from PySide6.QtWidgets import QDialog, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon, QPixmap
import os
from users import UserManager
from utils import BASE_DIR, logger

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.user_manager = UserManager()
        self.user_role = None
        self.username_value = None

        self.setWindowTitle("ورود به سامانه")
        self.setFixedSize(420, 380)
        self.setLayoutDirection(Qt.RightToLeft)

        icon_path = os.path.join(BASE_DIR, "tic.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.setStyleSheet("""
            QDialog { background-color: #ffffff; }
            QLabel { color: #000; font-size: 14px; }
            QLineEdit { background: #ffffff; color: #000; padding: 8px; border: 1px solid #888; border-radius: 8px; font-size: 15px; }
            QPushButton { background: #0d6efd; color: white; padding: 10px; border-radius: 8px; font-size: 16px; }
            QPushButton:hover { background: #0b5ed7; }
        """)

        layout = QVBoxLayout()

        logo = QLabel()
        if os.path.exists(icon_path):
            pix = QPixmap(icon_path).scaled(90, 90, Qt.KeepAspectRatio)
            logo.setPixmap(pix)
            logo.setAlignment(Qt.AlignCenter)
            layout.addWidget(logo)

        lbl_u = QLabel("نام کاربری:")
        self.username = QLineEdit()
        self.username.setPlaceholderText("مثال: admin")

        lbl_p = QLabel("رمز عبور:")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setPlaceholderText("رمز عبور را وارد کنید")

        btn = QPushButton("ورود")
        btn.clicked.connect(self.try_login)

        layout.addWidget(lbl_u)
        layout.addWidget(self.username)
        layout.addWidget(lbl_p)
        layout.addWidget(self.password)
        layout.addWidget(btn)
        self.setLayout(layout)

    def try_login(self):
        u = self.username.text().strip()
        p = self.password.text().strip()

        if not u or not p:
            QMessageBox.warning(self, "خطا", "نام کاربری و رمز عبور را وارد کنید")
            return

        ok, role = self.user_manager.authenticate(u, p)
        if ok:
            self.user_role = role
            self.username_value = u
            self.accept()
        else:
            QMessageBox.critical(self, "خطا", "نام کاربری یا رمز عبور اشتباه است")