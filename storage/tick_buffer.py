from collections import deque

class TickBuffer:
    def __init__(self, max_size=100000):
        self.buffer = deque(maxlen=max_size)

    def add_tick(self, tick):
        self.buffer.append(tick)

    def get_all(self):
        return list(self.buffer)

    def size(self):
        return len(self.buffer)
