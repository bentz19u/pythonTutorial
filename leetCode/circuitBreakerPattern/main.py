from typing import Literal
from collections import deque
from datetime import datetime
from enum import Enum
from threading import Lock
import time


def call(throw_error=False) -> str:
    if throw_error:
        raise ValueError('ERROR')

    return 'OK'


class StateEnum(Enum):
    CLOSED = 'CLOSED'
    OPEN = 'OPEN'
    HALF_OPEN = 'HALF_OPEN'


class CircuitBreaker:
    def __init__(self, max_fail_count=3, base_timer=30):
        self.state: Literal[StateEnum.CLOSED, StateEnum.OPEN, StateEnum.HALF_OPEN] = StateEnum.CLOSED
        self.max_fail_count = max_fail_count
        self.failures = deque()
        self.base_timer = base_timer
        self.timer_start = None
        self.lock = Lock()

    def call_api(self, throw_error=False) -> bool:
        print(f'API has been called, state: {self.state}, failures: {self.failures}')

        is_allowed = False

        with self.lock:
            if self.state == StateEnum.CLOSED:
                is_allowed = True

            elif self.state == StateEnum.OPEN:
                now = datetime.now().timestamp()
                if now - self.timer_start > self.base_timer:
                    is_allowed = True
                    self.state = StateEnum.HALF_OPEN

        if not is_allowed:
            print(f'is not allowed to make the call: {self.state}, failures: {self.failures}')
            return False

        try:
            call(throw_error)
            with self.lock:
                self.handle_success()
            return True
        except ValueError:
            with self.lock:
                self.handle_failure()

        return False

    def handle_success(self):
        print('Success detected')

        if self.state == StateEnum.HALF_OPEN:
            self.state = StateEnum.CLOSED
            self.failures.clear()

        print(f'Success done, state: {self.state}, failures: {self.failures}')

    def handle_failure(self):
        print('Failure detected')
        if self.state == StateEnum.HALF_OPEN:
            self.state = StateEnum.OPEN
            self.timer_start = datetime.now().timestamp()
            return

        now = datetime.now().timestamp()
        self.failures.append(now)

        while self.failures:
            curr = self.failures[0]
            if now - curr > 60:
                self.failures.popleft()
            else:
                break

        if len(self.failures) >= self.max_fail_count:
            self.state = StateEnum.OPEN
            self.timer_start = datetime.now().timestamp()

        print(f'failures: {self.failures}, state: {self.state}')


if __name__ == '__main__':
    circuit = CircuitBreaker(3, 2)
    circuit.call_api(True)
    circuit.call_api(True)
    circuit.call_api(True)
    circuit.call_api(True)
    circuit.call_api(False)
    time.sleep(3)
    circuit.call_api(False)
