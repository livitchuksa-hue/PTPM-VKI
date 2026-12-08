import sqlite3


class DatabaseRepository:
    """Репозиторий для работы с таблицей comments в SQLite."""

    MAX_NAME_LENGTH = 256
    MAX_MESSAGE_LENGTH = 8096

    def __init__(self, db_path: str = ":memory:"):
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self):
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL CHECK (length(name) <= 256),
                message TEXT NOT NULL CHECK (length(message) <= 8096)
            )
            """
        )
        self._conn.commit()

    @staticmethod
    def _row_to_dict(row):
        return {"id": row["id"], "name": row["name"], "message": row["message"]}

    def get_by_id(self, comment_id: int):
        cursor = self._conn.execute(
            "SELECT id, name, message FROM comments WHERE id = ?",
            (comment_id,),
        )
        row = cursor.fetchone()
        return self._row_to_dict(row) if row else None

    def get_by_name(self, username: str):
        cursor = self._conn.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id",
            (username,),
        )
        return [self._row_to_dict(row) for row in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        self._validate_id(comment_id)
        self._validate_name(username)
        self._validate_message(message)
        try:
            self._conn.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message),
            )
            self._conn.commit()
            return True
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Запись с id={comment_id} уже существует") from exc

    def update(self, comment_id: int, new_message: str) -> bool:
        self._validate_id(comment_id)
        self._validate_message(new_message)
        cursor = self._conn.execute(
            "UPDATE comments SET message = ? WHERE id = ?",
            (new_message, comment_id),
        )
        self._conn.commit()
        return cursor.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        self._validate_id(comment_id)
        cursor = self._conn.execute(
            "DELETE FROM comments WHERE id = ?",
            (comment_id,),
        )
        self._conn.commit()
        return cursor.rowcount > 0

    def close(self):
        self._conn.close()

    def _validate_id(self, comment_id):
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise ValueError("comment_id должен быть целым числом")

    def _validate_name(self, username):
        if not isinstance(username, str):
            raise ValueError("username должен быть строкой")
        if len(username) > self.MAX_NAME_LENGTH:
            raise ValueError(f"username длиннее {self.MAX_NAME_LENGTH} символов")

    def _validate_message(self, message):
        if not isinstance(message, str):
            raise ValueError("message должен быть строкой")
        if len(message) > self.MAX_MESSAGE_LENGTH:
            raise ValueError(f"message длиннее {self.MAX_MESSAGE_LENGTH} символов")
