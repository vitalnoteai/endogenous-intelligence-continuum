"""Probe local HEC-ResSim entry points on a disposable copy of its own example."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from read_published_runs import EVENT, EXAMPLES, ZIP_HASH


HERE = Path(__file__).resolve().parent


def sha256(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def probe(archive, install, staging):
    if os.name != "nt" or sha256(archive) != ZIP_HASH:
        raise ValueError("Expected the pinned Windows x86-64 distribution")
    with TemporaryDirectory(dir=staging) as tmp:
        work = Path(tmp)
        profile = work / "profile"
        profile.mkdir()
        with ZipFile(archive) as release:
            examples = work / "examples.zip"
            examples.write_bytes(release.read(EXAMPLES))
        with ZipFile(examples) as models:
            for file in models.infolist():
                if file.filename.startswith("BaldEagle_v4.1.2/"):
                    models.extract(file, work)
        event = work / EVENT
        env = os.environ.copy()
        for var in ("TEMP", "TMP", "APPDATA", "LOCALAPPDATA"):
            env[var] = str(profile)
        env["PATH"] = str(install / "lib") + os.pathsep + env["PATH"]
        java = str(install / "java/bin/java.exe")
        vm = ["-Djava.awt.headless=true", "-Duser.home=" + str(profile),
              "-Djava.io.tmpdir=" + str(profile)]
        jar_dirs = []
        for line in (install / "HEC-ResSim.config").read_text().splitlines():
            if line.startswith("vmparam "):
                arg = line[len("vmparam "):].strip().replace("$APPDATA", str(profile)).replace("$TMP", str(profile))
                vm.append("-Xmx512m" if arg == "-mx4000M" else arg)
            if line.startswith("addjars "):
                jar_dirs.append(str(install / line[len("addjars "):].strip() / "*"))
        classpath = os.pathsep.join(jar_dirs)
        def clean(text):
            for path, label in [(str(event), "$EVENT"), (str(HERE), "$HARNESS"),
                                (str(profile), "$PROFILE"), (str(work), "$WORK"),
                                (str(install), "$INSTALL")]:
                text = text.replace(path, label).replace(path.replace("\\", "/"), label)
            return text

        runs = []
        for label, args, cwd in [
            ("official_application_main", ["hec.rss.client.RSS"], install),
            ("official_compute_api", [str(HERE / "TryReference.java"), str(event)], event),
        ]:
            command = [java, *vm]
            if label == "official_compute_api":
                # Resolve the distribution's relative library references from the event directory.
                command.extend(["-Djava.library.path=" + str(install / "lib"),
                                "-DUNIT_FILE=" + str(install / "config/unitConversions.def"),
                                "-Dproperties.path=" + str(install / "config"),
                                "-DCWMS_EXE=" + str(install)])
            command.extend(["-cp", classpath, *args])
            try:
                child = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT, timeout=60)
                raw, code = child.stdout, child.returncode
            except subprocess.TimeoutExpired as exc:
                raw, code = exc.stdout or b"", "timeout"
            text = raw.decode("utf-8", errors="replace")
            relevant = [clean(l) for l in text.splitlines() if re.search(
                r"HeadlessException|WORKSPACE_READ|RUN_READ|ALTERNATIVE_READ|NETWORK_READ|COMPUTE_STATUS"
                r"|No output available|ClassCastException|failed to get compute options|Exception in thread"
                r"|Initializing Simulation|Caused by:|^Progress [0-9]+%|^Total Compute Time", l)]
            runs.append({"entry": label, "command": [clean(a) for a in command], "cwd": clean(str(cwd)),
                         "exit": code, "log_sha256": hashlib.sha256(raw).hexdigest(), "diagnostics": relevant})
        logs = []
        for file in sorted(profile.rglob("*.log")):
            raw = file.read_bytes()
            matches = [clean(l) for l in raw.decode(errors="replace").splitlines()
                       if "HeadlessException" in l or "Exception in thread" in l]
            logs.append({"name": file.relative_to(profile).as_posix(), "sha256": hashlib.sha256(raw).hexdigest(),
                         "exceptions": matches[:12]})
        return {"release_sha256": ZIP_HASH, "examples_sha256": sha256(examples),
                "compute_probe_sha256": sha256(HERE / "TryReference.java"),
                "runs": runs, "application_logs": logs,
                "fresh_hydrograph_verified": False, "paired_native_D05": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("installation", type=Path)
    parser.add_argument("scratch", type=Path)
    args = parser.parse_args()
    json.dump(probe(args.archive.resolve(), args.installation.resolve(), args.scratch.resolve()),
              sys.stdout, indent=2)
    print()
