# Retry-storm lab

![Comic: a server says it is back online, a crowd of clients all shout RETRY at once, and the server goes back to bed. Caption: add jitter, spread the retries out.](../../assets/comics/retry-storm.svg)

Python 3 only. Shows why retries can make an outage worse.

```bash
python3 sim.py
```

You see three strategies recovering from the same outage:

- `immediate`: every failed client retries on the next tick.
- `backoff`: wait 1, 2, 4, 8... ticks. Clients that failed together retry together.
- `jitter`: wait a random time up to the backoff, so retries spread out.

## Questions

1. Which strategy sends the most total requests? Why does that matter to a service that is trying to recover?
2. Compare `peak retries/tick` for `backoff` and `jitter`. What does jitter fix that backoff does not?
3. Raise `--clients` to 10000. What changes?
4. Set `--capacity` above `--clients`. When does the choice of strategy stop mattering?

## Stretch

- Add a retry limit (give up after N attempts) and report how many clients never succeed.
- Add a circuit breaker: after K failures in a row, stop sending for a while.

Note: "finished at" equal to 500 means the simulation hit its time limit and some clients never finished.
