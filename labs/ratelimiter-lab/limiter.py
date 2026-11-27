"""Rate limiter lab (Python 3 standard library only).

Two limiters, both allowing 100 requests per 60 seconds per key:

- FixedWindow: counts requests in clock-aligned windows.
- TokenBucket: tokens refill steadily; bursts allowed up to the bucket size.

    python3 limiter.py          # run the boundary-burst demo
    python3 limiter.py --test   # run the checks

The clock is injected so the demo and tests are deterministic.
"""
import sys


class FixedWindow:
    def __init__(self, limit, window, clock):
        self.limit, self.window, self.clock = limit, window, clock
        self.state = {}  # key -> (window_start, count)

    def allow(self, key):
        now = self.clock()
        start = now - (now % self.window)
        w, count = self.state.get(key, (start, 0))
        if w != start:
            w, count = start, 0
        if count >= self.limit:
            self.state[key] = (w, count)
            return False
        self.state[key] = (w, count + 1)
        return True


class TokenBucket:
    def __init__(self, capacity, refill_per_sec, clock):
        self.capacity, self.rate, self.clock = capacity, refill_per_sec, clock
        self.state = {}  # key -> (tokens, last_ts)

    def allow(self, key):
        now = self.clock()
        tokens, last = self.state.get(key, (self.capacity, now))
        tokens = min(self.capacity, tokens + (now - last) * self.rate)
        if tokens < 1:
            self.state[key] = (tokens, now)
            return False
        self.state[key] = (tokens - 1, now)
        return True


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


def burst_at(limiter, clock, t, n, key="api-key-1"):
    clock.t = t
    return sum(limiter.allow(key) for _ in range(n))


def demo():
    print("Limit: 100 requests per 60 s. A client sends 100 requests at t=59.9 s and 100 more at t=60.1 s.\n")
    c1, c2 = Clock(), Clock()
    fw, tb = FixedWindow(100, 60, c1), TokenBucket(100, 100 / 60, c2)
    for name, lim, clk in (("fixed window", fw, c1), ("token bucket", tb, c2)):
        first = burst_at(lim, clk, 59.9, 100)
        second = burst_at(lim, clk, 60.1, 100)
        print(f"{name:<13} allowed {first} then {second}  (total {first + second} in 0.2 s)")
    print("\nThe fixed window lets about 2x the limit through around the boundary; the token bucket does not.")


def tests():
    c = Clock()
    fw = FixedWindow(100, 60, c)
    assert burst_at(fw, c, 10, 150) == 100, "limit is enforced inside a window"
    assert burst_at(fw, c, 61, 1) == 1, "a new window resets the count"
    c = Clock()
    fw = FixedWindow(100, 60, c)
    assert burst_at(fw, c, 59.9, 100) + burst_at(fw, c, 60.1, 100) == 200, "boundary burst is possible"
    c = Clock()
    tb = TokenBucket(100, 100 / 60, c)
    assert burst_at(tb, c, 0, 150) == 100, "bucket empties at capacity"
    assert burst_at(tb, c, 0.6, 5) == 1, "about 1 token refills in 0.6 s"
    c = Clock()
    tb = TokenBucket(100, 100 / 60, c)
    assert burst_at(tb, c, 59.9, 100) + burst_at(tb, c, 60.1, 100) < 110, "no boundary burst"
    print("all checks passed")


if __name__ == "__main__":
    tests() if "--test" in sys.argv else demo()
