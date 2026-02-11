# ui/ui_main.py - نسخه نهایی با تمام متدها (بدون خطا)
import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMessageBox, QLineEdit, QProgressDialog, QDialog,
    QTableView, QAbstractItemView, QHeaderView
)
from PySide6.QtCore import Qt, QTimer, QUrl, QSortFilterProxyModel
from PySide6.QtGui import QFont, QPixmap, QIcon, QDesktopServices, QStandardItemModel, QStandardItem

from db import DatabaseManager
from utils import BASE_DIR, now_tehran_str_jalali, REPORTS_DIR, logger, validate_report_input, config
from .dialogs import ReportDialog
from admin_panel import AdminPanel
from exporters import export_to_excel, export_to_pdf
from .stats_dialog import StatsDialog

class DailyReportApp(QMainWindow):
    def __init__(self, role="user", username=""):
        super().__init__()
        self.role = role
        self.username = username
        self.db = DatabaseManager()

        self.setWindowTitle("فرم دفتر گزارش روزانه مرکز نگهداری خوی")
        self.setGeometry(50, 50, 1300, 900)
        self.setLayoutDirection(Qt.RightToLeft)

        icon_path = os.path.join(BASE_DIR, "tic.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # هدر جدول
        self.headers = [
            "نام و نام خانوادگی", "شماره اجازه کار", "تاریخ (شمسی)", "شیفت",
            "نوع گزارش", "توضیحات", "محل اعزام", "مسیر", "id"
        ]
        self.model = QStandardItemModel(0, len(self.headers))
        self.model.setHorizontalHeaderLabels(self.headers)

        self.proxy = QSortFilterProxyModel()
        self.proxy.setSourceModel(self.model)
        self.proxy.setFilterCaseSensitivity(Qt.CaseInsensitive)

        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setSortingEnabled(True)
        self.table.setColumnHidden(8, True)

        header = self.table.horizontalHeader()
        for i in range(len(self.headers) - 1):
            header.setSectionResizeMode(i, QHeaderView.Stretch)

        # هدر بالا
        logo_label = QLabel()
        if os.path.exists(icon_path):
            pix = QPixmap(icon_path).scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(pix)

        title_label = QLabel("فرم دفتر گزارش روزانه مرکز نگهداری خوی")
        title_label.setFont(QFont("B Yekan", 22, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("background:#0d6efd;color:white;padding:10px;border-radius:10px;")

        self.time_label = QLabel()
        self.time_label.setFont(QFont("B Yekan", 14, QFont.Bold))
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setStyleSheet("background:#ffc107;padding:8px;border-radius:10px;")

        top_layout = QHBoxLayout()
        top_layout.addWidget(logo_label)
        top_layout.addWidget(title_label, 2)
        top_layout.addWidget(self.time_label)
        top_widget = QWidget()
        top_widget.setLayout(top_layout)

        # جستجو
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔎 جستجو در همه ستون‌ها...")
        self.search_edit.textChanged.connect(self.proxy.setFilterFixedString)

        search_widget = QWidget()
        search_layout = QHBoxLayout(search_widget)
        search_layout.addWidget(self.search_edit)
        search_layout.addStretch()

        # دکمه‌ها
        self.btn_add = QPushButton("➕ افزودن")
        self.btn_edit = QPushButton("✏️ ویرایش")
        self.btn_delete = QPushButton("❌ حذف")
        self.btn_refresh = QPushButton("🔄 تازه‌سازی")
        self.btn_excel = QPushButton("💾 Excel")
        self.btn_pdf = QPushButton("📑 PDF")
        self.btn_folder = QPushButton("📂 پوشه گزارش‌ها")
        self.btn_admin = QPushButton("👤 مدیریت کاربران")
        self.btn_stats = QPushButton("📊 گزارش‌گیری")
        self.btn_support = QPushButton("📞 تماس با پشتیبانی")

        buttons_layout = QHBoxLayout()
        buttons_layout.addWidget(self.btn_add)
        buttons_layout.addWidget(self.btn_edit)
        buttons_layout.addWidget(self.btn_delete)
        buttons_layout.addWidget(self.btn_refresh)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.btn_excel)
        buttons_layout.addWidget(self.btn_pdf)
        buttons_layout.addWidget(self.btn_folder)
        buttons_layout.addWidget(self.btn_admin)
        buttons_layout.addWidget(self.btn_stats)
        buttons_layout.addWidget(self.btn_support)

        buttons_widget = QWidget()
        buttons_widget.setLayout(buttons_layout)

        # اتصالات
        self.btn_add.clicked.connect(self.add_report)
        self.btn_edit.clicked.connect(self.edit_report)
        self.btn_delete.clicked.connect(self.delete_report)
        self.btn_refresh.clicked.connect(self.load_from_db)
        self.btn_excel.clicked.connect(self.export_excel)
        self.btn_pdf.clicked.connect(self.export_pdf)
        self.btn_folder.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(REPORTS_DIR)))
        self.btn_admin.clicked.connect(self.open_admin_panel)
        self.btn_stats.clicked.connect(self.show_stats_dialog)
        self.btn_support.clicked.connect(self.show_support_info)
        self.table.doubleClicked.connect(self.edit_report)

        # تایمر ساعت
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)

        # چیدمان اصلی
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(top_widget)
        layout.addWidget(search_widget)
        layout.addWidget(self.table)
        layout.addWidget(buttons_widget)
        self.setCentralWidget(central)

        self.apply_role_permissions()
        self.load_from_db()
        self.update_time()

    def load_from_db(self):
        rows = self.db.get_all_reports(limit=config.get("ui", {}).get("max_table_rows", 500))
        self.model.removeRows(0, self.model.rowCount())
        for row in rows:
            items = [
                QStandardItem(row["name"]),
                QStandardItem(row["permit_no"]),
                QStandardItem(row["dt"]),
                QStandardItem(row["shift"]),
                QStandardItem(row["fault"]),
                QStandardItem(row["desc"]),
                QStandardItem(row["location"]),
                QStandardItem(row["route"]),
                QStandardItem(str(row["id"]))
            ]
            for item in items:
                item.setEditable(False)
            self.model.appendRow(items)

    def show_stats_dialog(self):
        dlg = StatsDialog(self.db, self)
        dlg.exec()

    def add_report(self):
        dlg = ReportDialog(self)
        if dlg.exec() != QDialog.Accepted:
            return

        data = dlg.get_data()
        dt = now_tehran_str_jalali().split("  ")[0]

        ok, msg = validate_report_input(data["name"], data["shift"], data["fault"], data["desc"], data["permit_no"], data["location"], data["route"])
        if not ok:
            QMessageBox.warning(self, "خطا", msg)
            return

        self.db.add_report(data["name"], data["shift"], data["fault"], data["desc"], data["permit_no"], data["location"], data["route"], dt)
        self.load_from_db()
        QMessageBox.information(self, "موفق", "گزارش با موفقیت اضافه شد")

    def edit_report(self):
        if self.role != "admin":
            QMessageBox.warning(self, "دسترسی", "فقط مدیر می‌تواند ویرایش کند")
            return

        indexes = self.table.selectionModel().selectedRows()
        if not indexes:
            QMessageBox.warning(self, "انتخاب", "یک گزارش انتخاب کنید")
            return

        src_row = self.proxy.mapToSource(indexes[0]).row()
        report_id = int(self.model.item(src_row, 8).text())
        data = self.db.get_report_by_id(report_id)

        dlg = ReportDialog(self, edit_mode=True, data=data)
        if dlg.exec() != QDialog.Accepted:
            return

        new_data = dlg.get_data()

        ok, msg = validate_report_input(new_data["name"], new_data["shift"], new_data["fault"], new_data["desc"], new_data["permit_no"], new_data["location"], new_data["route"])
        if not ok:
            QMessageBox.warning(self, "خطا", msg)
            return

        self.db.update_report(report_id, new_data["name"], new_data["shift"], new_data["fault"], new_data["desc"], new_data["permit_no"], new_data["location"], new_data["route"])
        self.load_from_db()
        QMessageBox.information(self, "موفق", "گزارش با موفقیت ویرایش شد")

    def delete_report(self):
        if self.role != "admin":
            QMessageBox.warning(self, "دسترسی", "فقط مدیر می‌تواند حذف کند")
            return

        indexes = self.table.selectionModel().selectedRows()
        if not indexes:
            QMessageBox.warning(self, "انتخاب", "حداقل یک گزارش انتخاب کنید")
            return

        reply = QMessageBox.question(self, "تأیید", f"آیا از حذف {len(indexes)} گزارش مطمئن هستید؟")
        if reply != QMessageBox.Yes:
            return

        ids = [int(self.model.item(self.proxy.mapToSource(idx).row(), 8).text()) for idx in indexes]
        self.db.delete_reports(ids)
        self.load_from_db()
        QMessageBox.information(self, "حذف", "گزارش(ها) با موفقیت حذف شد")

    def export_excel(self):
        rows = self.db.get_all_reports()
        progress = QProgressDialog("در حال ساخت Excel...", "لغو", 0, len(rows), self)
        progress.setWindowModality(Qt.WindowModal)
        try:
            filename = export_to_excel(rows, progress=progress)
            progress.setValue(len(rows))
            QMessageBox.information(self, "Excel", f"فایل Excel ساخته شد:\n{os.path.basename(filename)}")
        except Exception as e:
            progress.cancel()
            logger.error(f"Excel export failed: {e}")
            QMessageBox.critical(self, "خطا", str(e))

    def export_pdf(self):
        rows = self.db.get_all_reports()
        progress = QProgressDialog("در حال ساخت PDF...", "لغو", 0, len(rows), self)
        progress.setWindowModality(Qt.WindowModal)
        try:
            filename = export_to_pdf(rows, progress=progress)
            progress.setValue(len(rows))
            QMessageBox.information(self, "PDF", f"فایل PDF ساخته شد:\n{os.path.basename(filename)}")
        except Exception as e:
            progress.cancel()
            logger.error(f"PDF export failed: {e}")
            QMessageBox.critical(self, "خطا", str(e))

    def show_support_info(self):
        QMessageBox.information(self, "تماس با پشتیبانی",
                                "تماس با پشتیبانی\n\n"
                                "شماره تماس: 09145230885\n"
                                "ایمیل: milad.m2081@gmail.com\n\n"
                                "توسعه‌دهنده: میلاد ماکوئی‌زاده")

    def open_admin_panel(self):
        if self.role != "admin":
            QMessageBox.warning(self, "دسترسی", "فقط مدیر اجازه ورود دارد")
            return
        AdminPanel().exec()

    def update_time(self):
        self.time_label.setText(now_tehran_str_jalali())

    def apply_role_permissions(self):
        is_admin = self.role == "admin"
        self.btn_edit.setEnabled(is_admin)
        self.btn_delete.setEnabled(is_admin)
        self.btn_admin.setEnabled(is_admin)

        if not is_admin:
            self.btn_edit.setStyleSheet("background:#ccc;color:#666;")
            self.btn_delete.setStyleSheet("background:#ccc;color:#666;")
            self.btn_admin.setStyleSheet("background:#ccc;color:#666;")
            try:
                self.table.doubleClicked.disconnect()
            except:
                pass
        else:
            self.table.doubleClicked.connect(self.edit_report)

    def closeEvent(self, event):
        self.db.close()
        logger.info(f"برنامه توسط {self.username} ({self.role}) بسته شد")
        super().closeEvent(event)