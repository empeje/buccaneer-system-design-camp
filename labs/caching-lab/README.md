# Caching lab

Needs only Python 3.8+. No installs.

## Run it

Terminal 1, no cache:

```bash
python3 app.py --no-cache
```

Terminal 2:

```bash
python3 loadtest.py --requests 200 --concurrency 20
```

Stop the server (Ctrl+C), then repeat with the cache on:

```bash
python3 app.py --ttl 30
python3 loadtest.py --requests 200 --concurrency 20
```

## What to observe

1. Compare p50, p95, p99 and throughput with and without the cache.
2. Check `server stats` for the hit rate (hits / (hits + misses)).
3. Why is p99 still high with the cache on? (Hint: look at misses on a cold cache.)

## Experiments

- `--keys 5` vs `--keys 5000`: how does the number of distinct keys change the hit rate?
- `--ttl 1`: what happens to the hit rate and to the database load?
- `--db-latency 0.2`: how much more does the cache help when the database is slower?
- Run the load test twice against one server. What changed on the second run?

## Stretch

- Add request coalescing so concurrent misses on one key hit the database only once. Measure `db_reads`.
- Add a `POST /product/<id>` that invalidates the cache entry.
- Add jitter to the TTL to avoid synchronized expiry.
