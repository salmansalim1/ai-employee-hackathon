# 🤖 Personal AI Employee — Hackathon Project

An autonomous AI agent that manages your business operations 24/7 — reading emails, managing tasks, posting on social media, and generating weekly CEO briefings.

## 🏆 Hackathon Tier: Gold

## 🎯 What It Does

- **📧 Gmail** — Reads and prioritizes emails automatically every 2 minutes
- **📋 Task Management** — Creates action plans for every task
- **✅ Approval Workflow** — Asks human permission before sensitive actions
- **💼 Odoo ERP** — Creates invoices and tracks payments automatically
- **📱 LinkedIn** — Posts business updates automatically (live!)
- **🐦 Twitter/X** — Posts weekly updates automatically
- **📘 Facebook/Instagram** — Posts business updates automatically
- **📊 CEO Briefing** — Generates Monday morning business report
- **🔄 Ralph Loop** — Autonomous multi-task completion loop
- **⚡ Error Recovery** — Circuit breakers and exponential backoff

## 🏗️ Architecture
```
Gmail/WhatsApp/Files
        ↓
   WATCHERS (Python)
        ↓
  OBSIDIAN VAULT
  /Needs_Action/
        ↓
  RALPH WIGGUM LOOP
        ↓
   GEMINI CLI (AI Brain - Free)
        ↓
    ┌─────────────┐
    ↓             ↓
/Plans/    /Pending_Approval/
                  ↓
          HUMAN REVIEWS
                  ↓
            /Approved/
                  ↓
           ACTIONS EXECUTE
           (LinkedIn/Odoo/Email)
                  ↓
            /Done/ + Logs
```

## 🛠️ Tech Stack

- **AI Brain**: Google Gemini CLI (free, 1000 req/day)
- **Language**: Python 3.13 + UV package manager
- **Process Manager**: PM2 (runs 24/7)
- **ERP**: Odoo 17 Community (free, self-hosted)
- **APIs**: Gmail, LinkedIn, Twitter/X, Odoo
- **Storage**: Obsidian Vault (markdown files)
- **OS**: Windows 11 + WSL2 Ubuntu

## 📁 Project Structure
```
ai-employee/
├── orchestrator.py          # Master process
├── gmail_watcher.py         # Gmail monitoring
├── filesystem_watcher.py    # File system monitoring
├── whatsapp_watcher.py      # WhatsApp monitoring
├── ralph_loop.py            # Autonomous task loop
├── linkedin_poster.py       # LinkedIn automation
├── twitter_poster.py        # Twitter automation
├── social_media_poster.py   # Facebook/Instagram
├── odoo_connector.py        # Odoo ERP integration
├── ceo_briefing.py          # Weekly CEO report
├── retry_handler.py         # Error recovery
├── audit_logger.py          # Action logging
└── ecosystem.config.js      # PM2 configuration
```

## 🚀 Quick Start
```bash
# Clone repo
git clone https://github.com/salmansalim1/ai-employee-hackathon

# Install dependencies
cd ai-employee
uv sync

# Set up environment
cp .env.example .env
# Edit .env with your API keys

# Start all processes
pm2 start /mnt/f/hackathon/ai-employee/ecosystem.config.js

# Run AI on tasks
cd AI_Employee_Vault
gemini
```

## 💰 Cost

**Total running cost: $0/month**
- Gemini CLI: Free (1000 req/day)
- Odoo Community: Free (self-hosted)
- Gmail API: Free
- LinkedIn API: Free
- PM2: Free

## 👤 Author

**M. Salman Desinga**
- GitHub: [@salmansalim1](https://github.com/salmansalim1)

## 📄 License

MIT License
