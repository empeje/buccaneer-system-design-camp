# Module 1: The physical limits and estimation

**Time:** about 4 hours. **Prerequisites:** Module 0.

## Learning objectives

- Explain why anything is hard: the limits of one machine and of the network.
- Use the rough ratios between memory, SSD and network to reason about caching and data placement.
- Do a back-of-envelope estimate and say what it means for the design.
- Compute availability for components in series and in parallel.

## 1. Why anything is hard

One machine is bounded in four ways: **CPU, memory, disk, network**. Hitting any of them is the reason you need more machines.

- **Memory is about 1,000x faster than SSD, and SSD is about 1,000x faster than a cross-region network round trip.** The numbers are rough; the ratios drive caching and data placement.
- **The network is unreliable:** calls can be slow, lost, duplicated or reordered. Distributed systems are hard because of this, not because of the diagrams.
- **Light is slow:** cross-continent latency is tens to hundreds of milliseconds and cannot be optimized away. Only data placement (CDN, regional copies) helps.
- **Failure is normal at scale:** with enough machines, something is always broken.

> Name the bottleneck before you name the box.

| Operation | Approximate time |
|---|---|
| Read from memory | 100 ns |
| SSD random read | 100 µs |
| Round trip in the same data center | 0.5 ms |
| Round trip across continents | 150 ms |

**The slowed-down clock.** If a memory read took 1 second, an SSD read would take about 17 minutes and a cross-region round trip about 11 days. That is why "check the cache first" is worth a whole component.

**When one machine is enough.** A 2 GB product catalog fits in memory on one cheap server: no sharding needed. A 5 TB catalog does not: now you need disk, replicas or partitions. The data size, not the product name, forces the architecture.

## 2. Latency vs. throughput

- **Latency:** how long one request takes. Report percentiles (p50, p95, p99), not averages.
- **Throughput:** how many requests per second the system sustains.

Batching raises throughput and hurts latency. When requests arrive faster than they are served, a queue builds and latency grows without bound.

## 3. Estimation as a tool, not a ritual

The purpose is to decide **one machine or many**, **memory or disk**, **cache or not**. Not to be accurate.

Method:

1. Users x actions per user per day, divided by about 100,000 seconds per day, gives average QPS.
2. Multiply by 2 to 10 for peak.
3. Item size x count x retention gives storage.
4. **Then say what it means:** "about 2k read QPS: one cache and a few replicas, no sharding yet."

Round aggressively, write units, and sanity check against a number you know. Self-correcting out loud ("that seems high, let me recheck") reads as a strength.

### Worked example: a podcast app that logs listening events

- 10M daily users x 20 events a day (play, pause, seek, finish) = 200M events a day.
- 200M / 100k seconds = about 2,000 events per second on average; say 10,000 at peak.
- Each event about 200 bytes: 200M x 200 B = 40 GB a day, about 15 TB a year.
- **What it means:** this is write-heavy and append-only. A single relational node writing 10k rows per second is risky, so put a queue in front and write batches to an append-friendly store, partitioned by time. Reads (analytics) are rare, so no cache is needed.

Compare the library app from Module 0: about 1 write per second. Same method, completely different architecture.

![Comic: a person says, that's about 2,000 requests per second. The captain asks, and what does that mean for the design? The person guesses, that I did the math correctly? The captain says, say it: one cache, a few replicas, no sharding yet. Caption: Numbers must change a decision.](assets/comics/what-it-means.svg)

## 4. Availability

| Availability | Downtime per year |
|---|---|
| 99% | 3.65 days |
| 99.9% | 8.8 hours |
| 99.99% | 52 minutes |
| 99.999% | 5 minutes |

Components in series multiply: two 99.9% services in a row give about 99.8%. Redundancy in parallel improves it: two 99% replicas give 1 - 0.01 x 0.01 = 99.99%, if failures are independent.

## 5. Lab: see latency and percentiles

Run the caching lab (`labs/caching-lab`, Python 3 only, nothing to install):

```bash
cd labs/caching-lab
python3 app.py --no-cache          # terminal 1
python3 loadtest.py --requests 200 --concurrency 20   # terminal 2
```

Questions:

1. What are p50, p95 and p99? Why is p99 so different from the average?
2. Double the concurrency. What happens to latency and throughput?
3. Turn the cache on (`python3 app.py --ttl 30`). Which percentile improves most?

## 6. Live session (60 min)

Whiteboard together. Prompt: *estimate the load and storage for a chat app with 50M daily users.* State every assumption on the board and finish each estimate with "what it means".

## Homework

1. Estimate requests per second and storage per year for a URL shortener with 100M new URLs per month and a 100:1 read ratio. End with what it means for the design.
2. A service calls three dependencies in series, each 99.9% available. What is the best-case availability? Name one way to improve it.
3. A 2 GB catalog and a 5 TB catalog: for each, say one machine or many, and why.


## Check yourself

- [ ] I can estimate QPS and storage in 5 minutes and say what it means.
- [ ] I report percentiles, not averages.
- [ ] I can compute availability for series and parallel components.
