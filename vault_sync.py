 # vault_sync.py — Git-based vault sync between cloud and local
import os, subprocess, logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('VaultSync')

def run_git(cmd: list, cwd: str = None):
    result = subprocess.run(
        ['git'] + cmd,
        capture_output=True, text=True,
        cwd=cwd or str(VAULT)
    )
    return result.returncode, result.stdout, result.stderr

def sync_vault():
    """Pull latest changes from cloud, then push local changes"""
    logger.info('🔄 Starting vault sync...')

    # Pull latest from remote
    code, out, err = run_git(['pull', '--rebase', 'origin', 'main'])
    if code == 0:
        logger.info('✅ Pulled latest changes from cloud')
    else:
        logger.warning(f'⚠️ Pull warning: {err}')

    # Stage all changes
    run_git(['add', '.'])

    # Check if there's anything to commit
    code, out, err = run_git(['status', '--porcelain'])
    if not out.strip():
        logger.info('✅ Vault already in sync — nothing to commit')
        return True

    # Commit with timestamp
    commit_msg = f'Auto-sync: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    code, out, err = run_git(['commit', '-m', commit_msg])
    if code == 0:
        logger.info(f'✅ Committed: {commit_msg}')
    else:
        logger.warning(f'⚠️ Commit warning: {err}')

    # Push to remote
    code, out, err = run_git(['push', 'origin', 'main'])
    if code == 0:
        logger.info('✅ Pushed to cloud successfully!')
    else:
        logger.warning(f'⚠️ Push warning: {err}')

    return True

def claim_task(task_file: Path, agent: str = 'local'):
    """Claim-by-move rule — move task to In_Progress to claim it"""
    in_progress = VAULT / 'In_Progress' / agent
    in_progress.mkdir(parents=True, exist_ok=True)

    claimed_file = in_progress / task_file.name
    task_file.rename(claimed_file)
    logger.info(f'✅ Task claimed by {agent}: {task_file.name}')
    return claimed_file

def write_agent_status(agent: str, status: str, task: str = ''):
    """Write agent status to Updates folder"""
    updates_dir = VAULT / 'Updates'
    updates_dir.mkdir(exist_ok=True)
    status_file = updates_dir / f'{agent}_status.md'
    status_file.write_text(f'''---
agent: {agent}
status: {status}
task: {task}
timestamp: {datetime.now().isoformat()}
---

# {agent.upper()} Agent Status

**Status**: {status}
**Current Task**: {task}
**Last Updated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
''')
    logger.info(f'✅ {agent} status updated: {status}')

if __name__ == '__main__':
    print('Testing vault sync...')
    write_agent_status('local', 'online', 'monitoring')
    write_agent_status('cloud', 'standby', 'waiting')
    print('✅ Agent status files created!')
    print(f'📁 Check: {VAULT}/Updates/')
