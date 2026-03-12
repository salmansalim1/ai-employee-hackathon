# twitter_poster.py — Post to Twitter/X automatically
import os, tweepy
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

VAULT = Path(os.getenv('VAULT_PATH'))
DRY_RUN = os.getenv('DRY_RUN', 'true').lower() == 'true'

def get_client():
    return tweepy.Client(
        consumer_key=os.getenv('TWITTER_API_KEY'),
        consumer_secret=os.getenv('TWITTER_API_SECRET'),
        access_token=os.getenv('TWITTER_ACCESS_TOKEN'),
        access_token_secret=os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
    )

def post_tweet(text: str):
    if DRY_RUN:
        print(f'[DRY RUN] Would tweet:\n{text}')
        log_tweet(text, 'dry_run')
        return True

    try:
        client = get_client()
        response = client.create_tweet(text=text)
        print(f'✅ Tweet posted! ID: {response.data["id"]}')
        log_tweet(text, 'success')
        return True
    except Exception as e:
        print(f'❌ Error: {e}')
        log_tweet(text, f'error: {e}')
        return False

def log_tweet(text, status):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / 'twitter_posts.md'
    with open(log_file, 'a') as f:
        f.write(f'\n## {datetime.now().strftime("%Y-%m-%d %H:%M")}\n')
        f.write(f'**Status**: {status}\n')
        f.write(f'**Content**: {text}\n')
        f.write('---\n')

def generate_and_tweet():
    tweet = f"""🤖 AI Employee Update — {datetime.now().strftime("%b %d, %Y")}

Running 24/7 to automate:
✅ Email triage & prioritization
✅ LinkedIn auto-posting
✅ Invoice management
✅ Weekly CEO briefing

Building the future of work 🚀

#AI #Automation #AIEmployee #FutureOfWork"""

    return post_tweet(tweet)

if __name__ == '__main__':
    print(f'DRY_RUN mode: {DRY_RUN}')
    generate_and_tweet()
