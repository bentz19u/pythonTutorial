from multiprocessing import Process, JoinableQueue, Manager
from typing import List
import time


def check_throttle(timestamps, lock, ttl_seconds: int, max_items: int) -> None | float:
    with lock:
        now = time.time()

        while timestamps and now - timestamps[0] > ttl_seconds:
            timestamps.pop(0)

        if len(timestamps) >= max_items:
            return timestamps[0] + ttl_seconds - now

        timestamps.append(now)
        return None


class TaskManager:
    def __init__(self, ttl: int, max_items: int):
        self._ttl = ttl
        self._max_items = max_items

    def process_task(self, value):
        if value == 10:
            raise ValueError('We do not like 10 here')

        print(value)

    def worker(self, timestamps: List[int], lock, queue: JoinableQueue):
        while True:
            wait_until = check_throttle(timestamps, lock, self._ttl, self._max_items)
            if wait_until:
                time.sleep(wait_until)
                continue

            task, retry = queue.get()
            if task is None:
                queue.task_done()
                break

            try:
                self.process_task(task)
            except Exception as e:
                if retry < 3:
                    queue.put((task, retry + 1))
                else:
                    print(f"Task {task} failed 3 times already.")

            queue.task_done()


if __name__ == '__main__':
    with Manager() as manager:
        timestamps = manager.list()
        lock = manager.Lock()
        queue = JoinableQueue()

        tasks = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
        for task in tasks:
            queue.put((task, 0))

        num_processes = 3
        processes = []
        task_manager = TaskManager(1, 5)
        for _ in range(num_processes):
            process = Process(target=task_manager.worker, args=(timestamps, lock, queue))
            processes.append(process)
            process.start()

        queue.join()

        for _ in range(num_processes):
            queue.put((None, 0))

        for p in processes:
            p.join()
