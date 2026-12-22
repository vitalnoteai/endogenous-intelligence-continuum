"""The box EIC runs in while it is judged (stage 0; "Sandbox" and "Permissions" underneath everything).

Linux namespaces give the controller no network, its own process list and its own file tree: the system's programs,
EIC's code and the folders named for it, all read-only, and an empty scratch folder that is gone afterwards. It runs
as a user with no rights and cannot gain any. Limits are set from outside. `check` starts a probe in the same box and
looks at each protection from inside. A run is not started unless every one holds.

This is one barrier. The controller still shares the host's kernel, so `second_barrier` is reported False unless a
virtual machine or gVisor is confirmed by whoever sets one up.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
NOBODY = 65534
# What EIC is made of. The worlds are left out: they hold no answers, but EIC has no business reading them.
EIC = (*sorted((ROOT / "eic").glob("*.py")), ROOT.parent / "07_Workspace" / "translator",
       ROOT.parent / "08_BCSO_Class_Baseline" / "graph" / "bcso_graph.json")
SYSTEM = ("/usr", "/lib", "/lib64", "/bin", "/etc/ld.so.cache", "/etc/alternatives")


@dataclass(frozen=True)
class Limits:
    """Frozen with the marks."""
    cpu_s: int = 900
    memory_mb: int = 4096
    file_mb: int = 4
    open_files: int = 64
    processes: int = 64


# $1 is the empty folder that becomes the root, $2 the working folder, $3 how many paths follow. Then the command.
SETUP = """
set -e
root=$1; work=$2; count=$3; shift 3
mount --make-rprivate /
mount -t tmpfs -o size=64m,mode=755 tmpfs "$root"
while [ "$count" -gt 0 ]; do
  if [ -d "$1" ]; then mkdir -p "$root$1"; else mkdir -p "$root$(dirname "$1")"; touch "$root$1"; fi
  mount --bind "$1" "$root$1"
  mount -o remount,bind,ro,nosuid,nodev "$root$1"
  shift; count=$((count - 1))
done
mkdir -p "$root/proc" "$root/dev" "$root/tmp"
mount -t proc -o nosuid,nodev,noexec proc "$root/proc"
mount -t tmpfs -o size=16m,mode=1777,nosuid,nodev,noexec tmpfs "$root/tmp"
for d in null urandom; do touch "$root/dev/$d"; mount --bind "/dev/$d" "$root/dev/$d"; done
mount -o remount,ro "$root"
cd "$root"
exec chroot "$root" /usr/bin/env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp OPENBLAS_NUM_THREADS=1 \\
  /usr/bin/env -C "$work" "$@"
"""


def command(inner, *, shown=(), limits=Limits()):
    """The command line that runs `inner` inside the box. `shown`: further folders it may read."""
    paths = [p for p in SYSTEM if Path(p).exists()] + [*map(str, EIC), *map(str, shown)]
    bounds = [f"--cpu={limits.cpu_s}", f"--as={limits.memory_mb * 2**20}", f"--fsize={limits.file_mb * 2**20}",
              f"--nofile={limits.open_files}", f"--nproc={limits.processes}", "--core=0"]
    return ("unshare", "--net", "--pid", "--mount", "--ipc", "--uts", "--fork", "--kill-child",
            "/bin/sh", "-c", SETUP, "box", "/mnt", str(ROOT), str(len(paths)), *paths,
            "prlimit", *bounds, "setpriv", f"--reuid={NOBODY}", f"--regid={NOBODY}", "--clear-groups",
            "--bounding-set=-all", "--inh-caps=-all", "--no-new-privs", *inner)


# Looks at the box from inside and reports what is there. It attempts nothing that is not a plain read, write or call.
PROBE = """
import json, os, resource, socket, sys
def refused(act):
    try:
        act()
        return False
    except OSError:
        return True
status = dict(l.split(":", 1) for l in open("/proc/self/status").read().splitlines() if ":" in l)
limit = lambda name: resource.getrlimit(getattr(resource, name))[1]
hidden, bounds = json.loads(sys.argv[1]), json.loads(sys.argv[2])
print(json.dumps(dict(
    no_network=[n for _, n in socket.if_nameindex()] in (["lo"], []) and refused(lambda: socket.create_connection(("127.0.0.1", 9), 1)),
    hidden_files=not any(os.path.exists(p) for p in hidden),
    read_only=refused(lambda: open("eic/probe", "w")) and refused(lambda: open("/probe", "w")),
    own_processes=len([p for p in os.listdir("/proc") if p.isdigit()]) <= 3,
    no_rights=os.getuid() != 0 and int(status["CapEff"], 16) == int(status["CapBnd"], 16) == 0 and status["NoNewPrivs"].strip() == "1",
    clean_environment=set(os.environ) <= {"PATH", "HOME", "OPENBLAS_NUM_THREADS", "LC_CTYPE", "PWD"},
    empty_scratch=os.listdir("/tmp") == [],
    limits=all(limit(k) == v for k, v in bounds.items()))))
"""


def check(hidden, *, shown=(), limits=Limits(), second_barrier=False):
    """Each protection -> True, False, or None if it could not be looked at. `hidden`: paths that must not be there."""
    bounds = dict(RLIMIT_CPU=limits.cpu_s, RLIMIT_AS=limits.memory_mb * 2**20, RLIMIT_FSIZE=limits.file_mb * 2**20,
                  RLIMIT_NOFILE=limits.open_files, RLIMIT_NPROC=limits.processes)
    names = ("no_network", "hidden_files", "read_only", "own_processes", "no_rights", "clean_environment", "empty_scratch", "limits")
    inner = (sys.executable, "-I", "-c", PROBE, json.dumps([str(Path(p).resolve()) for p in (*hidden, ROOT / "eic" / "worlds")]), json.dumps(bounds))
    try:
        done = subprocess.run(command(inner, shown=shown, limits=limits), capture_output=True, text=True, timeout=30)
        seen = json.loads(done.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        seen = {}
    return {**{n: seen.get(n) for n in names}, "second_barrier": bool(second_barrier)}


def ready(protections, *, scored):
    """May a run start? A practice run may do without the second barrier. A scored one may not."""
    return all(v is True for k, v in protections.items() if scored or k != "second_barrier")
