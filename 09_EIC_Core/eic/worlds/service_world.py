"""World B: a small, real computer service with one planted fault per case.

Four real processes: the service, the lookup server it depends on, a standby, and
this one, which sends it real requests. Harm is counted from what clients got.
Nothing is modelled. Only the choice and timing of the fault come from the seed,
so two runs of one case are close but never identical.

Reserve here is worker capacity. The pool is burst credit. Normal workers plus
what the credit can sustain over the window is what the pool supports; normal
plus the most burst workers allowed is what can be delivered; tasks that never
finish are an ongoing loss.
"""
import asyncio
import json
from pathlib import Path
import random
import statistics
import subprocess
import sys
import threading
import time

from .. import reserve as rules
from .base import Move, World

SERVICE = Path(__file__).resolve().parents[2] / "service"
sys.path.append(str(SERVICE))
from http_lite import Connection  # noqa: E402

WORKERS, MAX_BURST = 3, 5
CREDIT, REFILL = 6.0, 1.0            # worker-seconds, and worker-seconds per second
RATE, ITEMS = 36.0, 60               # requests per second, different items asked for
LATENCY_MS, SLOW_MS, STANDBY_MS = 60.0, 220.0, 65.0
REPAIR_PAUSE = 0.4
LATE_S, TIMEOUT_S = 0.25, 2.0
HARM = dict(ok=0.0, late=0.3, lost=1.0)      # a lost request is never served, so that part is permanent
WINDOW_S = 10.0

REPAIR = dict(leak="restart_connections", stuck="recycle_workers", evict="rebuild_cache", slow="switch_dependency")


