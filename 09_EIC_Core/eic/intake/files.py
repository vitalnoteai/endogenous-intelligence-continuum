"""What was sent, checked and read in a separate process, as plain data with exact places."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

MOST_BYTES = 20_000_000
MOST_OUT = 60_000_000
SECONDS = 90
ENDINGS = {".txt": "text", ".md": "text", ".csv": "csv", ".tsv": "csv", ".xlsx": "xlsx", ".xlsm": "xlsx",
           ".png": "image", ".jpg": "image", ".jpeg": "image", ".tif": "image", ".tiff": "image"}
STARTS = ((b"\x89PNG\r\n\x1a\n", "image"), (b"\xff\xd8\xff", "image"), (b"II*\0", "image"), (b"MM\0*", "image"), (b"PK\x03\x04", "xlsx"),
          (b"%PDF", "pdf"), (b"\xd0\xcf\x11\xe0", "old or locked office file"), (b"MZ", "program"), (b"\x7fELF", "program"), (b"#!", "script"),
          (b"RIFF", "audio or video"), (b"ID3", "audio"), (b"OggS", "audio"), (b"\x1f\x8b", "archive"))


@dataclass(frozen=True)
class File:
    """A file as it was sent. `adopted` means the person says this file is their request; otherwise it is only evidence."""
    name: str
    data: bytes
    adopted: bool = False
    observed_at: str = None       # when what it says was seen, if the person knows
    valid_to: str = None
    rights: str = None            # who may see it; unknown when nobody said
    copy_of: str = None           # the name of the file this was made from

    @property
    def version(self):
        return hashlib.sha256(self.data).hexdigest()


def kind(name, data):
    """The format, from the name and the first bytes together. They have to agree."""
    named = ENDINGS.get(Path(name).suffix.lower())
    begins = next((k for start, k in STARTS if data.startswith(start)), None)
    if data[4:8] == b"ftyp":
        begins = "audio or video"
    if begins and begins not in ENDINGS.values():
        return None, f"unsupported: {begins} files are not read"
    if named is None:
        return None, "unsupported: this kind of file is not read. Text, CSV, XLSX, PNG, JPEG and TIFF are"
    if begins != (named if named in ("image", "xlsx") else None):
        return None, "unsupported: the file is not what its name says"
    return named, None


def read(file):
    """Everything that could be read from a file, and a reason for each thing that could not. Never raises for bad content."""
    out = dict(name=file.name, version=file.version, size=len(file.data))
    if not file.data:
        return out | dict(refused="unsupported: the file is empty")
    if len(file.data) > MOST_BYTES:
        return out | dict(refused=f"unsupported: the file is larger than {MOST_BYTES} bytes")
    format, why = kind(file.name, file.data)
    if why:
        return out | dict(refused=why)
    worker = Path(__file__).resolve().parent / "worker.py"
    with tempfile.TemporaryDirectory() as empty:            # the reader gets no path to anything of the owner's
        try:
            ran = subprocess.run([sys.executable, "-I", "-B", str(worker), format], input=file.data, capture_output=True, timeout=SECONDS,
                                 cwd=empty, env=dict(PATH="/usr/local/bin:/usr/bin:/bin", OMP_THREAD_LIMIT="1", OPENBLAS_NUM_THREADS="1", LC_ALL="C.UTF-8"))
        except subprocess.TimeoutExpired:
            return out | dict(refused="unsupported: reading the file took too long")
    if ran.returncode or len(ran.stdout) > MOST_OUT:
        return out | dict(refused="unsupported: the reader stopped at one of its limits or broke on this file")
    return out | json.loads(ran.stdout)
