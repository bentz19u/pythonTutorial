from collections import deque
import threading


class TaskManager:
    def __init__(self):
        self.tasks = deque()
        self.lock = threading.Lock()

    def submit(self, task: int):
        self.tasks.append(task)

    def process_task(self, task: int):
        print(task)

    def worker(self):
        while True:
            with self.lock:
                if not self.tasks:
                    break
                task = self.tasks.popleft()

            self.process_task(task)


if __name__ == '__main__':
    tasks = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    manager = TaskManager()

    for task in tasks:
        manager.submit(task)

    thread1 = threading.Thread(target=manager.worker)
    thread2 = threading.Thread(target=manager.worker)
    thread1.start()
    thread2.start()
    thread1.join()
    thread2.join()
