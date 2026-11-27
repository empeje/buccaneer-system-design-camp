"""Caching lab server (Python 3 standard library only).

A tiny key-value "product" API backed by a deliberately slow fake database.
Run with or without a cache and compare latency percentiles with loadtest.py.

    python3 app.py --no-cache          # every request hits the slow "database"
    python3 app.py --ttl 5             # cache-aside with a 5 second TTL
    python3 app.py --db-latency 0.1    # make the database slower (seconds)

Endpoints:
    GET /product/<id>   fetch a product (id 1..N)
    GET /stats          hit/miss counters
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

args = None
cache = {}  # key -> (value, expires_at)
lock = threading.Lock()
stats = {"hits": 0, "misses": 0, "db_reads": 0}


def slow_db_read(product_id):
    """Pretend database: sleeps to simulate a query, then returns a row."""
    time.sleep(args.db_latency)
    with lock:
        stats["db_reads"] += 1
    return {"id": product_id, "name": f"Product {product_id}", "price_cents": 1000 + product_id}


def get_product(product_id):
    if args.no_cache:
        return slow_db_read(product_id)
    now = time.time()
    with lock:
        entry = cache.get(product_id)
        if entry and entry[1] > now:
            stats["hits"] += 1
            return entry[0]
        stats["misses"] += 1
    value = slow_db_read(product_id)  # cache-aside: miss -> read DB -> fill cache
    with lock:
        cache[product_id] = (value, time.time() + args.ttl)
    return value


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/stats":
            with lock:
                return self._send(200, dict(stats))
        if self.path.startswith("/product/"):
            try:
                pid = int(self.path.rsplit("/", 1)[1])
            except ValueError:
                return self._send(400, {"error": "bad id"})
            return self._send(200, get_product(pid))
        self._send(404, {"error": "not found"})

    def log_message(self, *_):  # keep the console quiet during load tests
        pass


def main():
    global args
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--no-cache", action="store_true", help="disable the cache")
    p.add_argument("--ttl", type=float, default=30.0, help="cache TTL in seconds")
    p.add_argument("--db-latency", type=float, default=0.05, help="fake DB latency in seconds")
    args = p.parse_args()
    mode = "no cache" if args.no_cache else f"cache-aside, ttl={args.ttl}s"
    print(f"Serving on http://localhost:{args.port} ({mode}, db latency {args.db_latency}s)")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.request_queue_size = 128  # default backlog (5) resets connections under load
    server.socket.listen(128)
    server.serve_forever()


if __name__ == "__main__":
    main()
