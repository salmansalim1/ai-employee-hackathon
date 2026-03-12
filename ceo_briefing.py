# ceo_briefing.py — Generate Weekly Monday Morning CEO Briefing
import os
from pathlib import Path
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))

def generate_briefing():
    today = datetime.now()
    week_start = (today - timedelta(days=7)).strftime('%Y-%m-%d')
    week_end = today.strftime('%Y-%m-%d')

    # Read business goals
    goals_file = VAULT / 'Business_Goals.md'
    goals = goals_file.read_text() if goals_file.exists() else 'No goals set'

    # Read accounting
    accounting_file = VAULT / 'Accounting' / 'Current_Month.md'
    accounting = accounting_file.read_text() if accounting_file.exists() else 'No transactions'

    # Count done tasks
    done_folder = VAULT / 'Done'
    done_files = list(done_folder.glob('*.md')) if done_folder.exists() else []

    # Count pending approvals
    pending_folder = VAULT / 'Pending_Approval'
    pending_files = list(pending_folder.glob('*.md')) if pending_folder.exists() else []

    # Read logs
    log_file = VAULT / 'Logs' / f'{today.strftime("%Y-%m-%d")}.jsonl'
    logs = log_file.read_text() if log_file.exists() else 'No logs today'

    # Generate briefing
    briefing = f'''---
generated: {today.isoformat()}
period: {week_start} to {week_end}
type: ceo_briefing
---

# 📊 Monday Morning CEO Briefing
### Week of {week_start} to {week_end}

---

## 🎯 Executive Summary
Your AI Employee has been running autonomously this week, processing emails,
managing tasks, and keeping your business operations on track.

---

## 💰 Financial Overview
{accounting}

---

## ✅ Completed This Week
Total tasks completed: {len(done_files)}

'''
    for f in done_files[-10:]:  # Last 10 completed tasks
        briefing += f'- {f.stem}\n'

    briefing += f'''
---

## ⏳ Pending Approvals
Items waiting for your review: {len(pending_files)}

'''
    for f in pending_files:
        briefing += f'- {f.stem}\n'

    briefing += f'''
---

## 🎯 Business Goals Status
{goals}

---

## 🔍 Proactive Suggestions
'''

    # Check for subscription waste from accounting
    if 'notion.so' in accounting:
        briefing += '- 💡 Notion subscription detected — review if still needed\n'
    if 'adobe.com' in accounting:
        briefing += '- 💡 Adobe CC subscription detected — review usage\n'

    briefing += f'''
---

## 📅 Action Items for This Week
- [ ] Review {len(pending_files)} pending approval(s)
- [ ] Update Business_Goals.md with current MTD revenue
- [ ] Review completed tasks and archive if needed

---
*Generated automatically by AI Employee v1.0*
*{today.strftime("%A, %B %d, %Y at %I:%M %p")}*
'''

    # Save briefing
    briefing_dir = VAULT / 'Briefings'
    briefing_dir.mkdir(exist_ok=True)
    briefing_file = briefing_dir / f'{today.strftime("%Y-%m-%d")}_Monday_Briefing.md'
    briefing_file.write_text(briefing)
    print(f'✅ CEO Briefing generated: {briefing_file.name}')
    return briefing_file

if __name__ == '__main__':
    f = generate_briefing()
    print(f'\n--- BRIEFING PREVIEW ---\n')
    print(f.read_text()[:500] + '...')
