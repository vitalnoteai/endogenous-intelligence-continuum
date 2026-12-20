"""Inside the locked container, bound a single fixed child and measure its entire lifetime."""
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
import time

MB = 1024**2
OUTPUT = 4_000_000
CGROUP = Path("/sys/fs/cgroup")


def launches():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (10, 11))
    resource.setrlimit(resource.RLIMIT_FSIZE, (OUTPUT+1, OUTPUT+1))
    resource.setrlimit(resource.RLIMIT_AS, (96*MB, 96*MB))


def main():
    clock = time.monotonic()
    raw = sys.stdin.buffer.read()
    with tempfile.TemporaryFile() as out:
        p = subprocess.Popen([sys.executable, "-ISB", "-c", sys.argv[1]], stdin=subprocess.PIPE,
                            stdout=out, stderr=subprocess.DEVNULL, preexec_fn=launches,
                            env={"PATH": "/usr/local/bin:/usr/bin:/bin"})
        try:
            p.communicate(input=raw, timeout=float(sys.argv[2]))
            status = "ok" if p.returncode == 0 else "crash"
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            status = "timeout"
        out.seek(0)
        output = out.read(OUTPUT+1)
    if len(output) > OUTPUT:
        status = "oversize"
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    stats = dict(line.split() for line in (CGROUP / "cpu.stat").read_text().splitlines())
    measured = dict(status=status, returncode=p.returncode, child_bytes=len(output),
                    wall_us=round((time.monotonic()-clock)*1e6), user_us=round(usage.ru_utime*1e6),
                    system_us=round(usage.ru_stime*1e6), peak_rss_kib=usage.ru_maxrss,
                    container_cpu_us=int(stats["usage_usec"]),
                    container_peak_bytes=int((CGROUP / "memory.peak").read_text()),
                    memory_limit=int((CGROUP / "memory.max").read_text()),
                    cpu_max=(CGROUP / "cpu.max").read_text().strip(),
                    pids_limit=int((CGROUP / "pids.max").read_text()), uid=os.getuid())
    report = dict(meter=measured)
    if status == "ok":
        report["data"] = json.loads(output)
    json.dump(report, sys.stdout, allow_nan=False)


if __name__ == "__main__":
    main()
