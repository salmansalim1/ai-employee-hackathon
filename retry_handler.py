# retry_handler.py — Graceful error recovery with exponential backoff
import time, logging, functools
from datetime import datetime
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()
VAULT = Path(os.getenv('VAULT_PATH'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('RetryHandler')

def with_retry(max_retries=3, base_delay=5, exceptions=(Exception,)):
    """Decorator for automatic retry with exponential backoff"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_error = e
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f'Attempt {attempt+1}/{max_retries} failed: {e}')
                    if attempt < max_retries - 1:
                        logger.info(f'Retrying in {delay}s...')
                        time.sleep(delay)
            log_failure(func.__name__, str(last_error))
            raise last_error
        return wrapper
    return decorator

def log_failure(function_name: str, error: str):
    """Log failures to vault"""
    try:
        log_dir = VAULT / 'Logs'
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / 'errors.md'
        with open(log_file, 'a') as f:
            f.write(f'\n## {datetime.now().strftime("%Y-%m-%d %H:%M")}\n')
            f.write(f'**Function**: {function_name}\n')
            f.write(f'**Error**: {error}\n')
            f.write(f'**Action**: Max retries exceeded, logged for review\n')
            f.write('---\n')
    except:
        pass

def safe_execute(func, *args, fallback=None, **kwargs):
    """Execute function safely, return fallback on failure"""
    try:
        return func(*args, **kwargs)
    except Exception as e:
        logger.error(f'Safe execute failed for {func.__name__}: {e}')
        log_failure(func.__name__, str(e))
        return fallback

class CircuitBreaker:
    """Prevents hammering failing services"""
    def __init__(self, failure_threshold=5, recovery_timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.last_failure_time = None
        self.state = 'closed'  # closed=normal, open=blocked

    def call(self, func, *args, **kwargs):
        if self.state == 'open':
            elapsed = time.time() - self.last_failure_time
            if elapsed > self.recovery_timeout:
                self.state = 'half-open'
                logger.info('Circuit breaker half-open, trying again...')
            else:
                raise Exception(f'Circuit breaker OPEN — service unavailable ({int(self.recovery_timeout - elapsed)}s remaining)')

        try:
            result = func(*args, **kwargs)
            if self.state == 'half-open':
                self.state = 'closed'
                self.failure_count = 0
                logger.info('Circuit breaker closed — service recovered!')
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold:
                self.state = 'open'
                logger.error(f'Circuit breaker OPEN after {self.failure_count} failures!')
            raise e

# Global circuit breakers for each service
gmail_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=300)
linkedin_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=300)
odoo_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=300)

if __name__ == '__main__':
    print('Testing retry handler...')

    @with_retry(max_retries=3, base_delay=1)
    def test_function(fail_count=[0]):
        fail_count[0] += 1
        if fail_count[0] < 3:
            raise Exception(f'Simulated failure #{fail_count[0]}')
        return 'Success!'

    result = test_function()
    print(f'✅ Retry handler working: {result}')
    print('✅ Circuit breakers initialized for Gmail, LinkedIn, Odoo')
