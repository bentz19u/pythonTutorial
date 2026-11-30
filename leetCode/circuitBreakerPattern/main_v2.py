from collections import deque
import time
from enum import Enum


def call(throw_http_code=None) -> bool:
    if throw_http_code:
        raise ValueError(throw_http_code)

    return True


class StatusEnum(Enum):
    CLOSED = 'CLOSED'
    OPEN = 'OPEN'


class CircuitBreaker:
    def __init__(self, max_failures=3, failure_lifespan=60, base_cooldown_timer=30):
        self.failures = deque()
        self.status = StatusEnum.CLOSED
        self.max_failures = max_failures
        self.failure_lifespan = failure_lifespan
        self.base_cooldown_timer = base_cooldown_timer
        self.cooldown_timer = None

    def do_call_api(self, error_code) -> bool:
        if self.status == StatusEnum.OPEN:
            now = time.time()
            if now - self.cooldown_timer > self.base_cooldown_timer:
                self.status = StatusEnum.CLOSED
                self.cooldown_timer = None
            else:
                return False

        try:
            call(error_code)
            self.handle_success()
        except ValueError as e:
            print(e)
            self.handle_failure(e)
            return False

        return True

    def handle_success(self):
        self.failures.clear()

    def handle_failure(self, http_code):
        match http_code:
            case 200:
                return
            case 201:
                return
            case 400:
                return

        now = time.time()

        while self.failures:
            if now - self.failures[0] > self.failure_lifespan:
                self.failures.popleft()
            else:
                break

        self.failures.append(now)

        if len(self.failures) >= self.max_failures:
            self.status = StatusEnum.OPEN
            self.cooldown_timer = time.time()


if __name__ == '__main__':
    cb = CircuitBreaker()
    cb.do_call_api(500)
    cb.do_call_api(500)
    cb.do_call_api(500)
    cb.do_call_api(500)
