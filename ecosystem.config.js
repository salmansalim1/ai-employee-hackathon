module.exports = {
  apps: [
    {
      name: 'orchestrator',
      script: '/mnt/f/hackathon/ai-employee/run_orchestrator.sh',
      watch: false,
      autorestart: true,
      max_restarts: 10,
      env: { PYTHONUNBUFFERED: '1' }
    },
    {
      name: 'gmail-watcher',
      script: '/mnt/f/hackathon/ai-employee/run_gmail.sh',
      watch: false,
      autorestart: true,
      max_restarts: 10
    },
    {
      name: 'fs-watcher',
      script: '/mnt/f/hackathon/ai-employee/run_fswatcher.sh',
      watch: false,
      autorestart: true
    }
  ]
};
