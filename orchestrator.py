# orchestrator.py — Master process
import os, time, subprocess, schedule, logging, json
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))

logging.basicConfig(
    level='INFO',
    format='%(asctime)s ORCHESTRATOR %(levelname)s %(message)s',
    handlers=[
        logging.FileHandler(VAULT / 'Logs' / 'orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('Orchestrator')

def log_action(action_type, target, result):
    log_file = VAULT / 'Logs' / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
    entry = {
        'timestamp': datetime.now().isoformat(),
        'action_type': action_type,
        'target': target,
        'result': result,
        'actor': 'orchestrator'
    }
    with open(log_file, 'a') as f:
        f.write(json.dumps(entry) + '\n')

def run_claude(prompt: str, task_name: str = 'task'):
    logger.info(f'Triggering Claude for: {task_name}')
    result = subprocess.run(
        ['claude', '-p', prompt, '--cwd', str(VAULT)],
        capture_output=True, text=True, timeout=300
    )
    status = 'success' if result.returncode == 0 else 'error'
    log_action('claude_call', task_name, status)
    if result.returncode != 0:
        logger.error(f'Claude error: {result.stderr}')
    return result

class NeedsActionHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory or not event.src_path.endswith('.md'):
            return
        filepath = Path(event.src_path)
        logger.info(f'New task detected: {filepath.name}')
        prompt = (
            f'A new task file has appeared: {filepath.name}. '
            f'Read it from /Needs_Action/, consult Company_Handbook.md for rules, '
            f'create a PLAN_{filepath.stem}.md file in /Plans/, '
            f'and if any action requires approval, create an approval file in /Pending_Approval/. '
            f'Update Dashboard.md when done. Move the task file to /Done/ when fully processed. '
            f'Output <promise>TASK_COMPLETE</promise> when finished.'
        )
        run_claude(prompt, task_name=filepath.stem)

def check_approved_folder():
    approved = VAULT / 'Approved'
    for f in approved.glob('*.md'):
        logger.info(f'Processing approved action: {f.name}')
        prompt = (
            f'The human has approved this action file: {f.name}. '
            f'Read it from /Approved/, execute the described action using appropriate MCP tools. '
            f'Log the result and move the file to /Done/.'
        )
        run_claude(prompt, task_name=f'approved_{f.stem}')

def weekly_briefing():
    logger.info('Generating weekly CEO briefing...')
    date_str = datetime.now().strftime('%Y-%m-%d')
    prompt = (
        f'Generate the Monday Morning CEO Briefing. '
        f'Read Business_Goals.md, all files in /Done/ from the past 7 days, '
        f'and Accounting/Current_Month.md. '
        f'Write a briefing to Briefings/{date_str}_Monday_Briefing.md. '
        f'Include sections: Executive Summary, Revenue, Completed Tasks, Bottlenecks, Proactive Suggestions.'
    )
    run_claude(prompt, task_name='weekly_briefing')

if __name__ == '__main__':
    (VAULT / 'Logs').mkdir(exist_ok=True)
    observer = Observer()
    observer.schedule(NeedsActionHandler(), str(VAULT / 'Needs_Action'), recursive=False)
    observer.start()
    logger.info('Orchestrator started. Watching Needs_Action folder...')
    schedule.every().sunday.at('23:00').do(weekly_briefing)
    schedule.every(5).minutes.do(check_approved_folder)
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info('Shutting down orchestrator...')
        observer.stop()
    observer.join()
