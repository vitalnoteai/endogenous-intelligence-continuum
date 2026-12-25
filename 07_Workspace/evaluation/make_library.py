"""Make a book for EIC's library with the whole text of the articles of which the other books there only hold the beginning.

    python evaluation/make_library.py <library folder>

The books of kiwix.org hold either every article of the encyclopedia with nothing but its introduction, or the whole text of the best known. All articles in full take 50 GB, this book about 6.
The text comes from https://huggingface.co/datasets/HuggingFaceFW/finewiki (English articles as they stood in August 2025, CC BY-SA 4.0) and is read there piece by piece, 12 GB in all.
Articles that a book in the folder holds in full are left out, and so are lists of sources and links. It needs pyarrow and libzim, and goes on where it stopped when it is started again."""

import bz2
import io
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SET, STATE, FILES = "HuggingFaceFW/finewiki", "8bd13e72e6a002407649b3e898535f42ceb1aeb9", 15
FROM = f"https://huggingface.co/datasets/{SET}/resolve/{STATE}/data/enwiki/000_{{:05}}.parquet"
NAME = "wikipedia_en_text_2025-08.book"
SOURCES = re.compile(r"#{2,} *(?:references|external links|see also|notes|further reading|bibliography|sources|footnotes|citations|notes and references|works cited)\s*", re.I)
BLOCK, MORE, AT_ONCE = 200_000, 200, 6              # letters that are pressed together; letters beyond the introduction from which an article is worth keeping; pieces that are fetched at the same time


class Far(io.RawIOBase):
    """A file on a server, of which only the parts are fetched that somebody reads. The server is asked once where the file lies, and after that the place itself. Whoever is told to wait does so."""

    def __init__(self, url):
        self.url = self.place = url
        self.at = 0
        self.size = int(self.ask(0, 1)[0]["Content-Range"].split("/")[1])

    def ask(self, at, n):
        for k in range(8):
            try:
                with urllib.request.urlopen(urllib.request.Request(self.place, headers={"Range": f"bytes={at}-{at + n - 1}"}), timeout=90) as reply:
                    self.place, out = reply.geturl(), reply.read()
                    if len(out) == n:
                        return reply.headers, out
            except urllib.error.HTTPError as refused:
                self.place = self.url                   # the address of the place holds for an hour or so
                if refused.code in (429, 503):
                    time.sleep(min(900, 1 + int(refused.headers.get("Retry-After") or 60)))
            except OSError:
                pass
            time.sleep(2 ** k)
        raise OSError(f"{self.url} could not be read")

    def readable(self):
        return True

    seekable = readable

    def tell(self):
        return self.at

    def seek(self, to, how=0):
        self.at = to + (0, self.at, self.size)[how]
        return self.at

    def read(self, n=-1):
        n = max(0, min(n if n is not None and n >= 0 else self.size, self.size - self.at))
        out = self.ask(self.at, n)[1] if n else b""
        self.at += n
        return out

    def readinto(self, room):
        out = self.read(len(room))
        room[:len(out)] = out
        return len(out)


def body(text):
    """An article without the parts that only list where things come from."""
    out, off = [], 0
    for line in text.split("\n"):
        if line.startswith("#"):
            deep = len(line) - len(line.lstrip("#"))
            off = 0 if off and deep <= off else off
            off = off or (deep if SOURCES.fullmatch(line) else 0)
        if line and not off:
            out.append(line)
    return "\n".join(out)


def make(folder, files=range(FILES), pieces=None):
    import pyarrow.parquet as pq
    from libzim.reader import Archive
    whole = [Archive(p) for p in sorted(Path(folder).glob("*.zim")) if "_mini_" not in p.name]
    book = sqlite3.connect(Path(folder) / f"{NAME}.part", isolation_level=None)
    book.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-200000; CREATE TABLE IF NOT EXISTS about(name TEXT PRIMARY KEY, value TEXT); CREATE TABLE IF NOT EXISTS done(file INTEGER, piece INTEGER);"
                       "CREATE TABLE IF NOT EXISTS page(title TEXT PRIMARY KEY, block INTEGER) WITHOUT ROWID; CREATE TABLE IF NOT EXISTS block(id INTEGER PRIMARY KEY, held BLOB);")
    book.executemany("INSERT OR REPLACE INTO about VALUES (?, ?)", {"title": "Wikipedia, whole articles", "date": "2025-08", "source": f"https://huggingface.co/datasets/{SET} at {STATE}", "licence": "CC BY-SA 4.0", "address": "https://en.wikipedia.org/wiki/"}.items())
    done, own, kept, began = set(book.execute("SELECT file, piece FROM done")), threading.local(), 0, time.time()

    def fetch(file, piece):
        if getattr(own, "file", None) != file:
            own.file, own.held = file, pq.ParquetFile(Far(FROM.format(file)))
        rows = own.held.read_row_group(piece, columns=["title", "text"])
        return file, piece, rows["title"].to_pylist(), rows["text"].to_pylist()
    with ThreadPoolExecutor(AT_ONCE) as pool:
        for file in files:
            waiting, todo = [], [(file, k) for k in range(pq.ParquetFile(Far(FROM.format(file))).metadata.num_row_groups) if (file, k) not in done][:pieces]
            while todo or waiting:
                while todo and len(waiting) < 2 * AT_ONCE:
                    waiting.append(pool.submit(fetch, *todo.pop(0)))
                _, piece, titles, texts = waiting.pop(0).result()
                now, size = [], 0
                for n, (title, text) in enumerate(zip(titles, texts)):
                    if not any(b.has_entry_by_title(title) for b in whole):
                        text = body(text)
                        if len(text) - (text + "\n## ").index("\n## ") >= MORE:
                            now.append((title, text))
                            size += len(text)
                    if now and (size > BLOCK or n == len(titles) - 1):
                        block = book.execute("INSERT INTO block(held) VALUES (?)", (bz2.compress("\0".join(f"{t}\n{x}" for t, x in now).encode()),)).lastrowid
                        book.executemany("INSERT OR REPLACE INTO page VALUES (?, ?)", [(t, block) for t, _ in now])
                        kept += len(now)
                        now, size = [], 0
                book.execute("INSERT INTO done VALUES (?, ?)", (file, piece))
            print(f"file {file + 1} of {FILES}: {kept:,} articles kept, {(Path(folder) / f'{NAME}.part').stat().st_size / 1e9:.2f} GB, {time.time() - began:.0f} s", flush=True)
    book.close()
    return Path(folder) / f"{NAME}.part"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    make(sys.argv[1]).rename(Path(sys.argv[1]) / NAME)
