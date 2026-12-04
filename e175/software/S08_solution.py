class TokenBucket:
    def __init__(self, rate, capacity):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.last = None

    def _refill(self, now):
        if self.last is None:
            self.last = now
            return
        elapsed = now - self.last
        if elapsed > 0:
            self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
            self.last = now

    def allow(self, now, tokens=1):
        self._refill(now)
        if self.tokens >= tokens:
            self.tokens -= tokens
            return True
        return False