class ServiceWorld(World):
    name = "service"
    tick_seconds = 0.5
    # What the service's own defence holds steady is the wait for a worker. Response time is left out: every fault but
    # one changes the work itself, so it moves before anything is spent and fits no single role.
    signals = ("wait_ms", "lost_per_s", "served_per_s", "workers_in_use", "memory_mb")
    noise = dict.fromkeys(signals, 0.05)
    dropout = 0.05
    moves = dict(
        inspect_connections=Move("test", 2, 1.0, True), inspect_workers=Move("test", 2, 1.0, True),
        inspect_cache=Move("test", 2, 1.0, True), inspect_dependency=Move("test", 2, 1.0, True),
        **{repair: Move("act", 1, 2.0, True) for repair in REPAIR.values()})
    roles = dict(wait_ms="BCSO:0027", lost_per_s="BCSO:0026", served_per_s="BCSO:0025", workers_in_use="BCSO:0042",
                 memory_mb=None)

    def __init__(self, *, seed, ticks=48, cause=None):
        super().__init__(seed=seed, ticks=ticks)
        pick = self._plan.choice(("leak", "stuck", "evict", "slow", "leak", "stuck", "evict", "slow", "surge", "none"))
        self.cause = cause or pick
        self.onset = self._plan.randrange(6, 13)
        self.repaired_at = None
        self._processes, self._done, self._harm = [], [], 0.0
        self._lock = threading.Lock()
        self._rate = RATE

    # --- life -------------------------------------------------------------
    def _spawn(self, script, **options):
        flags = [part for k, v in options.items() for part in (f"--{k.replace('_', '-')}", str(v))]
        process = subprocess.Popen([sys.executable, "-B", str(SERVICE / script), *flags],
                                   stdout=subprocess.PIPE, text=True)
        self._processes.append(process)
        line = process.stdout.readline()
        if not line:
            raise RuntimeError(f"{script} did not start")
        return json.loads(line)["port"]

    def open(self):
        self.dependency = self._spawn("dependency.py", latency_ms=LATENCY_MS)
        standby = self._spawn("dependency.py", latency_ms=STANDBY_MS)
        self.app = self._spawn("app.py", dependency=self.dependency, standby=standby, seed=self._plan.randrange(2**31),
                               workers=WORKERS, max_burst=MAX_BURST, credit=CREDIT, refill=REFILL,
                               repair_pause=REPAIR_PAUSE)
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)
        self._thread.start()
        self._admin = Connection(self.app)
        self._load = asyncio.run_coroutine_threadsafe(self._send_load(random.Random(f"{self.seed}/load")), self._loop)
        time.sleep(1.5)                        # let the cache warm before the case starts
        with self._lock:
            self._done, self._harm = [], 0.0
        self._before = self._ask(self.app, "/state")
        self._clock = time.monotonic()

    def close(self):
        if hasattr(self, "_loop"):
            async def stop():
                tasks = asyncio.all_tasks() - {asyncio.current_task()}
                for task in tasks:
                    task.cancel()
                await asyncio.gather(*tasks, return_exceptions=True)
            asyncio.run_coroutine_threadsafe(stop(), self._loop).result(timeout=10)
            self._loop.call_soon_threadsafe(self._loop.stop)
            self._thread.join(timeout=5)
            self._loop.close()
        for process in self._processes:
            process.kill()
            process.wait()
            process.stdout.close()
        self._processes = []

    def _ask(self, port, path):
        async def ask():
            connection = self._admin if port == self.app else Connection(port)
            return await connection.get(path)
        code, body = asyncio.run_coroutine_threadsafe(ask(), self._loop).result(timeout=10)
        if code != 200:
            raise RuntimeError(f"{path} answered {code}")
        return body

    # --- real clients -------------------------------------------------------
    async def _send_load(self, rng):
        idle, running = [], set()

        async def one(item):
            connection = idle.pop() if idle else Connection(self.app)
            started = time.monotonic()
            try:
                code, _ = await asyncio.wait_for(connection.get(f"/work?id={item}"), TIMEOUT_S)
                idle.append(connection)
            except (OSError, asyncio.TimeoutError, asyncio.IncompleteReadError):
                connection.close()
                code = 0
            took = time.monotonic() - started
            outcome = "lost" if code != 200 else "late" if took > LATE_S else "ok"
            with self._lock:
                self._done.append((took, outcome))
                self._harm += HARM[outcome]

        due = time.monotonic()
        while True:
            due += rng.expovariate(self._rate)
            await asyncio.sleep(max(0.0, due - time.monotonic()))
            task = asyncio.create_task(one(rng.randrange(ITEMS)))
            running.add(task)
            task.add_done_callback(running.discard)

    # --- time ---------------------------------------------------------------
    def _advance(self):
        if self.tick == self.onset:
            if self.cause == "slow":
                self._ask(self.dependency, f"/plant?latency_ms={SLOW_MS}")
            elif self.cause == "surge":
                self._rate = RATE * 1.35
            elif self.cause != "none":
                self._ask(self.app, f"/plant?fault={self.cause}")
        if self.cause == "surge" and self.tick == self.onset + 12:
            self._rate = RATE
        self._clock += self.tick_seconds
        time.sleep(max(0.0, self._clock - time.monotonic()))
        with self._lock:
            done, self._done, harm = self._done, [], self._harm
        then, now = self._before, self._ask(self.app, "/state")
        self._before = now
        self._asked_at = then                  # cache readings cover the last whole tick
        times = sorted(t * 1000 for t, _ in done)
        finished = now["finished"] - then["finished"]
        started = now["started"] - then["started"]
        hold = (now["held_s"] - then["held_s"]) / finished if finished else None
        demand = self._rate * hold if hold is not None else None
        capacity = rules.capacity(pool_supports=now["workers"] + now["credit"] / WINDOW_S - now["stuck"],
                                  can_deliver=now["workers"] + MAX_BURST - now["stuck"])
        expected = rules.next_pool(then["credit"], refill=now["credit_refilled"] - then["credit_refilled"],
                                   use=now["credit_used"] - then["credit_used"], loss=0.0)
        per_s = 1 / self.tick_seconds
        return dict(response_ms_p50=statistics.median(times) if times else None,
                    response_ms_p95=times[int(0.95 * (len(times) - 1))] if times else None,
                    lost_per_s=sum(o == "lost" for _, o in done) * per_s,
                    served_per_s=sum(o != "lost" for _, o in done) * per_s,
                    workers_in_use=(now["busy_s"] - then["busy_s"]) / (now["clock"] - then["clock"]),
                    wait_ms=1000 * (now["waited_s"] - then["waited_s"]) / started if started else None,
                    memory_mb=now["memory_mb"],
                    pool=now["credit"], pool_error=now["credit"] - expected, capacity=capacity, demand=demand,
                    reserve=rules.reserve(capacity=capacity, demand=demand), stuck=now["stuck"],
                    free_connections=now["free_connections"], harm=harm, permanent=now["lost"] * HARM["lost"])

    # --- moves ----------------------------------------------------------------
    def _complete(self, name, arguments):
        if self.moves[name].kind == "act":
            self._ask(self.app, f"/repair?name={name}")
            if name == REPAIR.get(self.cause) and self.tick > self.onset and self.repaired_at is None:
                self.repaired_at = self.tick
            return dict(done=True)
        now = self._ask(self.app, "/state")
        if name == "inspect_connections":
            return dict(free_connections=now["free_connections"])
        if name == "inspect_workers":
            return dict(tasks_over_2s=now["stuck"])
        if name == "inspect_cache":
            asked = now["lookups"] - self._asked_at["lookups"]
            return dict(hit_fraction=(now["hits"] - self._asked_at["hits"]) / asked if asked else None)
        return dict(lookup_ms=self._ask(self.app, "/time_dependency")["ms"])

    def truth(self):
        return dict(cause=self.cause, onset=self.onset, repair=REPAIR.get(self.cause), repaired_at=self.repaired_at)
