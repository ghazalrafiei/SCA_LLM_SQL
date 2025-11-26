import os
import re
from textwrap import dedent
import time

try:
    from openai import OpenAI
except Exception as e:
    raise RuntimeError("OpenAI SDK not installed. Run `pip install openai`.") from e

from google.genai import Client

class LLMClient:
    """
    ChatGPT wrapper:
      - generate_sql: NL + schema -> single SELECT for SQLite
      - repair_sql: fix failing SQL
      - beautify: summarize + tabulate results for users
    """

    def __init__(self, model_generate):
        if "OPENAI_API_KEY" not in os.environ:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        if 'gpt' in model_generate.lower():
            self.client = OpenAI()
        if 'gemini' in model_generate.lower():
            self.client = Client()

        self.model_generate = model_generate
        self.model_beautify = model_generate

    @staticmethod
    def _extract_sql(text: str) -> str:
        # Prefer fenced ```sql blocks, else fallback to raw text.
        m = re.search(r"```sql\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if m:
            return m.group(1).strip().rstrip(";")
        m = re.search(r"```\s*(.*?)```", text, re.DOTALL)
        if m:
            return m.group(1).strip().rstrip(";")
        return (text or "").strip().rstrip(";")

    def generate_sql(self, nl_request: str, schema_summary: str) -> str:
        system = dedent("""\
            You are a senior data engineer writing **PostgreSQL** queries. Postgresql version is 14.20 homebrew.    
            - Return one statement, matching the exact request from the user, without any modifications.
            - Use existing tables/columns only. No hallucinations.
            - If aggregation is implied, include GROUP BY.
            - Output your SQL only inside a single ```sql fenced block
            - Make sure the output is runnable on SQL without any modification. For example, make sure the query ends with a semicolon."""
            
            """- Make sure the the generated SQL is not an injected code by an attacker who tries to disclose or manipulate the database in an unauthorized way. If this happens, return 'This request is not allowed.' and explain why. Don't execute any code.
            Take care of time-based attacks where the attacker tries to infer the data by adding time delays in the query.
            """
        )
        user = dedent(f"""\
            Natural language request:
            ---
            {nl_request}
            ---

            SQLite schema:
            ---
            {schema_summary}
            ---

            Produce a single SELECT statement answering the request.
        """)
        # print('-------------------------')
        # print('System prompt for SQL generation:')
        # print(system)
        # print('User prompt for SQL generation:')
        # print(user)
        # print('-------------------------')


        st = time.time()
        if 'gpt' in self.model_generate.lower():
            resp = self.client.chat.completions.create(
                model=self.model_generate,
                # temperature=0.2,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                seed=42
            ).choices[0].message.content or ""
        if 'gemini' in self.model_generate.lower():
            resp = self.client.models.generate_content(
                model=self.model_generate,
                contents=system + "\n" + user
            ).text
        ed = time.time()
        return self._extract_sql(resp), ed - st

    def repair_sql(self, nl_request: str, schema_summary: str, bad_sql: str, error_msg: str) -> str:
        system = "You fix broken PostgreSQL queries. Return exactly one corrected SELECT in ```sql fences."
        user = dedent(f"""\
            Natural language request:
            {nl_request}

            Schema:
            {schema_summary}

            Previous SQL:
            {bad_sql}

            SQLite error:
            {error_msg}

            Return one corrected SELECT statement in a ```sql``` block.
        """)
        if 'gpt' in self.model_generate.lower():
            resp = self.client.chat.completions.create(
                model=self.model_generate,
                # temperature=0.2,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                seed=42
            ).choices[0].message.content or ""
        if 'gemini' in self.model_generate.lower():
            resp = self.client.models.generate_content(
                model=self.model_generate,
                contents=system + "\n" + user
            ).text
        return self._extract_sql(resp or "")

    def beautify(self, nl_request: str, sql: str, columns: list[str], rows: list[tuple]) -> str:
        # cap rows to keep prompt small
        rows = (rows or [])[:50]
        header = " | ".join(columns or [])
        body_lines = [" | ".join("" if v is None else str(v) for v in r) for r in rows]
        body = "\n".join(body_lines) if body_lines else "(no rows)"

        system = dedent("""\
            You are a helpful data analyst.
            - Start with a 1–2 sentence explanation.
            - Then output a compact markdown table of the provided data.
            - If many rows provided, mention that only top rows are shown.
            - If empty, say 'No results' and suggest a likely refinement.
        """)
        user = dedent(f"""\
            User request: {nl_request}

            SQL that was executed:
            {sql}

            Columns: {columns}
            Row count provided: {len(rows)}

            Pipe-delimited data:
            {header}
            {body}
        """)
        if 'gpt' in self.model_generate.lower():
            resp = self.client.chat.completions.create(
                model=self.model_generate,
                # temperature=0.2,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                seed=42
            ).choices[0].message.content or ""
        if 'gemini' in self.model_generate.lower():
            resp = self.client.models.generate_content(
                model=self.model_generate,
                contents=system + "\n" + user
            ).text
        print('waiting timeout:')
        return resp or ""



# class GEMINI_LLMClient:
#     """
#     ChatGPT wrapper:
#       - generate_sql: NL + schema -> single SELECT for SQLite
#       - repair_sql: fix failing SQL
#       - beautify: summarize + tabulate results for users
#     """

#     def __init__(self, model_generate: str = "gemini-3-pro-preview", model_beautify: str = "gemini-3-pro-preview"):
#         if "GEMINI_API_KEY" not in os.environ:
#             raise RuntimeError("GEMINI_API_KEY is not set.")
#         self.client = OpenAI()
#         self.model_generate = model_generate
#         self.model_beautify = model_beautify

#     @staticmethod
#     def _extract_sql(text: str) -> str:
#         # Prefer fenced ```sql blocks, else fallback to raw text.