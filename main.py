import argparse
from database import Database
from llm_client import LLMClient
from app import Application
from ui_cli import CLI


def main():
    parser = argparse.ArgumentParser(description="NL→SQL pipeline with postgres + ChatGPT (modular)")
    parser.add_argument("--db", default="demo.db", help="Path to SQLite database")
    parser.add_argument("--no-repair", action="store_true", help="Disable one-shot SQL auto-repair")
    parser.add_argument("--model", help="LLM model to use for SQL generation")
    args = parser.parse_args()


    db = Database()
    try:
        llm = LLMClient(model_generate=args.model)
        app = Application(db=db, llm=llm, allow_repair=(not args.no_repair))
        CLI(app).loop()
    finally:
        db.close()


if __name__ == "__main__":
    main()

