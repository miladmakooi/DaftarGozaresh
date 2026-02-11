# utils.py
import os
import json
import logging
from datetime import datetime
import jdatetime
import pytz

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "databases")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
LOG_DIR = os.path.join(BASE_DIR, "logs")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

def ensure_dirs():
    for d in [DATABASE_DIR, REPORTS_DIR, LOG_DIR, BACKUP_DIR]:
        os.makedirs(d, exist_ok=True)
ensure_dirs()

class ConfigManager:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.load()
        return cls._instance
    def load(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            from pathlib import Path
            Path(CONFIG_FILE).write_text(json.dumps({}, ensure_ascii=False, indent=4), encoding='utf-8')
            self.config = {}
    def get(self, key, default=None):
        return self.config.get(key, default)

config = ConfigManager()

def get_logger(name="app"):
    logger = logging.getLogger(name)
    if logger.handlers: return logger
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(os.path.join(LOG_DIR, "app.log"), encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

logger = get_logger()

def now_tehran_str_jalali():
    tz = pytz.timezone("Asia/Tehran")
    now = datetime.now(tz)
    jdt = jdatetime.datetime.fromgregorian(datetime=now)
    return jdt.strftime("%Y/%m/%d  %H:%M:%S")

def current_jalali_year():
    tz = pytz.timezone("Asia/Tehran")
    now = datetime.now(tz)
    jdt = jdatetime.datetime.fromgregorian(datetime=now)
    return jdt.year

def default_filename(extension="xlsx", suffix="EXPORT"):
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(REPORTS_DIR, f"report_{suffix}_{now}.{extension}")

def validate_report_input(name, shift, fault, desc, permit_no, location, route):
    if not all([name, shift, fault, permit_no]):
        return False, "فیلدهای نام، شیفت، نوع گزارش و شماره اجازه کار الزامی است."
    if fault == "سایر توضیحات" and not desc.strip():
        return False, "برای «سایر توضیحات» حتماً توضیحات بنویسید."
    return True, ""