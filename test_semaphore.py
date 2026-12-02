import unittest
from threading import Semaphore, Thread, Lock
import time

class SemaphoreCapacityTests(unittest.TestCase):
    def test_permits_never_exceed_capacity(self):
        capacity = 4
        sem = Semaphore(capacity)
        lock = Lock()
        occupied = 0
        maximum = 0

        def worker():
            nonlocal occupied, maximum
            sem.acquire()
            with lock:
                occupied += 1
                maximum = max(maximum, occupied)
            time.sleep(0.03)
            with lock:
                occupied -= 1
            sem.release()

        threads = [Thread(target=worker) for _ in range(12)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertLessEqual(maximum, capacity)
        self.assertEqual(occupied, 0)

    def test_capacity_four(self):
        sem = Semaphore(4)
        acquired = [sem.acquire(blocking=False) for _ in range(5)]
        self.assertEqual(sum(acquired), 4)
        for ok in acquired:
            if ok:
                sem.release()

if __name__ == "__main__":
    unittest.main()
