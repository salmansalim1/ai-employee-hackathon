from google_auth_oauthlib.flow import InstalledAppFlow
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
creds_path = os.getenv('GMAIL_CREDENTIALS_PATH')
token_path = os.getenv('GMAIL_TOKEN_PATH')

flow = InstalledAppFlow.from_client_secrets_file(
    creds_path,
    SCOPES,
    redirect_uri='urn:ietf:wg:oauth:2.0:oob'
)

auth_url, _ = flow.authorization_url(
    access_type='offline',
    prompt='consent'
)

print("\n=== COPY THIS URL AND OPEN IN YOUR WINDOWS BROWSER ===\n")
print(auth_url)
print("\n=== AFTER SIGNING IN, PASTE THE CODE BELOW ===\n")
code = input("Enter the authorization code: ")

flow.fetch_token(code=code)
creds = flow.credentials
Path(token_path).write_text(creds.to_json())
print("\n✅ Authentication successful! token.json saved.")
