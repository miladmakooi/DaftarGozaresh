# users.py - مدیریت کاربران با امنیت بالا (نسخه اصلاح‌شده با change_password)
import os
import sqlite3
import bcrypt
import getpass
from utils import DATABASE_DIR, logger

class UserManager:
    def __init__(self):
        self.db_path = os.path.join(DATABASE_DIR, "users.db")
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash BLOB NOT NULL,
                role TEXT NOT NULL
            )""")
            conn.commit()

        # اگر کاربر admin وجود نداشت، ایجاد کن با درخواست پسورد از کاربر
        if not self.get_user("admin"):
            print("\n=== ایجاد کاربر مدیر (admin) ===")
            while True:
                password = getpass.getpass("رمز عبور جدید برای admin وارد کنید (حداقل ۴ کاراکتر): ")
                if len(password) >= 4:
                    break
                print("رمز عبور خیلی کوتاه است!")
            self.add_user("admin", password, "admin")
            print("کاربر admin با موفقیت ایجاد شد.\n")

    def _hash_password(self, password: str) -> bytes:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    def _check_password(self, password: str, hashed: bytes) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), hashed)

    def add_user(self, username: str, password: str, role: str = "user"):
        if role not in ["user", "admin"]:
            return False, "نقش نامعتبر است"
        password_hash = self._hash_password(password)
        try:
            with sqlite3.connect(self.db_path) as conn:
                cur = conn.cursor()
                cur.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                            (username, password_hash, role))
                conn.commit()
            logger.info(f"User added: {username} ({role})")
            return True, "کاربر اضافه شد"
        except sqlite3.IntegrityError:
            return False, "نام کاربری تکراری است"
        except Exception as e:
            logger.error(f"Add user error: {e}")
            return False, str(e)

    def delete_user(self, username: str):
        if username == "admin":
            return False, "کاربر admin قابل حذف نیست"
        try:
            with sqlite3.connect(self.db_path) as conn:
                cur = conn.cursor()
                cur.execute("DELETE FROM users WHERE username = ?", (username,))
                conn.commit()
            if cur.rowcount:
                logger.info(f"User deleted: {username}")
                return True, "کاربر حذف شد"
            else:
                return False, "کاربر یافت نشد"
        except Exception as e:
            logger.error(f"Delete user error: {e}")
            return False, str(e)

    def get_user(self, username: str):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT id, username, password_hash, role FROM users WHERE username = ?", (username,))
            row = cur.fetchone()
        if not row:
            return None
        return {"id": row[0], "username": row[1], "password_hash": row[2], "role": row[3]}

    def authenticate(self, username: str, password: str):
        user = self.get_user(username)
        if not user:
            logger.warning(f"Login failed: user not found ({username})")
            return False, None
        if self._check_password(password, user["password_hash"]):
            logger.info(f"Login successful: {username} ({user['role']})")
            return True, user["role"]
        logger.warning(f"Login failed: wrong password ({username})")
        return False, None

    def get_all_users(self):
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute("SELECT username, role FROM users ORDER BY username")
            rows = cur.fetchall()
        return [{"username": r[0], "role": r[1]} for r in rows]

    # متد جدید: تغییر رمز عبور
    def change_password(self, username: str, old_password: str, new_password: str):
        user = self.get_user(username)
        if not user:
            return False, "کاربر یافت نشد"

        if not self._check_password(old_password, user["password_hash"]):
            logger.warning(f"Password change failed: wrong old password for {username}")
            return False, "رمز عبور فعلی اشتباه است"

        if len(new_password) < 4:
            return False, "رمز عبور جدید باید حداقل ۴ کاراکتر باشد"

        new_hash = self._hash_password(new_password)
        try:
            with sqlite3.connect(self.db_path) as conn:
                cur = conn.cursor()
                cur.execute("UPDATE users SET password_hash = ? WHERE username = ?",
                            (new_hash, username))
                conn.commit()
            logger.info(f"Password changed successfully for {username}")
            return True, "رمز عبور با موفقیت تغییر کرد"
        except Exception as e:
            logger.error(f"Change password error: {e}")
            return False, "خطا در تغییر رمز عبور"