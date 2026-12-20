"""Fetch the FAO source and the official cropped subset of GUI example inputs."""
import argparse
import hashlib
import io
import json
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REV = "227bca87ee9b0e083ee262baf77908e38ba378a0"
ORIGIN = "https://raw.githubusercontent.com/un-fao/fao-AquaCrop/" + REV + "/"
INPUTS = ["Tunis.CLI", "Tunis.ETo", "Tunis.Tnx", "Tunis.Plu", "MaizeGDD.CRO", "Loam.SOL",
          "SandyLoam.SOL", "ClayLoam.SOL", "Igen.IRR"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    dest = parser.parse_args().directory
    dest.mkdir(parents=True, exist_ok=False)
    tree = json.load(urllib.request.urlopen(
        "https://api.github.com/repos/un-fao/fao-AquaCrop/git/trees/" + REV + "?recursive=1", timeout=30))
    blobs = {r["path"]:r["sha"] for r in tree["tree"] if r["type"] == "blob"}
    def download(name):
        with urllib.request.urlopen(ORIGIN + name, timeout=30) as reader:
            data = reader.read()
        git_digest = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if git_digest != blobs[name]:
            raise ValueError(f"Unexpected contents of {name}")
        return data
    prefix = "python_source_code/AquaCrop73_src/"
    files = [name for name in blobs if name.startswith(prefix) and name.endswith((".py", ".SIM", ".CO2", "COPYRIGHT"))]
    def fetch(name):
        path = dest / name.removeprefix(prefix)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(download(name))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, files))
    (dest / "DATA").mkdir()
    with zipfile.ZipFile(io.BytesIO(download("gui/GUI_AC7.3.zip"))) as z:
        for name in INPUTS:
            (dest / "DATA" / name).write_bytes(z.read("GUI_AC7.3/DATA/"+name))
    (dest / "LICENSE").write_bytes(download("LICENSE"))
    hashes = {p.relative_to(dest).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(dest.rglob("*")) if p.is_file()}
    (dest / "inputs.json").write_text(json.dumps(dict(commit=REV,sha256=hashes), indent=2)+"\n")
    print(f"Verified {len(hashes)} component files against the pinned Git objects.")


if __name__ == "__main__":
    main()
