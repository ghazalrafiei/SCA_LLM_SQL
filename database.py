from dataclasses import dataclass
from typing import List, Tuple, Optional
import psycopg2
from psycopg2.extras import RealDictCursor


@dataclass
class DBResult:
    ok: bool
    columns: Optional[List[str]]
    rows: Optional[List[Tuple]]
    error: Optional[str]


class Database:
    """
    PostgreSQL wrapper for a simple users table:
      users(
        id SERIAL PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
      )
    """

    def __init__(self):
        dsn = "dbname=usersdb user=grafiei password=mbnljkoui host=localhost"

        self.conn = psycopg2.connect(dsn)
        self.conn.autocommit = True

        with self.conn.cursor() as cur:
            cur.execute("SET default_transaction_read_only = ON;")

    def close(self):
        self.conn.close()

    def schema_summary(self) -> str:
        """
        Return a short description of the users table schema.
        """
        try:
            # Read from information_schema, assuming public.users
            with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                        AND table_name   = 'users'
                    ORDER BY ordinal_position;
                    """
                )
                info = cur.fetchall()

            if not info:
                return "(users table not found)"

            cols = ", ".join(
                f"{r['column_name']} ({r['data_type']})" for r in info
            )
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
            return DBResult(
                False,
                None,
                None,
                "Only a single read-only SELECT (or WITH...SELECT) is allowed.",
            )

        try:
            with self.conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                cols = [desc[0] for desc in cur.description] if cur.description else []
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
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 1
                    FROM users
                    WHERE username = %s AND password = %s
                    LIMIT 1;
                    """,
                    (username, password),
                )
                return cur.fetchone() is not None
        except Exception:
            return False
