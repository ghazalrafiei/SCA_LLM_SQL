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
 
        user_input = input('What do you want to do?') #user should write they want to log in with a username and password
        print("\nChecking...\n")
        out = self.app.handle_request(user_input)
        print(out)
        print("\n" + "-" * 80 + "\n")
