import queue
import threading
import time
from collections import deque
from time import sleep


class TaskManager:
    def __init__(self, workers_count):
        self.tasks = queue.Queue(maxsize=100)
        self.recent_tasks = deque()
        self.workers_count = workers_count
        self.lock = threading.Lock()

    def submit(self, task: int | None, retry: int = 0):
        self.tasks.put((task, retry))

    def process_task(self, task: int):
        print(task)

    def worker(self):
        while True:
            task, retry = self.tasks.get()

            if task is None:
                self.tasks.task_done()
                break

            self.check_throttle()

            try:
                self.process_task(task)
            except Exception as e:
                if retry < 3:
                    self.submit(task, retry + 1)
                else:
                    print(f"task {task} failed after retries")

            self.tasks.task_done()

    def check_throttle(self) -> None:
        while True:
            with self.lock:
                now = time.time()

                should_sleep = False
                wait_time = None

                while self.recent_tasks and now - self.recent_tasks[0] > 1:
                    self.recent_tasks.popleft()

                if len(self.recent_tasks) >= 5:
                    wait_time = self.recent_tasks[0] + 1 - now
                    should_sleep = True

                if not should_sleep:
                    self.recent_tasks.append(now)
                    break

            if should_sleep:
                sleep(wait_time)


if __name__ == '__main__':
    tasks = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    workers_count = 2
    manager = TaskManager(workers_count)

    threads = []
    for _ in range(workers_count):
        thread = threading.Thread(target=manager.worker)
        thread.start()
        threads.append(thread)

    for task in tasks:
        manager.submit(task)

    manager.tasks.join()

    for _ in range(workers_count):
        manager.submit(None)

    for thread in threads:
        thread.join()
