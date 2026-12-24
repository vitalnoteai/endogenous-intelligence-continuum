"""Start EIC together with the language model that it understands plain language with.

    python -B -m bridge.start

If a language model answers on this computer already, that one is used. If not, one is started with llama-server
(https://github.com/ggml-org/llama.cpp). Its file is fetched once, 9.1 GB, and kept in the folder models under EIC_HOME, or
.eic in the home folder. After that nothing has to be fetched again. Requests stay on this computer. Only the few words that
EIC looks up go out, and not even those with a library of its own (see README.md).
"""
import argparse
import atexit
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path
from time import monotonic, sleep

import httpx

from .eic import model as M

MODEL = {
    "name": "MiniCPM5-15B-A2.5B-Q4_K_M.gguf", "bytes": 9_115_883_936, "license": "Apache-2.0", "memory": 12,
    "url": "https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF/resolve/main/MiniCPM5-15B-A2.5B-Q4_K_M.gguf",
    "sha256": "658e7b698a9ad0a7bd061b9a676a48c5c6acc0cf8bb98e327d6b3c8b306cf523",
}
PORT = 8820
INSTALL = """EIC needs a language model to understand plain language, and llama-server to run it. It is not installed yet:

  Mac or Linux with Homebrew:   brew install llama.cpp
  Windows:                      winget install llama.cpp
  Conda:                        conda install -c conda-forge llama.cpp

Then start EIC again the same way. If you already run a model with another program, set EIC_MODEL_URL to its address instead,
such as http://127.0.0.1:11434/v1."""


def home():
    return Path(os.environ.get("EIC_HOME") or Path.home() / ".eic")


def fetch(url, path, size=None, digest=None, say=print):
    """Load a large file. One that was broken off goes on where it stopped, and it only gets its name when it is whole."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    have = part.stat().st_size if part.exists() else 0
    if size and shutil.disk_usage(path.parent).free < size - have:
        raise SystemExit(f"{path.name} needs {(size - have) / 1e9:.1f} GB of free disk space in {path.parent}.")
    if not size or have < size:
        with httpx.stream("GET", url, headers={"Range": f"bytes={have}-"} if have else {}, follow_redirects=True, timeout=httpx.Timeout(30, read=120)) as reply:
            reply.raise_for_status()
            have = have if reply.status_code == 206 else 0          # a server that cannot go on begins again
            whole, told = size or have + int(reply.headers.get("content-length") or 0), monotonic()
            with part.open("ab" if have else "wb") as out:
                for piece in reply.iter_bytes(1 << 20):
                    out.write(piece)
                    have += len(piece)
                    if monotonic() - told > 5:
                        told = monotonic()
                        say(f"  {have / 1e9:.1f} of {whole / 1e9:.1f} GB")
    if size and part.stat().st_size != size:
        raise SystemExit(f"{path.name} did not arrive whole. Start again, and it goes on from here.")
    if digest:
        found = hashlib.sha256()
        with part.open("rb") as held:
            while piece := held.read(1 << 22):
                found.update(piece)
        if found.hexdigest() != digest:
            part.unlink()
            raise SystemExit(f"{path.name} is not the file it should be, so it was thrown away. Start again to load it afresh.")
    part.replace(path)
    return path


def voice(say=print, wait=300):
    """A language model that answers on this computer: the one that is running, or one started here. Returns the process that was started, or None."""
    if os.environ.get("EIC_MODEL_URL", "").strip():
        return None
    M.forget()
    if M.found():
        return None
    program = shutil.which("llama-server")
    if not program:
        raise SystemExit(INSTALL)
    path = home() / "models" / MODEL["name"]
    if not path.exists():
        say(f"Fetching the language model {MODEL['name']} ({MODEL['license']}, {MODEL['bytes'] / 1e9:.1f} GB). This happens once.")
        fetch(MODEL["url"], path, MODEL["bytes"], MODEL["sha256"], say)
    say("Starting the language model…")
    log = (home() / "models" / "server.log").open("w")
    cores = os.cpu_count() or 0                     # one is left to the programs that EIC runs itself: on four cores the model writes as fast on three of them, and several times slower as soon as anything else shares its cores
    server = subprocess.Popen([program, "-m", str(path), "--host", "127.0.0.1", "--port", str(PORT), "--jinja", "-c", "32768", "-np", "2", *(["-t", str(cores - 1)] if 2 < cores <= 8 else [])], stdout=log, stderr=subprocess.STDOUT, start_new_session=os.name == "posix")
    atexit.register(server.terminate)
    until = monotonic() + wait
    while monotonic() < until and server.poll() is None:
        try:
            if httpx.get(f"http://127.0.0.1:{PORT}/health", timeout=2, trust_env=False).status_code == 200:
                M.forget()
                return server
        except httpx.HTTPError:
            pass
        sleep(0.5)
    server.terminate()
    raise SystemExit(f"The language model did not start. It needs about {MODEL['memory']} GB of free memory. What it said is in {log.name}.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--port", type=int, default=8714)
    args = p.parse_args(argv)
    voice(lambda text: print(text, flush=True))
    import uvicorn

    from .server import app
    print(f"EIC is ready: http://127.0.0.1:{args.port}", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False, proxy_headers=False, timeout_graceful_shutdown=2, log_level="warning")


if __name__ == "__main__":
    sys.exit(main())
