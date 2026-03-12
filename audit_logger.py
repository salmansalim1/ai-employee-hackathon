# audit_logger.py
import json, os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))

def log_action(action_type, actor, target, params, approval_status, result):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
    entry = {
        'timestamp': datetime.now().isoformat(),
        'action_type': action_type,
        'actor': actor,
        'target': target,
        'parameters': params,
        'approval_status': approval_status,
        'result': result
    }
    with open(log_file, 'a') as f:
        f.write(json.dumps(entry) + '\n')

if __name__ == '__main__':
    log_action('test', 'human', 'system', {}, 'auto', 'success')
    print('Logger working. Check Logs folder.')
