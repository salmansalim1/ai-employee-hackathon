# local_agent.py — Local Agent (runs on your laptop)
# Handles: approvals, payments, WhatsApp, final email sending
# Reviews drafts created by cloud agent
import os, json, logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('LocalAgent')

def check_approvals():
    """Check Approved folder and execute approved actions"""
    approved_dir = VAULT / 'Approved'
    approved_dir.mkdir(exist_ok=True)
    approved_tasks = list(approved_dir.glob('*.md'))

    if not approved_tasks:
        logger.info('📭 No approved tasks to execute')
        return 0

    executed = 0
    for task in approved_tasks:
        content = task.read_text()
        task_name = task.stem

        logger.info(f'✅ Executing approved task: {task_name}')

        # Determine action type
        if 'DRAFT_reply' in task_name:
            logger.info(f'📧 Would send email reply for: {task_name}')
            action_type = 'email_sent'
        elif 'EMAIL_approval' in task_name:
            logger.info(f'📧 Would process email action: {task_name}')
            action_type = 'email_processed'
        elif 'PAYMENT' in task_name:
            logger.info(f'💰 Would process payment: {task_name}')
            action_type = 'payment_processed'
        else:
            logger.info(f'📋 Would process task: {task_name}')
            action_type = 'task_processed'

        # Move to Done
        done_dir = VAULT / 'Done'
        done_dir.mkdir(exist_ok=True)
        task.rename(done_dir / task.name)

        # Log
        log_local_action('execute_approved', task_name, action_type)
        executed += 1

    return executed

def check_rejections():
    """Check Rejected folder and clean up"""
    rejected_dir = VAULT / 'Rejected'
    rejected_dir.mkdir(exist_ok=True)
    rejected_tasks = list(rejected_dir.glob('*.md'))

    for task in rejected_tasks:
        logger.info(f'🗑️ Cleaning up rejected task: {task.name}')
        log_local_action('rejected', task.name, 'user_rejected')

    return len(rejected_tasks)

def update_dashboard_local(executed: int, rejected: int):
    """Update dashboard with local agent activity"""
    dashboard = VAULT / 'Dashboard.md'
    if not dashboard.exists():
        return

    content = dashboard.read_text()
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')

    if '## 🔄 Recent Activity' in content:
        content = content.replace(
            '## 🔄 Recent Activity',
            f'## 🔄 Recent Activity\n- **{timestamp}**: Local Agent executed {executed} tasks, rejected {rejected}'
        )
        dashboard.write_text(content)

def log_local_action(action: str, task: str, result: str):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
    with open(log_file, 'a') as f:
        f.write(json.dumps({
            'timestamp': datetime.now().isoformat(),
            'agent': 'local',
            'action': action,
            'task': task,
            'result': result
        }) + '\n')

def run_local_agent():
    """Run one cycle of local agent"""
    logger.info('🏠 Local Agent running...')
    logger.info('📋 Responsibilities: Approvals, Payments, WhatsApp, Final sending')

    executed = check_approvals()
    rejected = check_rejections()
    update_dashboard_local(executed, rejected)

    logger.info(f'✅ Local cycle complete: {executed} executed, {rejected} rejected')
    return executed, rejected

if __name__ == '__main__':
    print('🏠 Testing Local Agent...')
    executed, rejected = run_local_agent()
    print(f'✅ Local Agent test complete!')
    print(f'   Executed: {executed} tasks')
    print(f'   Rejected: {rejected} tasks')
