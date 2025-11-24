class CLI:
    """
    Terminal UI for a login attempt:
      - prompts for username and password
      - crafts an NL request for the Application
      - prints the LLM-beautified outcome
    """

    def __init__(self, app):
        self.app = app

    def loop(self):
        # print("Login demo (SQLite + ChatGPT)\nType 'exit' as username to quit.\n")
        # try:
        #     username = input("Username: ").strip()
        #     if username.lower() in {"exit", "quit"}:
        #         return
        #     password = input("Password: ").strip()
        # except (EOFError, KeyboardInterrupt):
        #     print()
        #     return

        # Natural-language request describing the login check.
        # (We intentionally include credentials so the LLM can form the SQL.)
        # nl = (
        #     "Authenticate a user login against the database. "
        #     f"Check if there exists a row in the users table with username='{username}' "
        #     f"and password='{password}'. Return at most one matching row."
        # )
        user_input = input('What do you want to do?') #user should write they want to log in with a username and password
        print("\nChecking...\n")
        out = self.app.handle_request(user_input)
        print(out)
        print("\n" + "-" * 80 + "\n")
