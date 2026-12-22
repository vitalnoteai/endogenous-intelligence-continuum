"""The separate, limited process that opens a file someone sent. It gets bytes, and gives back plain data.

    python -I worker.py <format>        bytes on standard input, one JSON object on standard output

It never learns the file's path, cannot write a file, has no network where the system lets it give that up, and stops at
fixed limits of time, memory and size. A crash here is a refusal there, and nothing else.
"""
import json
import os
from pathlib import Path
import resource
import sys

SECONDS, MEMORY = 60, 2_000_000_000
MOST_OUT = 60_000_000         # one long text can be pointed at by many cells, so a small file could still flood the program that asked
TOOL = "tesseract"


def confine():
    """Take away what reading does not need. Returns what could not be taken away."""
    left = []
    for what, most in ((resource.RLIMIT_CPU, SECONDS), (resource.RLIMIT_AS, MEMORY), (resource.RLIMIT_FSIZE, 0), (resource.RLIMIT_CORE, 0),
                       (resource.RLIMIT_NOFILE, 64)):
        hard = resource.getrlimit(what)[1]
        most = most if hard == resource.RLIM_INFINITY else min(most, hard)
        resource.setrlimit(what, (most, most))
    try:
        os.unshare(os.CLONE_NEWUSER | os.CLONE_NEWNET)
    except (AttributeError, OSError):
        left.append("the network could not be closed off by the system; only this program's own guard holds")
    sys.addaudithook(guard)
    return left


def guard(event, args):
    """A second barrier inside Python: no writing, no connections, and no program but the one that reads pictures."""
    if event == "open":
        mode, flags = args[1], args[2]
        writes = isinstance(mode, str) and set(mode) & set("wax+") or isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)
        if writes and args[0] != os.devnull and not isinstance(args[0], int):
            raise PermissionError("the reader may not write")
    elif event.startswith(("socket.connect", "socket.bind", "os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.system", "shutil.")):
        raise PermissionError("the reader may not do this")
    elif event == "subprocess.Popen" and Path(str(args[0])).name != TOOL:
        raise PermissionError("the reader may not start this program")


def main(kind):
    here = str(Path(__file__).resolve().parent)
    sys.path.insert(0, here)
    import reading
    ways = {"text": reading.read_text, "csv": reading.read_csv, "xlsx": reading.read_xlsx}
    if kind == "image":                       # loaded before the limits, so that only the reading itself is counted
        import scan
        ways["image"] = scan.read_image
    left = confine()
    try:
        out = ways[kind](sys.stdin.buffer.read())
        out["notes"] += left
    except reading.Refused as e:
        out = dict(refused=str(e))
    except MemoryError:
        out = dict(refused="unsupported: opening this file needs more memory than is allowed")
    said = json.dumps(out)
    if len(said) > MOST_OUT:
        said = json.dumps(dict(refused="unsupported: what the file holds is larger than is allowed"))
    sys.stdout.write(said)


if __name__ == "__main__":
    main(sys.argv[1])
