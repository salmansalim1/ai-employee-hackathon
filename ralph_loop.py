# ralph_loop.py — Autonomous task completion loop
import os, time, subprocess, json
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))
NEEDS_ACTION = VAULT / 'Needs_Action'
MAX_ITERATIONS = 10

def process_task_locally(task_file: Path):
    """Process task using built-in rules without Gemini"""
    content = task_file.read_text()
    task_name = task_file.stem

    # Parse task type
    task_type = 'unknown'
    if 'type: email' in content:
        task_type = 'email'
    elif 'type: invoice' in content or 'invoice' in content.lower():
        task_type = 'invoice'
    elif 'type: test' in content:
        task_type = 'test'

    # Create PLAN file
    plan_dir = VAULT / 'Plans'
    plan_dir.mkdir(exist_ok=True)
    plan_file = plan_dir / f'PLAN_{task_name}.md'
    plan_file.write_text(f'''---
created: {datetime.now().isoformat()}
task: {task_name}
type: {task_type}
status: planned
---

# Plan for {task_name}

## Task Summary
{content[:200]}...

## Action Steps
- [ ] Review task details
- [ ] Determine priority level
- [ ] Execute or escalate for approval
- [ ] Log completion

## Decision
{"→ Requires human approval (email sending)" if task_type == "email" else "→ Auto-processable"}
''')

    # Create approval if needed
    if task_type == 'email':
        approval_dir = VAULT / 'Pending_Approval'
        approval_dir.mkdir(exist_ok=True)
        approval_file = approval_dir / f'EMAIL_approval_{task_name}_{datetime.now().strftime("%Y-%m-%d")}.md'
        approval_file.write_text(f'''---
type: approval_required
task: {task_name}
created: {datetime.now().isoformat()}
action: reply_to_email
status: pending
---

# Approval Required: Email Reply

## Original Task
{content[:300]}

## Proposed Action
Draft and send reply to this email.

## To Approve
Move this file to /Approved/ folder.

## To Reject
Move this file to /Rejected/ folder.
''')

    # Log action
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / f'{datetime.now().strftime("%Y-%m-%d")}.jsonl'
    with open(log_file, 'a') as f:
        f.write(json.dumps({
            'timestamp': datetime.now().isoformat(),
            'action': 'process_task',
            'task': task_name,
            'type': task_type,
            'plan_created': str(plan_file),
            'status': 'success'
        }) + '\n')

    return task_type

def update_dashboard(processed_count, remaining_count):
    dashboard = VAULT / 'Dashboard.md'
    content = dashboard.read_text() if dashboard.exists() else ''
    
    # Update the Needs Action line
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if '**Needs Action**:' in line:
            new_lines.append(f'- **Needs Action**: {remaining_count} items')
        elif '**Recent Activity**' in line:
            new_lines.append(line)
            new_lines.append(f'- **{datetime.now().strftime("%Y-%m-%d %H:%M")}**: Ralph Loop processed {processed_count} tasks')
        else:
            new_lines.append(line)
    dashboard.write_text('\n'.join(new_lines))

def ralph_loop():
    print("🤖 Ralph Wiggum Loop Starting...")
    iteration = 0
    processed = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1
        print(f"\n=== Iteration {iteration}/{MAX_ITERATIONS} ===")

        tasks = list(NEEDS_ACTION.glob('*.md'))
        print(f"📋 Tasks remaining: {len(tasks)}")

        if not tasks:
            print("✅ All tasks complete! TASK_COMPLETE")
            updates_dir = VAULT / 'Updates'
            updates_dir.mkdir(exist_ok=True)
            (updates_dir / 'status.md').write_text(f'TASK_COMPLETE\nProcessed: {processed} tasks\nTime: {datetime.now().isoformat()}')
            break

        # Process first task
        task = tasks[0]
        print(f"🧠 Processing: {task.name}")
        task_type = process_task_locally(task)
        processed += 1
        print(f"✅ Done! Type: {task_type} | Plan created | {'Approval requested' if task_type == 'email' else 'Auto-processed'}")

        # Move to In_Progress
        in_progress_dir = VAULT / 'In_Progress'
        in_progress_dir.mkdir(exist_ok=True)
        task.rename(in_progress_dir / task.name)

        # Update dashboard
        remaining = len(list(NEEDS_ACTION.glob('*.md')))
        update_dashboard(processed, remaining)

        print(f"📊 Dashboard updated | {remaining} tasks remaining")
        time.sleep(1)

    print(f"\n🏁 Ralph Loop finished! Processed {processed} tasks in {iteration} iterations")

if __name__ == '__main__':
    ralph_loop()
