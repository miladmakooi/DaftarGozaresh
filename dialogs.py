# ui/dialogs.py - دیالوگ افزودن/ویرایش (توضیحات راست به چپ)
from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QTextEdit, QComboBox, QDialogButtonBox, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from utils import config

class ReportDialog(QDialog):
    def __init__(self, parent=None, edit_mode=False, data=None):
        super().__init__(parent)
        self.setWindowTitle("ویرایش گزارش" if edit_mode else "افزودن گزارش")
        self.setLayoutDirection(Qt.RightToLeft)
        self.setMinimumWidth(550)

        self.name_combo = QComboBox()
        self.name_combo.setEditable(True)
        self.name_combo.addItems(config.get("workers", []))

        self.permit_edit = QLineEdit()
        self.permit_edit.setPlaceholderText("شماره اجازه کار")

        self.shift_cb = QComboBox()
        self.shift_cb.addItems(config.get("shifts", []))

        self.fault_cb = QComboBox()
        self.fault_cb.addItems(config.get("fault_types", []))
        self.fault_cb.currentTextChanged.connect(self.on_fault_changed)

        self.fault_custom = QLineEdit()
        self.fault_custom.setPlaceholderText("توضیحات دلخواه وارد کنید")
        self.fault_custom.setVisible(False)

        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("توضیحات اضافی (اختیاری)")
        self.desc_edit.setLayoutDirection(Qt.RightToLeft)
        self.desc_edit.setAlignment(Qt.AlignRight)
        self.desc_edit.setStyleSheet("direction: rtl; text-align: right;")  # از راست تایپ و راست‌چین

        self.loc_cb = QComboBox()
        self.loc_cb.addItems(list(config.get("locations", {}).keys()))

        self.route_cb = QComboBox()
        self.route_cb.addItems(config.get("routes", []))

        form = QFormLayout()
        form.addRow("نام و نام خانوادگی:", self.name_combo)
        form.addRow("شماره اجازه کار:", self.permit_edit)
        form.addRow("شیفت:", self.shift_cb)
        form.addRow("نوع گزارش:", self.fault_cb)
        form.addRow("توضیحات سفارشی:", self.fault_custom)
        form.addRow("توضیحات:", self.desc_edit)
        form.addRow("محل اعزام:", self.loc_cb)
        form.addRow("مسیر:", self.route_cb)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

        if edit_mode and data:
            self.name_combo.setCurrentText(data.get("name", ""))
            self.permit_edit.setText(data.get("permit_no", ""))
            self.shift_cb.setCurrentText(data.get("shift", ""))
            self.loc_cb.setCurrentText(data.get("location", ""))
            self.route_cb.setCurrentText(data.get("route", ""))
            self.desc_edit.setPlainText(data.get("desc", ""))

            fault = data.get("fault", "")
            if fault in config.get("fault_types", []):
                self.fault_cb.setCurrentText(fault)
            else:
                self.fault_cb.setCurrentText("سایر توضیحات")
                self.fault_custom.setText(fault)
                self.fault_custom.setVisible(True)

    def on_fault_changed(self, text):
        self.fault_custom.setVisible(text == "سایر توضیحات")
        if text != "سایر توضیحات":
            self.fault_custom.clear()

    def get_data(self):
        fault = self.fault_custom.text() if self.fault_cb.currentText() == "سایر توضیحات" else self.fault_cb.currentText()
        return {
            "name": self.name_combo.currentText(),
            "permit_no": self.permit_edit.text().strip(),
            "shift": self.shift_cb.currentText(),
            "fault": fault,
            "desc": self.desc_edit.toPlainText(),
            "location": self.loc_cb.currentText(),
            "route": self.route_cb.currentText()
        }