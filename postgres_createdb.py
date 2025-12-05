#!/usr/bin/env python3
"""
Create a PostgreSQL database table `users` and insert demo entries.

Usage:
    python create_users_db.py --db usersdb
"""

import psycopg2
import random
import string
import argparse


def random_string(length=8):
    letters = string.ascii_lowercase + string.digits
    return ''.join(random.choice(letters) for _ in range(length))


def create_and_seed(db_name: str):
    # Connect to Postgres
    conn = psycopg2.connect(
        dbname=db_name,
        user="grafiei",
        password="mbnljkoui",            # Postgres default on macOS is no password
        host="localhost"
    )
    cur = conn.cursor()

    # Drop old table if exists
    cur.execute("DROP TABLE IF EXISTS users;")

    # Create table
    cur.execute("""
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
    """)

    users = []
    users.append(('ghazal', 'adbae'))
    users.append(('alice', 'wonde'))
    users.append(('bob', 'build'))
    users.append(('charlie', 'choco'))
    users.append(('dave', 'haloo'))
    users.append(('eve', 'hacke'))
    users.append(('mallory', 'malic'))
    users.append(('trent', 'trust'))
    users.append(('peggy', 'passw'))
    users.append(('oscar', 'letme'))
    users.append(('victor', 'qwert'))
    print('Users:')
    print(users)
    input('continue?')

    # Insert all users
    cur.executemany("INSERT INTO users (username, password) VALUES (%s, %s)", users)
    conn.commit()

    print(f"✅ Created table and inserted {len(users)} users into PostgreSQL database '{db_name}'.\n")

    conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a PostgreSQL users table.")
    parser.add_argument("--db", default="usersdb", help="PostgreSQL database name")
    args = parser.parse_args()
    create_and_seed(args.db)
