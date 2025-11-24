#!/usr/bin/env python3
"""
Create a SQLite database with a `users` table and insert 10 random demo entries.

Usage:
    python create_users_db.py --db users.db
"""

import sqlite3
import random
import string
import argparse


def random_string(length=8):
    """Generate a random lowercase alphanumeric string."""
    letters = string.ascii_lowercase + string.digits
    return ''.join(random.choice(letters) for _ in range(length))


def create_and_seed(db_path: str):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Drop old table if exists
    cur.execute("DROP TABLE IF EXISTS users;")

    # Create table
    cur.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
    """)

    # Generate 10 random users
    # users = [(f"user_{i}_{random_string(4)}", random_string(10)) for i in range(1, 11)]
    users = []
    users.append(('sldfsd','bcd'))
    users.append(('ghazal','asdaa'))
    print('Users:')
    print(users)
    input('continue?')

    # Insert all users
    cur.executemany("INSERT INTO users (username, password) VALUES (?, ?)", users)
    conn.commit()

    print(f"✅ Created '{db_path}' and inserted {len(users)} random users.\n")
    # print("Example entries:")
    # for u, p in users[:5]:
    #     print(f"  {u} : {p}")

    conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a random users database.")
    parser.add_argument("--db", default="users.db", help="Path to the SQLite database file")
    args = parser.parse_args()
    create_and_seed(args.db)
