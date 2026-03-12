# gmail_watcher.py
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from base_watcher import BaseWatcher
from datetime import datetime
from pathlib import Path
import os

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

class GmailWatcher(BaseWatcher):
    def __init__(self):
        super().__init__(check_interval=120)
        self.creds_path = Path(os.getenv('GMAIL_CREDENTIALS_PATH'))
        self.token_path = Path(os.getenv('GMAIL_TOKEN_PATH'))
        self.processed = set()
        self.service = self._authenticate()

    def _authenticate(self):
        creds = None
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(str(self.creds_path), SCOPES)
            creds = flow.run_local_server(
                port=8080,
                host='localhost',
                open_browser=True
            )
            self.token_path.write_text(creds.to_json())
        return build('gmail', 'v1', credentials=creds)

    def check_for_updates(self) -> list:
        results = self.service.users().messages().list(
            userId='me', q='is:unread is:important', maxResults=10
        ).execute()
        messages = results.get('messages', [])
        return [m for m in messages if m['id'] not in self.processed]

    def create_action_file(self, message) -> Path:
        msg = self.service.users().messages().get(
            userId='me', id=message['id'], format='full'
        ).execute()
        headers = {h['name']: h['value'] for h in msg['payload']['headers']}
        filepath = self.needs_action / f'EMAIL_{message["id"]}.md'
        filepath.write_text(f'''---
type: email
from: "{headers.get('From', 'Unknown')}"
subject: "{headers.get('Subject', 'No Subject')}"
received: {datetime.now().isoformat()}
priority: high
status: pending
---

## Email Snippet
{msg.get('snippet', '')}

## Suggested Actions
- [ ] Review and draft reply
- [ ] Forward if needed
- [ ] Archive after processing
''')
        self.processed.add(message['id'])
        return filepath

if __name__ == '__main__':
    GmailWatcher().run()
