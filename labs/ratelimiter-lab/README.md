# Rate limiter lab

Python 3 only. A per-key rate limiter: fixed window vs. token bucket.

```bash
python3 limiter.py          # boundary-burst demo
python3 limiter.py --test   # checks
```

## Questions

1. Why does the fixed window let about 200 requests through in 0.2 seconds?
2. The token bucket allows bursts up to its capacity. Is that a feature or a bug for your API? When is each right?
3. In this lab the state lives in a Python dict. What breaks when you run two API servers? (Hint: one atomic operation per request in a shared store.)
4. If the shared store is down, do you fail open or closed? Argue for one.

## Stretch

- Implement a sliding-window log or counter and compare memory use.
- Make `TokenBucket.allow` thread-safe and run it from 20 threads.
