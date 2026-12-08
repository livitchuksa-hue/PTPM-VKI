import sqlite3


class UserDatabase:
    """Класс работы с БД (SQLite): добавление, получение, удаление записей."""

    def __init__(self, db_path: str = "registration.db"):
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self):
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS registration_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT NOT NULL,
                password TEXT NOT NULL,
                password_confirm TEXT NOT NULL,
                result INTEGER NOT NULL,
                error_message TEXT NOT NULL DEFAULT '',
                UNIQUE(login, password, password_confirm)
            )
            """
        )
        self._conn.commit()

    def add_record(self, login: str, password: str, password_confirm: str,
                   result: bool, error_message: str = "") -> bool:
        try:
            self._conn.execute(
                """
                INSERT INTO registration_records
                    (login, password, password_confirm, result, error_message)
                VALUES (?, ?, ?, ?, ?)
                """,
                (login, password, password_confirm, int(result), error_message),
            )
            self._conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_record(self, login: str, password: str, password_confirm: str):
        cursor = self._conn.execute(
            """
            SELECT login, password, password_confirm, result, error_message
            FROM registration_records
            WHERE login = ? AND password = ? AND password_confirm = ?
            """,
            (login, password, password_confirm),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {
            "login": row["login"],
            "password": row["password"],
            "password_confirm": row["password_confirm"],
            "result": bool(row["result"]),
            "error_message": row["error_message"],
        }

    def delete_record(self, login: str, password: str, password_confirm: str) -> bool:
        cursor = self._conn.execute(
            """
            DELETE FROM registration_records
            WHERE login = ? AND password = ? AND password_confirm = ?
            """,
            (login, password, password_confirm),
        )
        self._conn.commit()
        return cursor.rowcount > 0

    def close(self):
        self._conn.close()
