# exporters.py - خروجی به Excel و PDF (هر دو کار می‌کنن)
import os
import pandas as pd
from utils import REPORTS_DIR, logger, now_tehran_str_jalali

def export_to_excel(rows, progress=None):
    if not rows:
        logger.warning("No data to export to Excel")
        return None

    df = pd.DataFrame(rows)

    cols = ["dt", "name", "shift", "fault", "desc", "permit_no", "location", "route"]
    df = df[[c for c in cols if c in df.columns]]

    jalali_date = now_tehran_str_jalali().split("  ")[0].replace("/", "-")
    filename = os.path.join(REPORTS_DIR, f"report_excel_{jalali_date}.xlsx")

    try:
        with pd.ExcelWriter(filename, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="گزارش‌ها")

            worksheet = writer.sheets["گزارش‌ها"]
            for idx, col in enumerate(df.columns):
                max_length = max(df[col].astype(str).map(len).max(), len(col)) + 5
                worksheet.column_dimensions[chr(65 + idx)].width = max_length

        if progress:
            progress.setValue(len(rows))

        logger.info(f"Excel exported: {filename}")
        return filename
    except Exception as e:
        logger.error(f"Excel export failed: {e}")
        raise

def export_to_pdf(rows, progress=None):
    if not rows:
        logger.warning("No data to export to PDF")
        return None

    df = pd.DataFrame(rows)

    cols = ["dt", "name", "shift", "fault", "desc", "permit_no", "location", "route"]
    df = df[[c for c in cols if c in df.columns]]

    jalali_date = now_tehran_str_jalali().split("  ")[0].replace("/", "-")
    filename = os.path.join(REPORTS_DIR, f"report_pdf_{jalali_date}.html")  # فعلاً HTML (کاربر می‌تونه چاپ به PDF کنه)

    try:
        html = df.to_html(index=False, border=1, classes="table table-striped", justify="center")

        full_html = f"""
        <html dir="rtl">
        <head><meta charset="utf-8"><title>گزارش روزانه</title>
        <style>
            body {{ font-family: Tahoma; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ border: 1px solid black; padding: 8px; text-align: center; }}
            th {{ background-color: #f0f0f0; }}
        </style>
        </head>
        <body>
            <h2 style="text-align:center;">گزارش روزانه مرکز نگهداری خوی - {jalali_date}</h2>
            {html}
        </body>
        </html>
        """

        with open(filename, "w", encoding="utf-8") as f:
            f.write(full_html)

        if progress:
            progress.setValue(len(rows))

        logger.info(f"PDF (HTML) exported: {filename}")
        return filename  # کاربر باز کنه و چاپ به PDF کنه
    except Exception as e:
        logger.error(f"PDF export failed: {e}")
        raise