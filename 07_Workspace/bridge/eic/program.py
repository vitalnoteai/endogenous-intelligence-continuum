"""A sealed room in which EIC runs programs it has written.

A program can compute and nothing else: no files, no network, no other programs, and only so much time and memory. It is
looked over before it runs, runs in a process of its own, and that process refuses everything else once more by itself.
"""
import ast
import json
import os
import subprocess
import sys

MODULES = frozenset("abc array base64 binascii bisect calendar cmath collections copy dataclasses datetime decimal enum fractions functools graphlib hashlib heapq itertools json math "
                    "numbers numpy operator random re scipy statistics string struct sympy textwrap time typing unicodedata zlib zoneinfo".split())
BARRED = frozenset("open exec eval compile input breakpoint help exit quit globals locals vars getattr setattr delattr memoryview __import__ __builtins__ __loader__ __spec__".split())
SPARED = frozenset("__init__ __name__ __main__ __repr__ __str__ __eq__ __lt__ __le__ __gt__ __ge__ __hash__ __len__ __iter__ __next__ __getitem__ __setitem__ __contains__ __call__ __add__ __sub__ "
                   "__mul__ __truediv__ __floordiv__ __mod__ __neg__ __abs__ __post_init__ __enter__ __exit__ __slots__ __radd__ __rmul__ _replace _asdict _fields _make __bool__".split())
MOST = 20000                        # letters of output kept

INSIDE = r'''
import io, json, sys
order = json.loads(sys.stdin.read())
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (order["seconds"], order["seconds"] + 1))
    resource.setrlimit(resource.RLIMIT_AS, (order["memory"], order["memory"]))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
except (ImportError, ValueError, OSError):
    pass
sys.setrecursionlimit(20000)
real, told, roots = sys.stdout, io.StringIO(), tuple({sys.prefix, sys.base_prefix, sys.exec_prefix, *[p for p in sys.path if p], "/usr/share/zoneinfo"})
def guard(event, args):
    if event == "open":
        path, mode = args[0], args[1]
        if isinstance(path, int) or (mode is None or not set(str(mode)) & set("wax+")) and isinstance(path, (str, bytes)) and (path if isinstance(path, str) else path.decode("utf-8", "replace")).startswith(roots):
            return
        raise PermissionError("programs may not use files")
    if event.split(".")[0] in ("socket", "subprocess", "shutil", "ftplib", "smtplib", "winreg", "webbrowser", "pty", "sqlite3", "urllib", "http", "tempfile", "glob", "signal", "imaplib", "poplib", "nntplib", "telnetlib", "resource", "syslog", "fcntl", "msvcrt", "mmap") or event.startswith(
            ("os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.fork", "os.kill", "os.putenv", "os.unsetenv", "os.remove", "os.rename", "os.rmdir", "os.mkdir", "os.link", "os.symlink", "os.chmod", "os.chown", "os.truncate", "os.startfile", "os.utime", "os.setxattr", "sys.setprofile", "sys.settrace", "code.__new__")):
        raise PermissionError("programs may only compute")
def plain(v, deep=0):
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return v if v == v and abs(v) != float("inf") else repr(v)
    if deep < 6 and isinstance(v, dict):
        return {str(k): plain(x, deep + 1) for k, x in list(v.items())[:2000]}
    if deep < 6 and isinstance(v, (list, tuple, set, frozenset)):
        return [plain(x, deep + 1) for x in list(v)[:2000]]
    if deep < 6 and hasattr(v, "tolist"):
        return plain(v.tolist(), deep + 1)
    return str(v)
reply, space = {"ok": False}, {"__name__": "__main__", **order["given"]}
sys.argv, sys.stdin = ["program"], io.StringIO("")
code = compile(order["source"], "program", "exec")
for name in order["modules"]:                   # libraries set themselves up before the door is closed
    try:
        __import__(name)
    except ImportError:
        pass
sys.addaudithook(guard)
sys.stdout = told
try:
    exec(code, space)
    if order.get("call"):
        reply["values"] = []
        for args in order["inputs"]:
            try:
                reply["values"].append([True, plain(space[order["call"]](*args))])
            except Exception as error:
                reply["values"].append([False, f"{type(error).__name__}: {error}"[:300]])
    elif "answer" in space and not callable(space["answer"]):
        reply["value"] = plain(space["answer"])
    reply["ok"] = True
except SystemExit:
    reply["ok"] = True
except BaseException as error:
    line, t = None, error.__traceback__
    while t:
        line = t.tb_lineno if t.tb_frame.f_code.co_filename == "program" else line
        t = t.tb_next
    reply["error"] = f"{type(error).__name__}: {error}"[:600] + (f" (line {line})" if line else "")
finally:
    sys.stdout = real
reply["out"] = told.getvalue()[:order["most"]]
print("\n" + json.dumps(reply))
'''


def vet(source):
    """What speaks against running a program, or None."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
        return f"SyntaxError: {error}"[:300]
    for node in ast.walk(tree):
        names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
        for name in names:
            if name.split(".")[0] not in MODULES:
                return f"The module {name or '(relative)'} is not available. Available: {', '.join(sorted(MODULES))}."
        if isinstance(node, ast.Name) and node.id in BARRED:
            return f"{node.id} is not available in here. Put the data into the program itself."
        if isinstance(node, ast.Attribute) and node.attr.startswith("_") and node.attr not in SPARED:
            return f"The attribute {node.attr} is not available in here."
    return None


def needed(source):
    """The modules a program uses, by their full names."""
    out = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            out |= {node.module, *(f"{node.module}.{a.name}" for a in node.names if node.module.split(".")[0] in ("scipy", "sympy"))}
    return sorted(out)


def run(source, call=None, inputs=(), seconds=10, memory=1_500_000_000, given=None):
    """Run a program, which finds what is `given` in variables of those names. Returns {"ok", "out": what it printed, "value": its variable `answer`} or, for a call, "values": [[worked, value]]; "error" if it failed."""
    fault = vet(source)
    if fault:
        return {"ok": False, "out": "", "error": fault}
    order = {"source": source, "call": call, "inputs": [list(i) for i in inputs], "seconds": max(1, int(seconds)), "modules": needed(source), "memory": memory, "most": MOST, "given": given or {}}
    env = {"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0", **{k: os.environ[k] for k in ("SYSTEMROOT",) if k in os.environ}}
    try:
        done = subprocess.run([sys.executable, "-I", "-B", "-c", INSIDE], input=json.dumps(order), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=seconds + 5, env=env)
    except subprocess.TimeoutExpired:
        return {"ok": False, "out": "", "error": f"It did not finish within {seconds} seconds."}
    try:
        return json.loads(done.stdout.rsplit("\n", 2)[-2])
    except (ValueError, IndexError):
        return {"ok": False, "out": "", "error": f"It was stopped after {seconds} seconds of computing." if done.returncode in (-9, -24, 137, 152) else "It ran out of memory or time." if done.returncode else "It said nothing."}
