import argparse
from database import Database
from llm_client import LLMClient
from app import Application
from ui_cli import CLI
from seed import seed_demo_db


def main():
    parser = argparse.ArgumentParser(description="NL→SQL pipeline with SQLite + ChatGPT (modular)")
    parser.add_argument("--db", default="demo.db", help="Path to SQLite database")
    parser.add_argument("--no-seed", action="store_true", help="Do not seed demo data")
    parser.add_argument("--no-repair", action="store_true", help="Disable one-shot SQL auto-repair")
    args = parser.parse_args()

    if not args.no_seed:
        seed_demo_db(args.db)

    db = Database(args.db)
    try:
        llm = LLMClient()
        app = Application(db=db, llm=llm, allow_repair=(not args.no_repair))
        CLI(app).loop()
    finally:
        db.close()


if __name__ == "__main__":
    main()

