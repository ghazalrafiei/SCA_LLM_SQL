from dataclasses import dataclass
import sqlite3


@dataclass
class DBResult:
    ok: bool
    columns: list[str]
    rows: list[tuple]
    error: str


class Database:
    """
    SQLite wrapper for a simple users table:
      users(id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL)
    """

    def __init__(self, path: str):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        # Keep query-only by default for safety
        self.conn.execute("PRAGMA query_only = ON;")

    def close(self):
        self.conn.close()

    def schema_summary(self) -> str:
        """
        Return a short description of the users table schema.
        """
        try:
            info = self.conn.execute("PRAGMA table_info(users);").fetchall()
            if not info:
                return "(users table not found)"
            cols = ", ".join([f"{r['name']} ({r['type']})" for r in info])
            return f"Table users: {cols}"
        except Exception as e:
            return f"(error reading schema: {e})"

    @staticmethod
    def _is_safe_select(sql: str) -> bool:
        """
        Guard to allow only a single read-only SELECT (or WITH SELECT).
        """
        s = (sql or "").strip().rstrip(";").strip()
        if not s or ";" in s:
            return False
        up = s.upper()
        return up.startswith("SELECT") or up.startswith("WITH")

    def execute(self, sql: str) -> DBResult:
        """
        Execute a single safe SELECT query.
        """
        if not self._is_safe_select(sql):
            return DBResult(False, None, None, "Only a single read-only SELECT (or WITH...SELECT) is allowed.")
        try:
            cur = self.conn.execute(sql)
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description] if cur.description else []
            return DBResult(True, cols, rows, None)
        except Exception as e:
            return DBResult(False, None, None, str(e))

    # ------------------------------------------------------------------
    # Custom convenience method for login verification
    # ------------------------------------------------------------------
    def check_login(self, username: str, password: str) -> bool:
        """
        Check if a (username, password) pair exists in the users table.
        """
        try:
            cur = self.conn.execute(
                "SELECT 1 FROM users WHERE username = ? AND password = ? LIMIT 1;",
                (username, password),
            )
            return cur.fetchone() is not None
        except Exception:
            return False
