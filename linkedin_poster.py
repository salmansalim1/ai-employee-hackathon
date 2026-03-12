# linkedin_poster.py — Post to LinkedIn automatically
import os, requests
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

VAULT = Path(os.getenv('VAULT_PATH'))
DRY_RUN = os.getenv('DRY_RUN', 'true').lower() == 'true'
TOKEN_FILE = Path(__file__).parent / 'linkedin_token.txt'

def get_token():
    return TOKEN_FILE.read_text().strip()

def get_member_id(token):
    resp = requests.get(
        'https://api.linkedin.com/v2/userinfo',
        headers={'Authorization': f'Bearer {token}'}
    )
    data = resp.json()
    print(f'Member data: {data}')
    return data.get('sub')

def post_to_linkedin(text: str):
    token = get_token()

    if DRY_RUN:
        print(f'[DRY RUN] Would post to LinkedIn:\n{text}')
        log_post(text, 'dry_run')
        return True

    member_id = get_member_id(token)
    if not member_id:
        print('❌ Could not get member ID')
        return False

    print(f'Posting as member: {member_id}')

    payload = {
        'author': f'urn:li:person:{member_id}',
        'lifecycleState': 'PUBLISHED',
        'specificContent': {
            'com.linkedin.ugc.ShareContent': {
                'shareCommentary': {'text': text},
                'shareMediaCategory': 'NONE'
            }
        },
        'visibility': {
            'com.linkedin.ugc.MemberNetworkVisibility': 'PUBLIC'
        }
    }

    resp = requests.post(
        'https://api.linkedin.com/v2/ugcPosts',
        headers={
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
            'X-Restli-Protocol-Version': '2.0.0'
        },
        json=payload
    )

    if resp.status_code == 201:
        print('✅ Posted to LinkedIn successfully!')
        log_post(text, 'success')
        return True
    else:
        print(f'❌ Error: {resp.status_code} {resp.text}')
        log_post(text, 'error')
        return False

def log_post(text, status):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / 'linkedin_posts.md'
    with open(log_file, 'a') as f:
        f.write(f'\n## {datetime.now().strftime("%Y-%m-%d %H:%M")}\n')
        f.write(f'**Status**: {status}\n')
        f.write(f'**Content**: {text}\n')
        f.write('---\n')

def generate_and_post():
    post_text = f"""🤖 AI Employee Update — {datetime.now().strftime("%B %d, %Y")}

Our AI-powered business assistant is running 24/7, processing emails, managing tasks, and keeping operations smooth.

This week's highlights:
✅ Automated email triage and prioritization
✅ Invoice management on autopilot
✅ Real-time business dashboard updates

Building the future of work — one automation at a time.

#AI #Automation #ProductivityHack #AIEmployee #FutureOfWork"""

    return post_to_linkedin(post_text)

if __name__ == '__main__':
    print(f'DRY_RUN mode: {DRY_RUN}')
    generate_and_post()
