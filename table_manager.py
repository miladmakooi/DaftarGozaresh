# ui/table_manager.py - مدیریت جدول (بدون sort برای شماره ترتیب درست)
from PySide6.QtWidgets import QTableView, QAbstractItemView, QHeaderView
from PySide6.QtGui import QStandardItemModel, QStandardItem
from PySide6.QtCore import Qt, QSortFilterProxyModel
from utils import config

class TableManager:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db

        self.headers = [
            "نام و نام خانوادگی", "شماره اجازه کار", "تاریخ (شمسی)", "شیفت",
            "نوع گزارش", "توضیحات", "محل اعزام", "مسیر", "id"
        ]
        self.model = QStandardItemModel(0, len(self.headers))
        self.model.setHorizontalHeaderLabels(self.headers)

        self.proxy = QSortFilterProxyModel()
        self.proxy.setSourceModel(self.model)
        self.proxy.setFilterCaseSensitivity(Qt.CaseInsensitive)

        self.table = QTableView(parent)
        self.table.setModel(self.proxy)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.table.setSortingEnabled(False)  # ← غیرفعال کردن sort برای شماره ترتیب درست
        self.table.setColumnHidden(8, True)

        header = self.table.horizontalHeader()
        for i in range(len(self.headers) - 1):
            header.setSectionResizeMode(i, QHeaderView.Stretch)

        self.table.doubleClicked.connect(parent.edit_report)

    def load_data(self):
        rows = self.db.get_all_reports(limit=config.get("ui", {}).get("max_table_rows", 500))
        self.model.removeRows(0, self.model.rowCount())
        row_number = 1  # شماره ترتیب دستی
        for row in rows:
            items = [
                QStandardItem(str(row_number)),  # شماره ترتیب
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
            row_number += 1
        return rows

    def set_search_filter(self, text):
        self.proxy.setFilterKeyColumn(-1)
        self.proxy.setFilterFixedString(text)