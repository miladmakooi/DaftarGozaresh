# ui/stats_dialog.py - پنجره گزارش‌گیری (نام توسعه‌دهنده تغییر کرد)
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
import jdatetime
from collections import Counter

class StatsDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("گزارش‌گیری ماه جاری")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setFixedSize(450, 400)
        self.setStyleSheet("background-color: #f9f9f9;")

        layout = QVBoxLayout(self)

        # عنوان
        title = QLabel("گزارش‌گیری ماه جاری")
        title.setFont(QFont("B Yekan", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #0d6efd; padding: 10px;")
        layout.addWidget(title)

        # آمارها
        self.stats_labels = {}

        stats_list = [
            "کل گزارش‌های ماه جاری",
            "بیشترین ثبت‌کننده",
            "اجازه کار (عدد)",
            "محلی",
            "رفع خرابی",
            "دستور مداری"
        ]

        for stat in stats_list:
            lbl = QLabel(stat + ": در حال محاسبه...")
            lbl.setFont(QFont("B Yekan", 16))
            lbl.setStyleSheet("color: #333; padding: 8px;")
            self.stats_labels[stat] = lbl
            layout.addWidget(lbl)

        layout.addStretch()

        # دکمه بستن
        btn_close = QPushButton("بستن")
        btn_close.setFont(QFont("B Yekan", 14))
        btn_close.setStyleSheet("background: #0d6efd; color: white; padding: 10px; border-radius: 8px; min-width: 100px;")
        btn_close.clicked.connect(self.close)
        layout.addWidget(btn_close, alignment=Qt.AlignCenter)

        self.update_stats()

    def update_stats(self):
        rows = self.db.get_all_reports()
        month_prefix = self.get_current_month_prefix()

        total = ejaze = mahalli = rav = dastur = 0
        user_counts = Counter()

        for row in rows:
            if row["dt"].startswith(month_prefix):
                total += 1
                user_counts[row["name"]] += 1

                permit = row["permit_no"].strip().lower()

                if permit.isdigit():
                    ejaze += 1
                elif "محلی" in permit:
                    mahalli += 1
                elif "رفع خرابی" in permit:
                    rav += 1
                elif "دستور مداری" in permit:
                    dastur += 1

        top_user = user_counts.most_common(1)
        top_user_text = f"{top_user[0][0]} ({top_user[0][1]})" if top_user else "هیچ‌کس (0)"

        self.stats_labels["کل گزارش‌های ماه جاری"].setText(f"کل گزارش‌های ماه جاری: {total}")
        self.stats_labels["بیشترین ثبت‌کننده"].setText(f"بیشترین ثبت‌کننده: {top_user_text}")
        self.stats_labels["اجازه کار (عدد)"].setText(f"اجازه کار (عدد): {ejaze}")
        self.stats_labels["محلی"].setText(f"محلی: {mahalli}")
        self.stats_labels["رفع خرابی"].setText(f"رفع خرابی: {rav}")
        self.stats_labels["دستور مداری"].setText(f"دستور مداری: {dastur}")

    def get_current_month_prefix(self):
        now = jdatetime.datetime.now()
        return f"{now.year}/{now.month:02d}/"