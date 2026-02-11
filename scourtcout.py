# create_structure.py
"""
اسکریپت ساختار پوشه‌ها و فایل‌های اولیه برای پروژه DaftarGozaresh
نحوه استفاده:
    python create_structure.py
یا برای مسیر دلخواه:
    python create_structure.py "D:\some\path\DaftarGozaresh"
"""

import os
import sys
from pathlib import Path

DEFAULT_BASE = r"C:\Users\windows11\Desktop\DaftarGozaresh"

def make_structure(base_path: str):
    base = Path(base_path).expanduser().resolve()
    print(f"ایجاد ساختار در: {base}")

    # پوشه‌ها
    dirs = [
        base,
        base / "resources",
        base / "data",
        base / "data" / "reports",
    ]

    for d in dirs:
        try:
            d.mkdir(parents=True, exist_ok=True)
            print(f"Created: {d}")
        except Exception as e:
            print(f"ERROR creating {d}: {e}")

    # فایل‌های اصلی (اگر وجود نداشته باشند ایجاد می‌کنیم)
    files = [
        base / "app.py",
        base / "ui_main.py",
        base / "db.py",
        base / "exporters.py",
        base / "utils.py",
        base / "requirements.txt",
        base / "README.md",
    ]

    for f in files:
        try:
            if not f.exists():
                with open(f, "w", encoding="utf-8") as fh:
                    if f.name == "requirements.txt":
                        fh.write("PySide6\npandas\nxlsxwriter\nopenpyxl\njdatetime\npytz\nmatplotlib\n")
                    elif f.name == "README.md":
                        fh.write("# DaftarGozaresh\n\nساختار پروژه برای دفتر گزارش روزانه.\n")
                    else:
                        fh.write(f"# {f.name}\n# فایل ایجاد شده به‌عنوان placeholder.\n")
                print(f"Created file: {f}")
            else:
                print(f"Exists: {f}")
        except Exception as e:
            print(f"ERROR creating file {f}: {e}")

    # بررسی وجود آیکون — بدون ساخت فایل
    icon_path = base / "tic.png"
    if icon_path.exists():
        print(f"Icon found: {icon_path}")
    else:
        print(f"⚠ آیکون tic.png یافت نشد! باید آن را در پوشه قرار دهید: {icon_path}")

    # چاپ خلاصه
    print("\n=== ساختار کامل شد ===")
    print(f"پوشه اصلی: {base}")
    print("زیرپوشه‌ها: resources, data, data\\reports")
    print("فایل‌های ایجاد شده: app.py, ui_main.py, db.py, exporters.py, utils.py, requirements.txt, README.md")
    print("\nاگر مسیر دیگری می‌خواهی، این اسکریپت را با یک آرگومان اجرا کن:")
    print("    python create_structure.py \"C:\\path\\to\\DaftarGozaresh\"")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = DEFAULT_BASE
    make_structure(target)
