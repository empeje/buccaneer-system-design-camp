"""Retry-storm lab (Python 3 standard library only, deterministic simulation).

A service recovers from a short outage. Many clients are waiting to retry.
Compare three retry strategies and watch what the recovering service sees.

    python3 sim.py
    python3 sim.py --clients 5000 --capacity 300 --outage 3

Time is measured in ticks (think: seconds). Each tick the service can accept at
most --capacity requests; the rest fail and must retry.
"""
import argparse
import random


def delay(strategy, attempt, rng, base=1, cap=64):
    if strategy == "immediate":
        return 1
    backoff = min(cap, base * 2 ** attempt)
    if strategy == "backoff":
        return backoff
    if strategy == "jitter":
        return 1 + rng.randint(0, backoff)  # "full jitter": random in [0, backoff]
    raise ValueError(strategy)


def simulate(strategy, clients, capacity, outage, seed=1, max_ticks=500):
    rng = random.Random(seed)
    next_try = {c: 0 for c in range(clients)}  # everyone starts at tick 0
    attempts = {c: 0 for c in range(clients)}
    total_requests = 0
    peak = 0
    tick = 0
    while next_try and tick < max_ticks:
        senders = [c for c, t in next_try.items() if t == tick]
        total_requests += len(senders)
        if tick > 0:  # tick 0 is the initial burst; we care about retry load
            peak = max(peak, len(senders))
        if tick >= outage:
            rng.shuffle(senders)
            accepted, rejected = senders[:capacity], senders[capacity:]
        else:
            accepted, rejected = [], senders  # service is down
        for c in accepted:
            del next_try[c]
        for c in rejected:
            attempts[c] += 1
            next_try[c] = tick + delay(strategy, attempts[c], rng)
        tick += 1
    return {"done_at_tick": tick, "total_requests": total_requests, "peak_retries": peak,
            "unfinished": len(next_try)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--clients", type=int, default=2000)
    p.add_argument("--capacity", type=int, default=200, help="requests the service accepts per tick")
    p.add_argument("--outage", type=int, default=2, help="ticks the service is fully down")
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args()
    print(f"{a.clients} clients, capacity {a.capacity}/tick, outage {a.outage} ticks\n")
    print(f"{'strategy':<10} {'finished at':>12} {'total requests':>15} {'peak retries/tick':>19}")
    for s in ("immediate", "backoff", "jitter"):
        r = simulate(s, a.clients, a.capacity, a.outage, a.seed)
        print(f"{s:<10} {r['done_at_tick']:>12} {r['total_requests']:>15} {r['peak_retries']:>19}")


if __name__ == "__main__":
    main()
