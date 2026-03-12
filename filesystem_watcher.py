# filesystem_watcher.py
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import shutil, os, time, logging

load_dotenv()
vault = Path(os.getenv('VAULT_PATH'))
logging.basicConfig(level='INFO', format='%(asctime)s %(message)s')
logger = logging.getLogger('FSWatcher')

class DropHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return
        src = Path(event.src_path)
        dest = vault / 'Needs_Action' / f'FILE_{src.name}'
        shutil.copy2(src, dest)
        meta = vault / 'Needs_Action' / f'FILE_{src.stem}.md'
        meta.write_text(f'''---
type: file_drop
original_name: {src.name}
size_bytes: {src.stat().st_size}
dropped: {datetime.now().isoformat()}
status: pending
---

New file dropped for processing: {src.name}

## Suggested Actions
- [ ] Identify file type and purpose
- [ ] Extract relevant data
- [ ] Log findings to Dashboard.md
''')
        logger.info(f'Picked up dropped file: {src.name}')

if __name__ == '__main__':
    drop_path = vault / 'Drop'
    drop_path.mkdir(exist_ok=True)
    observer = Observer()
    observer.schedule(DropHandler(), str(drop_path), recursive=False)
    observer.start()
    logger.info(f'Watching drop folder: {drop_path}')
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
