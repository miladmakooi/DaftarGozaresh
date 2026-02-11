# stats_panel.py - نسخه بهبود یافته ظاهر
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QFrame
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
import jdatetime

class StatsPanel(QFrame):  # به QFrame تغییر دادم برای border
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.Box | QFrame.Raised)
        self.setLineWidth(2)
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f0f4f8, stop:1 #e3eaf2);
                border: 2px solid #0d6efd;
                border-radius: 12px;
                padding: 10px;
                margin: 5px;
            }
        """)

        self.layout = QHBoxLayout(self)
        self.layout.addStretch()

        title = QLabel("📊 آمار ماه جاری")
        title.setFont(QFont("B Yekan", 16, QFont.Bold))
        title.setStyleSheet("color: #0d6efd; padding: 8px;")

        self.lbl_total = QLabel("کل گزارش‌ها: 0")
        self.lbl_total.setFont(QFont("B Yekan", 13, QFont.Bold))
        self.lbl_total.setStyleSheet("background:#e3f2fd; color:#0d6efd; padding:12px 20px; border-radius:10px; margin:4px;")

        self.lbl_rav = QLabel("رفع خرابی: 0")
        self.lbl_rav.setFont(QFont("B Yekan", 13, QFont.Bold))
        self.lbl_rav.setStyleSheet("background:#d4edda; color:#155724; padding:12px 20px; border-radius:10px; margin:4px;")

        self.lbl_mahalli = QLabel("محلی: 0")
        self.lbl_mahalli.setFont(QFont("B Yekan", 13, QFont.Bold))
        self.lbl_mahalli.setStyleSheet("background:#fff3cd; color:#856404; padding:12px 20px; border-radius:10px; margin:4px;")

        self.lbl_dastur = QLabel("دستور مداری: 0")
        self.lbl_dastur.setFont(QFont("B Yekan", 13, QFont.Bold))
        self.lbl_dastur.setStyleSheet("background:#d1ecf1; color:#0c5460; padding:12px 20px; border-radius:10px; margin:4px;")

        self.lbl_ejaze = QLabel("اجازه کار: 0")
        self.lbl_ejaze.setFont(QFont("B Yekan", 13, QFont.Bold))
        self.lbl_ejaze.setStyleSheet("background:#f3e5f5; color:#6f42c1; padding:12px 20px; border-radius:10px; margin:4px;")

        self.layout.addWidget(title)
        self.layout.addWidget(self.lbl_total)
        self.layout.addWidget(self.lbl_rav)
        self.layout.addWidget(self.lbl_mahalli)
        self.layout.addWidget(self.lbl_dastur)
        self.layout.addWidget(self.lbl_ejaze)
        self.layout.addStretch()

    # متدهای update_stats و get_current_month_prefix مثل قبل بدون تغییر
    def update_stats(self, rows, month_prefix):
        total = rav = mahalli = dastur = ejaze = 0

        for row in rows:
            if row["dt"].startswith(month_prefix):
                total += 1
                text = (row["fault"] + " " + row["desc"] + " " + row["permit_no"]).lower()

                if "رفع خرابی" in text:
                    rav += 1
                if "محلی" in text:
                    mahalli += 1
                if "دستور مداری" in text:
                    dastur += 1

                if row["permit_no"].strip().isdigit():
                    ejaze += 1

        self.lbl_total.setText(f"کل گزارش‌ها: {total}")
        self.lbl_rav.setText(f"رفع خرابی: {rav}")
        self.lbl_mahalli.setText(f"محلی: {mahalli}")
        self.lbl_dastur.setText(f"دستور مداری: {dastur}")
        self.lbl_ejaze.setText(f"اجازه کار: {ejaze}")

    def get_current_month_prefix(self):
        now = jdatetime.datetime.now()
        return f"{now.year}/{now.month:02d}/"