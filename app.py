# app.py - نسخه نهایی (رفع بسته شدن برنامه بعد از لاگین موفق)
import sys
from PySide6.QtWidgets import QApplication, QDialog
from login_window import LoginWindow
from ui.ui_main import DailyReportApp
from utils import logger

def main():
    app = QApplication(sys.argv)

    login = LoginWindow()
    result = login.exec()

    # چک درست نتیجه لاگین
    if result != QDialog.Accepted:
        logger.info("Login cancelled or failed")
        sys.exit(0)  # بسته شدن نرمال

    # دریافت نقش و نام کاربری
    role = getattr(login, "user_role", None)
    username = getattr(login, "username_value", "")

    if not role:
        logger.error("Role not retrieved after login")
        QMessageBox.critical(None, "خطا", "نقش کاربر دریافت نشد. برنامه بسته می‌شود.")
        sys.exit(1)

    # اجرای برنامه اصلی
    window = DailyReportApp(role=role, username=username)
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.exception("Application crashed on startup")
        sys.exit(1)