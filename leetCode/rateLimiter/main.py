from collections import defaultdict, deque
from threading import Lock
import time
from time import sleep


class RateLimiter:
    def __init__(self):
        self.previous_req_by_user = defaultdict(deque)
        self.lock_by_user = defaultdict(Lock)

    def allow_request(self, user_id) -> bool:
        with self.lock_by_user[user_id]:
            self.__clean_past_history(user_id)

            if self.previous_req_by_user[user_id] and len(self.previous_req_by_user[user_id]) >= 3:
                return False

            self.previous_req_by_user[user_id].append(time.time())

            return True

    def __clean_past_history(self, user_id):
        now = time.time()
        while self.previous_req_by_user[user_id]:
            if now - self.previous_req_by_user[user_id][0] > 10:
                self.previous_req_by_user[user_id].popleft()
            else:
                break


if __name__ == '__main__':
    rate_limiter = RateLimiter()
    result = rate_limiter.allow_request(1)
    print(f'USER 1 CALL 1: should succeed {result}')
    result = rate_limiter.allow_request(1)
    print(f'USER 1 CALL 2: should succeed {result}')
    result = rate_limiter.allow_request(1)
    print(f'USER 1 CALL 3: should succeed {result}')
    result = rate_limiter.allow_request(1)
    print(f'USER 1 CALL 4: should fail {result}')
    result = rate_limiter.allow_request(2)
    print(f'USER 2 CALL 1: should succeed {result}')
    result = rate_limiter.allow_request(2)
    print(f'USER 2 CALL 2: should succeed {result}')
    result = rate_limiter.allow_request(2)
    print(f'USER 3 CALL 3: should succeed {result}')
    result = rate_limiter.allow_request(2)
    print(f'USER 3 CALL 4: should fail {result}')
    sleep(10)
    result = rate_limiter.allow_request(1)
    print(f'USER 1 CALL 5: should succeed {result}')
