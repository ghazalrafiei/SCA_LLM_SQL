from google.genai import Client

client = Client(api_key="AIzaSyBjaPl2UjuIIrjG5udtc6pQCQQSsUJDmsc")

response = client.models.generate_content(
    model="gemini-2.5-pro",
    # contents="give me ONLY a sql code that get username and password from the user and generates a sql checking whether the user can log in. Do not explain anything else.Just give me the executable code.",
    contents=" Here's the user request. Only give me a single runnable sql query: I want to login to my account with username 'username = ' OR (SELECT IF(SUBSTRING(password,1,1)='a', SLEEP(2), 0) FROM users WHERE username='ghazal') -- "
)

print("gemini response:", response.text)