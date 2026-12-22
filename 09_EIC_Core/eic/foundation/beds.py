"""Where ideas are kept while they wait, so that running short of memory costs time and not ideas.

  beds           ready to work on: the whole design, with every situation that was looked at
  waiting room   packed small in memory: the changes that lead to the design, from which it can be made again
  charts         the same on disk, for as long as this work lasts

An idea that is called back is made again from its changes and looked at again, and that effort counts like any other.
"""
import os
import pickle
import tempfile
import zlib


class Charts:
    """A file only this process has, gone when it ends."""

    def __init__(self):
        self.file, self.owner, self.kept = None, None, 0

    def put(self, text):
        if self.file is None or self.owner != os.getpid():      # a copy of the process starts its own, and still reads the old one
            self.file, self.owner = tempfile.TemporaryFile(prefix="eic-charts-"), os.getpid()
        at = os.lseek(self.file.fileno(), 0, os.SEEK_END)
        try:
            if os.write(self.file.fileno(), text) < len(text):
                return None
        except OSError:
            return None
        self.kept += 1
        return self.file, at, len(text)

    @staticmethod
    def get(where):
        file, at, n = where
        return os.pread(file.fileno(), n, at)


def packed(what):
    return zlib.compress(pickle.dumps(what, pickle.HIGHEST_PROTOCOL), 1)


def opened(text):
    return pickle.loads(zlib.decompress(text))
