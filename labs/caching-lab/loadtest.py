"""Minimal load tester (Python 3 standard library only).

    python3 loadtest.py --requests 200 --concurrency 20 --keys 50

Picks keys with a skew (some products are hot), fires requests from a thread
pool, and prints latency percentiles and throughput.
"""
import argparse
import json
import random
import statistics
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def one_request(base, key):
    start = time.perf_counter()
    with urllib.request.urlopen(f"{base}/product/{key}", timeout=10) as r:
        r.read()
    return (time.perf_counter() - start) * 1000  # ms


def pct(sorted_vals, q):
    i = min(len(sorted_vals) - 1, int(round(q / 100 * (len(sorted_vals) - 1))))
    return sorted_vals[i]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8080")
    p.add_argument("--requests", type=int, default=200)
    p.add_argument("--concurrency", type=int, default=20)
    p.add_argument("--keys", type=int, default=50, help="number of distinct products")
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args()

    rng = random.Random(a.seed)
    # Skewed popularity: low ids are requested far more often (Zipf-like).
    weights = [1 / (i + 1) for i in range(a.keys)]
    keys = rng.choices(range(1, a.keys + 1), weights=weights, k=a.requests)

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=a.concurrency) as pool:
        lat = sorted(pool.map(lambda k: one_request(a.url, k), keys))
    elapsed = time.perf_counter() - t0

    print(f"requests:    {a.requests}  concurrency: {a.concurrency}  keys: {a.keys}")
    print(f"throughput:  {a.requests / elapsed:.1f} req/s")
    print(f"mean:        {statistics.mean(lat):.1f} ms")
    for q in (50, 95, 99):
        print(f"p{q}:         {pct(lat, q):.1f} ms")
    try:
        with urllib.request.urlopen(f"{a.url}/stats", timeout=5) as r:
            print("server stats:", json.loads(r.read()))
    except Exception:
        pass


if __name__ == "__main__":
    main()
