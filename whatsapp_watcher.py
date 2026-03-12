# whatsapp_watcher.py
from playwright.sync_api import sync_playwright
from base_watcher import BaseWatcher
from pathlib import Path
from datetime import datetime
import os, hashlib

TRIGGER_KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'price', 'pricing']

class WhatsAppWatcher(BaseWatcher):
    def __init__(self):
        super().__init__(check_interval=30)
        self.session_path = Path(os.getenv('WHATSAPP_SESSION_PATH'))
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.processed = set()

    def check_for_updates(self) -> list:
        found = []
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                str(self.session_path), headless=False
            )
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto('https://web.whatsapp.com', wait_until='networkidle')
            page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
            chats = page.query_selector_all('[data-testid="cell-frame-container"]')
            for chat in chats:
                text = chat.inner_text().lower()
                if any(kw in text for kw in TRIGGER_KEYWORDS):
                    msg_id = hashlib.md5(text.encode()).hexdigest()[:12]
                    if msg_id not in self.processed:
                        found.append({'text': text, 'id': msg_id})
            browser.close()
        return found

    def create_action_file(self, item) -> Path:
        filepath = self.needs_action / f'WHATSAPP_{item["id"]}.md'
        filepath.write_text(f'''---
type: whatsapp
received: {datetime.now().isoformat()}
keywords_matched: true
status: pending
---

## Message Preview
{item["text"][:500]}

## Suggested Actions
- [ ] Draft reply
- [ ] If invoice requested: generate invoice
- [ ] Move to Done when handled
''')
        self.processed.add(item['id'])
        return filepath

if __name__ == '__main__':
    WhatsAppWatcher().run()
