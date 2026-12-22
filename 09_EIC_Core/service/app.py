"""World B's service: a real lookup server that defends its own response time.

Each request takes a worker, finds its answer in the cache or asks the dependency
over a pool of open connections, does a little work and replies.

It protects itself. When requests queue, it adds burst workers, and each burst
worker spends burst credit, as on a cloud machine with burstable capacity. While
credit lasts, clients see normal response times. When it runs out, the queue
overflows and requests are lost for good.

Four faults can be planted. Each one makes requests hold a worker for longer, so
from outside they look alike: burst workers climb while response time holds.

  leak    connections to the dependency are not returned
  stuck   background tasks take workers and never finish
  evict   the cache forgets every entry at once
  slow    (planted in the dependency) lookups take much longer
"""
import argparse
import asyncio
from collections import deque
import json
import os
import random
import time

from http_lite import Connection, serve

WORK_S = 0.030
UNPACK_S = 0.028            # preparing a fresh answer for the cache
HANDSHAKE_S = 0.160         # opening a new connection to the dependency
QUEUE_LIMIT = 30
POOL_SIZE = 12
CACHE_SECONDS = 2.0
STUCK_LIMIT = 2


class Service:
    def __init__(self, args):
        self.args = args
        self.rng = random.Random(args.seed)
        self.dependency, self.standby = args.dependency, args.standby
        self.workers = args.workers         # normal workers
        self.burst = 0                      # extra workers in use now
        self.credit = args.credit
        self.busy = 0
        self.stuck = 0
        self.queue = deque()
        self.cache = {}
        self.pool = []
        self.open_connections()
        self.leak = self.evict = self.sticking = False
        self.paused_until = 0.0
        self.count = dict(served=0, lost=0, busy_s=0.0, waited_s=0.0, started=0, credit_used=0.0, credit_refilled=0.0, hits=0, lookups=0,
                          finished=0, held_s=0.0)

    def open_connections(self):
        for connection in self.pool:
            connection.close()
        self.pool = [Connection(self.dependency) for _ in range(POOL_SIZE)]

    # --- the service's own defence ---------------------------------------
    def limit(self):
        return self.workers + self.burst

    async def defend(self):
        last = time.monotonic()
        stick_at = last
        while True:
            await asyncio.sleep(0.05)
            now = time.monotonic()
            step, last = now - last, now
            used = min(self.credit, self.burst * step)
            refilled = 0.0 if self.burst else min(self.args.credit - self.credit, self.args.refill * step)
            self.credit += refilled - used
            self.count["credit_used"] += used
            self.count["busy_s"] += (self.busy + self.stuck) * step
            self.count["credit_refilled"] += refilled
            if self.credit <= 1e-9:
                self.burst = 0
            elif self.queue and self.burst < self.args.max_burst:
                self.burst += 1
            elif not self.queue and self.busy + self.stuck < self.limit() - 1 and self.burst:
                self.burst -= 1
            if self.sticking and now >= stick_at and self.stuck < STUCK_LIMIT:
                self.stuck += 1
                stick_at = now + 1.0
            self.wake()

    def wake(self):
        while self.queue and self.busy + self.stuck < self.limit():
            self.busy += 1
            self.queue.popleft().set_result(None)

    # --- one request ------------------------------------------------------
    async def work(self, item):
        if len(self.queue) >= QUEUE_LIMIT:
            self.count["lost"] += 1
            return 503, {}
        asked, turn = time.monotonic(), asyncio.get_running_loop().create_future()
        self.queue.append(turn)
        self.wake()
        await turn
        started = time.monotonic()
        self.count["started"] += 1
        self.count["waited_s"] += started - asked
        try:
            pause = self.paused_until - time.monotonic()
            if pause > 0:
                await asyncio.sleep(pause)
            value = await self.lookup(item)
            await asyncio.sleep(WORK_S)
            self.count["served"] += 1
            return 200, dict(value=value)
        except (OSError, asyncio.IncompleteReadError):
            self.count["lost"] += 1
            return 502, {}
        finally:
            self.count["finished"] += 1
            self.count["held_s"] += time.monotonic() - started
            self.busy -= 1
            self.wake()

    async def lookup(self, item):
        self.count["lookups"] += 1
        value, until = self.cache.get(item, (None, 0.0))
        if time.monotonic() < until and not self.evict:
            self.count["hits"] += 1
            return value
        if self.pool:
            connection = self.pool.pop()
        else:
            await asyncio.sleep(HANDSHAKE_S)
            connection = None
        kept = connection or Connection(self.dependency)
        returned = False
        try:
            code, body = await kept.get(f"/item?id={item}")
            if code != 200:
                raise ConnectionError(code)
            returned = connection is not None
        finally:
            leaked = self.leak and self.rng.random() < 0.6
            current = kept.port == self.dependency
            if not returned or leaked or not current:
                kept.close()
            if returned and not leaked:
                self.pool.append(kept if current else Connection(self.dependency))
        await asyncio.sleep(UNPACK_S)
        self.cache[item] = (body["value"], time.monotonic() + CACHE_SECONDS)
        return body["value"]

    # --- repairs: each one is real and each one briefly stops the work ----
    def repair(self, name):
        self.paused_until = time.monotonic() + self.args.repair_pause
        if name == "restart_connections":
            self.leak = False
            self.open_connections()
        elif name == "recycle_workers":
            self.sticking, self.stuck = False, 0
        elif name == "rebuild_cache":
            self.evict, self.cache = False, {}
        elif name == "switch_dependency":
            # Lost connections stay lost: changing who answers does not mend a leak.
            self.dependency, self.standby = self.standby, self.dependency
            for connection in self.pool:
                connection.close()
            self.pool = [Connection(self.dependency) for _ in self.pool]
        else:
            return 404, {}
        return 200, {}

    def plant(self, fault):
        if fault not in ("leak", "stuck", "evict"):
            return 404, {}
        setattr(self, "sticking" if fault == "stuck" else fault, True)
        return 200, {}

    async def handle(self, path, query):
        if path == "/work":
            return await self.work(query["id"])
        if path == "/state":
            pages = int(open("/proc/self/statm", encoding="ascii").read().split()[1])
            return 200, dict(self.count, clock=time.monotonic(), memory_mb=pages * os.sysconf("SC_PAGE_SIZE") / 1e6, credit=self.credit, burst=self.burst, busy=self.busy, stuck=self.stuck,
                             queue=len(self.queue), free_connections=len(self.pool), workers=self.workers)
        if path == "/repair":
            return self.repair(query["name"])
        if path == "/plant":
            return self.plant(query["fault"])
        if path == "/time_dependency":
            started = time.monotonic()
            probe = Connection(self.dependency)
            await probe.get("/item?id=probe")
            probe.close()
            return 200, dict(ms=(time.monotonic() - started) * 1000)
        return 404, {}


def main():
    parser = argparse.ArgumentParser()
    for name in ("dependency", "standby", "seed", "workers", "max-burst"):
        parser.add_argument(f"--{name}", type=int, required=True)
    for name in ("credit", "refill", "repair-pause"):
        parser.add_argument(f"--{name}", type=float, required=True)
    service = Service(parser.parse_args())

    async def run():
        defence = asyncio.create_task(service.defend())
        await serve(service.handle, lambda port: print(json.dumps(dict(port=port)), flush=True))
        await defence

    asyncio.run(run())


if __name__ == "__main__":
    main()
