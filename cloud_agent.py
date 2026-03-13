# cloud_agent.py — Cloud Agent (runs on Oracle VM 24/7)
# Handles: email triage, draft replies, social media scheduling
# Does NOT handle: payments, WhatsApp, final sending (local agent's job)
import os, json, time, logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('CloudAgent')

CLOUD_OWNED = ['email_triage', 'social_media_draft', 'ceo_briefing_draft']
LOCAL_OWNED = ['payment', 'whatsapp', 'final_send', 'approval']

def is_cloud_task(task_content: str) -> bool:
    """Determine if this task belongs to cloud agent"""
    content_lower = task_content.lower()
    # Cloud handles drafting, not sensitive actions
    if any(x in content_lower for x in ['payment', 'bank', 'transfer', 'whatsapp']):
        return False
    return True

def draft_email_reply(task_file: Path) -> Path:
    """Draft an email reply for human approval"""
    content = task_file.read_text()
    draft_dir = VAULT / 'Pending_Approval'
    draft_dir.mkdir(exist_ok=True)

    draft_file = draft_dir / f'DRAFT_reply_{task_file.stem}_{datetime.now().strftime("%Y-%m-%d")}.md'
    draft_file.write_text(f'''---
type: email_draft
original_task: {task_file.name}
created_by: cloud_agent
created: {datetime.now().isoformat()}
status: pending_approval
---

# Draft Email Reply

## Original Task
{content[:300]}

## Proposed Reply
Dear [Sender],

Thank you for your email. I have reviewed your message and will 
get back to you with a detailed response shortly.

Best regards,
AI Employee

## Instructions
- Move to /Approved/ to send this reply
- Move to /Rejected/ to discard
- Edit this file before approving if needed
''')
    logger.info(f'✅ Draft created: {draft_file.name}')
    return draft_file

def process_cloud_tasks():
    """Process all tasks that belong to cloud agent"""
    needs_action = VAULT / 'Needs_Action'
    tasks = list(needs_action.glob('*.md'))

    if not tasks:
        logger.info('📭 No tasks in Needs_Action')
        return 0

    processed = 0
    for task in tasks:
        content = task.read_text()

        if not is_cloud_task(content):
            logger.info(f'⏭️ Skipping local task: {task.name}')
            continue

        logger.info(f'🧠 Cloud processing: {task.name}')

        # Claim the task
        in_progress = VAULT / 'In_Progress' / 'cloud'
        in_progress.mkdir(parents=True, exist_ok=True)
        claimed = in_progress / task.name
        task.rename(claimed)

        # Draft reply
        draft_email_reply(claimed)

        # Log action
        log_cloud_action('process_task', task.name, 'drafted_reply')
        processed += 1

    return processed

def log_cloud_action(action: str, task: str, result: str):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
    with open(log_file, 'a') as f:
        f.write(json.dumps({
            'timestamp': datetime.now().isoformat(),
            'agent': 'cloud',
            'action': action,
            'task': task,
            'result': result
        }) + '\n')

def run_cloud_agent():
    """Main cloud agent loop"""
    logger.info('☁️ Cloud Agent starting...')
    logger.info('📋 Responsibilities: Email triage, Draft replies, Social media')
    logger.info('🚫 NOT handling: Payments, WhatsApp, Final sending')

    # Write status
    updates_dir = VAULT / 'Updates'
    updates_dir.mkdir(exist_ok=True)
    (updates_dir / 'cloud_status.md').write_text(f'''---
agent: cloud
status: online
timestamp: {datetime.now().isoformat()}
---
# Cloud Agent Online
Running on Oracle Cloud VM
Monitoring Needs_Action every 5 minutes
''')

    iteration = 0
    while True:
        iteration += 1
        logger.info(f'\n=== Cloud Agent Cycle {iteration} ===')
        processed = process_cloud_tasks()
        logger.info(f'✅ Processed {processed} tasks this cycle')
        logger.info('⏳ Waiting 5 minutes...')
        time.sleep(300)

if __name__ == '__main__':
    # For testing, just run one cycle
    print('☁️ Testing Cloud Agent...')
    processed = process_cloud_tasks()
    print(f'✅ Cloud Agent test complete! Processed {processed} tasks')

    # Show what was created
    pending = list((VAULT / 'Pending_Approval').glob('DRAFT_*.md'))
    print(f'📝 Draft replies created: {len(pending)}')
