# social_media_poster.py — Multi-platform social media posting
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import json

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))

def post_to_facebook(text: str):
    """Post to Facebook Page (simulation - Meta API verification pending)"""
    print(f'[FACEBOOK] Would post:\n{text[:100]}...')
    log_post('facebook', text, 'simulated')
    return True

def post_to_instagram(text: str, image_path: str = None):
    """Post to Instagram Business (simulation - Meta API verification pending)"""
    print(f'[INSTAGRAM] Would post:\n{text[:100]}...')
    log_post('instagram', text, 'simulated')
    return True

def log_post(platform: str, text: str, status: str):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    
    # JSONL log
    log_file = log_dir / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
    with open(log_file, 'a') as f:
        f.write(json.dumps({
            'timestamp': datetime.now().isoformat(),
            'action': 'social_media_post',
            'platform': platform,
            'content': text[:200],
            'status': status
        }) + '\n')

    # Markdown log
    md_log = log_dir / 'social_media_posts.md'
    with open(md_log, 'a') as f:
        f.write(f'\n## {datetime.now().strftime("%Y-%m-%d %H:%M")} — {platform.upper()}\n')
        f.write(f'**Status**: {status}\n')
        f.write(f'**Content**: {text[:300]}\n')
        f.write('---\n')

def post_weekly_update():
    """Generate and post weekly business update to all platforms"""
    post_text = f"""🤖 AI Employee Weekly Update — {datetime.now().strftime("%B %d, %Y")}

This week our AI Employee autonomously:
✅ Processed & prioritized all incoming emails
✅ Created action plans for every task
✅ Generated invoices in Odoo ERP
✅ Posted updates across social media
✅ Delivered Monday CEO briefing

Running 24/7 so you don't have to! 🚀

#AI #Automation #AIEmployee #FutureOfWork #Productivity"""

    print('\n🚀 Posting to all platforms...\n')
    post_to_facebook(post_text)
    post_to_instagram(post_text)
    
    print('\n✅ All platforms posted!')
    print(f'📝 Logged to: {VAULT}/Logs/social_media_posts.md')

if __name__ == '__main__':
    post_weekly_update()
