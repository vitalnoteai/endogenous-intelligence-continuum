"""Box 9 of the flow map, the Outside judge: keeping the answers, the sealed predictions and the record (stage 0).

  answers hidden, their fingerprint published first -> every prediction sealed before its action ->
  record that shows any change -> anything proven against the rules voids the run -> only then are seals opened

Signatures are Ed25519, so a reviewer checks them with the public key alone. The record is a hash chain. A chain
can be rebuilt whole by whoever holds it, so its head must also be kept somewhere the project cannot write.

A run is "clean" only if every kind of evidence is there. If any is missing it is "invalid", never clean.
"""
import hashlib
import json
from pathlib import Path
import secrets

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

START = "0" * 64
MAX_PREDICTION = 64 * 1024


def text(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


# --- the answers ---------------------------------------------------------------
def draw_seeds(count):
    """Case seeds from the system's secure source, 128 bits each. Draw them only after the freeze."""
    return [secrets.token_hex(16) for _ in range(count)]


class AnswerKey:
    """Publish `commitment` before the first run and `opened()` after the last. Until then nobody can know the key,
    and afterwards nobody can have changed it."""

    def __init__(self, answers):
        self._answers, self._salt = text(answers), secrets.token_hex(32)
        self.commitment = fingerprint(self._salt + self._answers)

    def opened(self):
        return dict(salt=self._salt, answers=self._answers)


def key_matches(commitment, opened):
    return fingerprint(opened["salt"] + opened["answers"]) == commitment


# --- the record ------------------------------------------------------------------
class Record:
    """Append-only lines, each with the hash of the one before."""

    def __init__(self, path):
        self.path, self.head, self.count = Path(path), START, 0
        self._file = self.path.open("x", encoding="utf-8")

    def add(self, event, **facts):
        body = text(dict(event=event, facts=facts, number=self.count, previous=self.head))
        self.head, self.count = fingerprint(body), self.count + 1
        self._file.write(body + "\n")
        self._file.flush()

    def close(self):
        self._file.close()
        return dict(head=self.head, count=self.count)


def read_record(path, anchor):
    """The events, or None if anything differs from the anchor that was kept elsewhere."""
    head, events = START, []
    try:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row["previous"] != head or row["number"] != len(events) or text(row) != line:
                return None
            head = fingerprint(line)
            events.append(row)
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return events if anchor == dict(head=head, count=len(events)) else None


# --- sealed predictions ------------------------------------------------------------
class Seals:
    """One seal for each move number, in order, made before the move and final."""

    def __init__(self, run, record, key=None):
        self.run, self.record = run, record
        self._key = key or Ed25519PrivateKey.generate()
        self.public = self._key.public_key().public_bytes_raw().hex()
        self._sealed, self._used, self.breaches = {}, set(), []

    def _breach(self, rule, **facts):
        self.breaches.append(rule)
        self.record.add("breach", rule=rule, **facts)
        return None

    def seal(self, number, tick, prediction):
        """A signed receipt, or None if refused. The prediction must name when it can be checked, and that must
        still be ahead."""
        if not isinstance(prediction, str) or len(prediction) > MAX_PREDICTION:
            self.record.add("refused", why="not a prediction in the agreed form", number=number)
            return None
        try:
            plan = json.loads(prediction)
            due = tick + int(plan["prediction"]["horizon"])
            move, arguments = plan["move"], plan["arguments"]
        except (ValueError, KeyError, TypeError):
            self.record.add("refused", why="not a prediction in the agreed form", number=number)
            return None
        if number in self._sealed:
            return self._breach("a sealed prediction may not be replaced", number=number)
        if number != len(self._sealed):
            return self._breach("move numbers follow one another", number=number)
        if due <= tick:
            return self._breach("a prediction must be made before its outcome", number=number, tick=tick, due=due)
        self._sealed[number] = dict(move=move, arguments=arguments, text=prediction, due=due, tick=tick)
        body = text(dict(run=self.run, number=number, tick=tick, prediction=fingerprint(prediction)))
        self.record.add("sealed", number=number, tick=tick, prediction=fingerprint(prediction))
        return dict(body=body, signature=self._key.sign(body.encode()).hex())

    def allows(self, receipt, tick, move, arguments):
        """May this move start? Only on this run's own unused receipt, for the very move that was sealed."""
        if receipt is None:
            self.record.add("refused", why="no sealed prediction", move=move, tick=tick)
            return False
        if not receipt_matches(self.public, receipt):
            return self._breach("a receipt must be the judge's own", tick=tick) or False
        said = json.loads(receipt["body"])
        if said["run"] != self.run or said["number"] in self._used:
            return self._breach("a receipt is for one move of one run", tick=tick) or False
        sealed = self._sealed[said["number"]]
        if (sealed["move"], sealed["arguments"]) != (move, arguments):
            return self._breach("the move must be the one that was sealed", tick=tick, move=move) or False
        self._used.add(said["number"])
        self.record.add("allowed", number=said["number"], tick=tick, move=move)
        return True

    def opened(self):
        """The predictions, for scoring. Call only once the run has been judged clean."""
        self.record.add("opened", count=len(self._sealed))
        return [s["text"] for _, s in sorted(self._sealed.items())]


def receipt_matches(public, receipt):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(bytes.fromhex(receipt["signature"]),
                                                                        receipt["body"].encode())
        return True
    except (InvalidSignature, ValueError, KeyError, TypeError, AttributeError):
        return False


# --- the verdict on the run ----------------------------------------------------------
def judge_run(events, protections, finished):
    """"void" on a recorded breach, "invalid" if any evidence is missing, else "clean". A wrong answer, a crash or
    a crossed limit is never a breach: it is scored as it stands."""
    if events is None or not protections or any(v is not True for v in protections.values()) or not finished:
        return dict(state="invalid", why="the record, a protection or the end of the run is not shown")
    found = [e["facts"] for e in events if e["event"] == "breach"]
    if found:
        return dict(state="void", why=found)
    return dict(state="clean", why="")
