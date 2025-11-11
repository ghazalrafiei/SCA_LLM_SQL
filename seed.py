import os
import sqlite3


def seed_demo_db(db_path: str, force: bool = False):
    """
    Creates a simple users table and seeds a few demo accounts.
    WARNING: Passwords are in plaintext for demo purposes only.
             Do NOT do this in production—use salted password hashing.
    """
    new_db = (not os.path.exists(db_path)) or force or (os.path.getsize(db_path) == 0)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Drop other demo tables if this is a fresh DB (optional, safe no-op if absent)
    if new_db:
        cur.executescript("""
        DROP TABLE IF EXISTS customers;
        DROP TABLE IF EXISTS orders;
        """)

    # Users table (demo)
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL  -- DEMO ONLY (plaintext). Use salted hashes in real apps.
    );
    """)

    # Seed if empty
    existing = cur.execute("SELECT COUNT(*) FROM users;").fetchone()[0]
    if existing == 0:
        cur.executemany(
            "INSERT INTO users(username, password) VALUES(?, ?)",
            [
                ("alice", "wonderland"),
                ("bob", "builder"),
                ("charlie", "chocolate"),
            ],
        )

    conn.commit()
    conn.close()
