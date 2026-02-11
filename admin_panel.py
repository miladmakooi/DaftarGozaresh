# admin_panel.py - با دیالوگ تغییر رمز سفارشی و زیبا
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTableWidget,
    QTableWidgetItem, QPushButton, QMessageBox, QComboBox, QHeaderView,
    QAbstractItemView, QWidget
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon
from users import UserManager
import os
from utils import BASE_DIR, logger
from ui.dialogs import ReportDialog

class ChangePasswordDialog(QDialog):
    def __init__(self, username, parent=None):
        super().__init__(parent)
        self.username = username
        self.setWindowTitle("تغییر رمز عبور")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setFixedSize(380, 220)

        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #000;
                font-size: 14px;
            }
            QLineEdit {
                background: #f2f2f2;
                color: #000;
                padding: 8px;
                border: 1px solid #bfbfbf;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0d6efd;
                color: white;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            QPushButton#cancel {
                background-color: #dc3545;
            }
            QPushButton#cancel:hover {
                background-color: #b02a37;
            }
        """)

        layout = QVBoxLayout(self)

        lbl_title = QLabel(f"تغییر رمز عبور برای: <b>{username}</b>")
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)

        lbl_old = QLabel("رمز عبور فعلی:")
        self.old_pass = QLineEdit()
        self.old_pass.setEchoMode(QLineEdit.Password)
        self.old_pass.setPlaceholderText("رمز فعلی را وارد کنید")

        lbl_new = QLabel("رمز عبور جدید:")
        self.new_pass = QLineEdit()
        self.new_pass.setEchoMode(QLineEdit.Password)
        self.new_pass.setPlaceholderText("رمز جدید (حداقل ۴ کاراکتر)")

        layout.addWidget(lbl_old)
        layout.addWidget(self.old_pass)
        layout.addWidget(lbl_new)
        layout.addWidget(self.new_pass)

        btns = QHBoxLayout()
        btn_ok = QPushButton("تأیید")
        btn_cancel = QPushButton("لغو")
        btn_cancel.setObjectName("cancel")

        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)

        btns.addStretch()
        btns.addWidget(btn_ok)
        btns.addWidget(btn_cancel)

        layout.addLayout(btns)

class AdminPanel(QDialog):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("پنل مدیریت کاربران")
        self.setMinimumSize(650, 520)
        self.setLayoutDirection(Qt.RightToLeft)

        icon_path = os.path.join(BASE_DIR, "tic.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
                color: #000000;
                font-family: 'B Yekan';
                font-size: 14px;
            }
            QLabel {
                color: #000000;
            }
            QLineEdit {
                background: #f2f2f2;
                color: #000000;
                border: 1px solid #bfbfbf;
                padding: 6px;
                border-radius: 6px;
            }
            QComboBox {
                background: #f2f2f2;
                color: #000000;
                border: 1px solid #bfbfbf;
                padding: 6px;
                border-radius: 6px;
            }
            QComboBox QAbstractItemView {
                background: white;
                color: black;
                selection-background-color: #0d6efd;
                selection-color: white;
            }
        """)

        self.user_manager = UserManager()

        # عنوان
        title = QLabel("مدیریت کاربران")
        title.setFont(QFont("B Yekan", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            padding: 12px;
            background-color: #0d6efd;
            color: #ffffff;
            border-radius: 8px;
        """)

        # جدول کاربران
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ردیف", "نام کاربری", "نقش"])

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                color: #000000;
                border: 1px solid #cccccc;
                border-radius: 8px;
            }
            QHeaderView::section {
                background-color: #e6e6e6;
                color: #000000;
                padding: 8px;
                font-weight: bold;
            }
            QTableWidget::item:selected {
                background-color: #0d6efd;
                color: white;
            }
        """)

        # فرم ورودی
        lbl_user = QLabel("نام کاربری:")
        self.user_edit = QLineEdit()

        lbl_pass = QLabel("رمز عبور:")
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)

        lbl_role = QLabel("نقش:")
        self.role_edit = QComboBox()
        self.role_edit.addItems(["user", "admin"])

        form = QVBoxLayout()
        form.addWidget(lbl_user)
        form.addWidget(self.user_edit)
        form.addWidget(lbl_pass)
        form.addWidget(self.pass_edit)
        form.addWidget(lbl_role)
        form.addWidget(self.role_edit)

        # دکمه‌ها
        btn_add = QPushButton("➕ افزودن")
        btn_delete = QPushButton("❌ حذف")
        btn_change_pass = QPushButton("🔑 تغییر رمز")
        btn_refresh = QPushButton("🔄 تازه‌سازی")

        btn_add.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)

        btn_delete.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #b02a37; }
        """)

        btn_change_pass.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: black;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #e0a800; }
        """)

        btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #198754;
                color: white;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #157347; }
        """)

        btn_add.clicked.connect(self.add_user)
        btn_delete.clicked.connect(self.delete_user)
        btn_change_pass.clicked.connect(self.change_password)
        btn_refresh.clicked.connect(self.load_users)

        btns = QHBoxLayout()
        btns.addWidget(btn_add)
        btns.addWidget(btn_delete)
        btns.addWidget(btn_change_pass)
        btns.addStretch()
        btns.addWidget(btn_refresh)

        # چیدمان اصلی
        main = QVBoxLayout(self)
        main.addWidget(title)
        main.addWidget(self.table)
        main.addLayout(form)
        main.addLayout(btns)

        self.load_users()

    def load_users(self):
        users = self.user_manager.get_all_users()
        self.table.setRowCount(len(users))

        for i, u in enumerate(users):
            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.table.setItem(i, 1, QTableWidgetItem(u["username"]))
            self.table.setItem(i, 2, QTableWidgetItem(u["role"]))

    def add_user(self):
        username = self.user_edit.text().strip()
        password = self.pass_edit.text().strip()
        role = self.role_edit.currentText()

        if not username or not password:
            self.show_msg("خطا", "نام کاربری و رمز عبور را وارد کنید.")
            return

        ok, msg = self.user_manager.add_user(username, password, role)
        if not ok:
            self.show_msg("خطا", msg)
        else:
            self.show_msg("موفق", "کاربر با موفقیت اضافه شد.")
            self.user_edit.clear()
            self.pass_edit.clear()
            self.role_edit.setCurrentIndex(0)
            self.load_users()

    def delete_user(self):
        row = self.table.currentRow()
        if row < 0:
            self.show_msg("خطا", "یک کاربر را انتخاب کنید.")
            return

        username = self.table.item(row, 1).text()

        ok, msg = self.user_manager.delete_user(username)
        if not ok:
            self.show_msg("خطا", msg)
        else:
            self.show_msg("حذف شد", msg)
            self.load_users()

    def change_password(self):
        row = self.table.currentRow()
        if row < 0:
            self.show_msg("خطا", "یک کاربر را انتخاب کنید.")
            return

        username = self.table.item(row, 1).text()

        dlg = ChangePasswordDialog(username, self)
        if dlg.exec() != QDialog.Accepted:
            return

        old_pass = dlg.old_pass.text()
        new_pass = dlg.new_pass.text()

        if len(new_pass) < 4:
            self.show_msg("خطا", "رمز عبور جدید باید حداقل ۴ کاراکتر باشد")
            return

        ok, msg = self.user_manager.change_password(username, old_pass, new_pass)
        self.show_msg("نتیجه" if ok else "خطا", msg)

    def show_msg(self, title, message):
        msg = QMessageBox(self)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Information if "موفق" in title or "حذف شد" in title or "نتیجه" in title else QMessageBox.Warning)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #ffffff;
                color: #000000;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0d6efd;
                color: white;
                padding: 6px 14px;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #0b5ed7; }
        """)
        msg.exec()