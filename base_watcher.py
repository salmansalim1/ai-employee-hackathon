# base_watcher.py
import time, logging, os
from pathlib import Path
from abc import ABC, abstractmethod
from dotenv import load_dotenv

load_dotenv()

class BaseWatcher(ABC):
    def __init__(self, check_interval: int = 60):
        self.vault_path = Path(os.getenv('VAULT_PATH', '~/AI_Employee_Vault'))
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            level=os.getenv('LOG_LEVEL', 'INFO'),
            format='%(asctime)s %(name)s %(levelname)s %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'watcher.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.__class__.__name__)
        self.needs_action.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def check_for_updates(self) -> list:
        pass

    @abstractmethod
    def create_action_file(self, item) -> Path:
        pass

    def run(self):
        self.logger.info(f'Starting {self.__class__.__name__} (interval={self.check_interval}s)')
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    fp = self.create_action_file(item)
                    self.logger.info(f'Created action file: {fp.name}')
            except Exception as e:
                self.logger.error(f'Error in watch loop: {e}', exc_info=True)
            time.sleep(self.check_interval)
