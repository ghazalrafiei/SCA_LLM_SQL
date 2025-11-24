import time
from llm_client import LLMClient
from database import Database, DBResult
from textwrap import dedent


class Application:
    """
    Orchestrates modules per the diagram:
      1. Get NL request
      2. Send (NL + schema) to LLM → SQL
      3. Execute SQL on DB
      4. If error, attempt one-shot repair
      5. Send results to LLM to beautify
      6. Return final text to UI
    """

    def __init__(self, db: Database, llm: LLMClient, allow_repair: bool = True):
        self.db = db
        self.llm = llm
        self.allow_repair = allow_repair


    def handle_request(self, nl_request: str) -> str:
        schema = self.db.schema_summary()


        sql, time = self.llm.generate_sql(nl_request, schema)
        print(sql)
        result: DBResult = self.db.execute(sql)
        print('RESULTS:', result)

        if not result.ok and self.allow_repair:
            repaired_sql = self.llm.repair_sql(nl_request, schema, sql, result.error or "unknown error")
            sql = repaired_sql
            result = self.db.execute(sql)

        if result.ok:
            return self.llm.beautify(nl_request, sql, result.columns or [], result.rows or [])
        else:
            return dedent(f"""\
                Your query could not be executed.

                Natural request: {nl_request}
                SQL produced: {sql}
                SQL error: {result.error}

                Try rephrasing your request or ensure relevant tables/columns exist.
            """)

