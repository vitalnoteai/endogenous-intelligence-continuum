"""What is decided before any outcome is seen, and the ledger that shows whether anyone changed it afterwards."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import time

from .judge import CORRECT, RIGHTLY_NOT

HERE = Path(__file__).resolve().parent
FIRST = "0" * 64
# primary: which outcomes count as success, in words of judge.py. worthwhile: the smallest gain that counts. critical: family -> loss allowed.
NEEDED = {"name", "primary", "worthwhile", "critical", "arms", "comparisons", "problems", "seeds", "limits", "exclusions", "sample", "sure", "requirements"}
LIMITS = {"effort", "seconds", "grace", "cpus", "memory_mb"}


class Refused(RuntimeError):
    """The comparison may not go on."""


def digest(what):
    return hashlib.sha256(json.dumps(what, sort_keys=True).encode()).hexdigest()


def tree_digest(folder, kinds=(".py", ".json", ".tsv", ".md")):
    """One mark for all the files of these kinds under a folder, with their names."""
    h = hashlib.sha256()
    for p in sorted(Path(folder).rglob("*")):
        if p.suffix in kinds and p.is_file():
            h.update(str(p.relative_to(folder)).encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


class Ledger:
    """Lines that are only ever added. Each is signed together with the one before it, with a key that only the evaluator can read.

    A changed, moved, missing or invented line shows, and so does one cut from the end, because the last line's mark is kept, signed, in a file
    of its own. What does not show is putting back an old copy of both files; for that the head has to be written down elsewhere, and `score` prints it.
    """

    def __init__(self, folder):
        self.path, self.head, self.key = (Path(folder) / n for n in ("ledger.jsonl", "ledger.head", "ledger.key"))

    def _sign(self, what):
        return hmac.new(self.key.read_bytes(), json.dumps(what, sort_keys=True).encode(), hashlib.sha256).hexdigest()

    def lines(self):
        return [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines()] if self.path.exists() else []

    def add(self, what, **more):
        if not self.key.exists():
            with os.fdopen(os.open(self.key, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
                f.write(secrets.token_bytes(32))
        lines = self.lines()
        line = dict(what=what, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **more, before=lines[-1]["mark"] if lines else FIRST)
        line["mark"] = self._sign(line)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
            f.flush()
            os.fsync(f.fileno())
        end = dict(lines=len(lines) + 1, mark=line["mark"])
        new = self.head.with_suffix(".new")
        new.write_text(json.dumps(end | dict(signed=self._sign(end))), encoding="utf-8")
        new.replace(self.head)
        return line

    def fault(self):
        """What is wrong with the ledger, or None."""
        try:
            before, n = FIRST, 0
            for n, line in enumerate(self.lines(), 1):
                if line["before"] != before or not hmac.compare_digest(line["mark"], self._sign({k: v for k, v in line.items() if k != "mark"})):
                    return f"line {n} is not as it was written"
                before = line["mark"]
            end = json.loads(self.head.read_text(encoding="utf-8"))
            signed = end.pop("signed")
            if not hmac.compare_digest(signed, self._sign(end)) or end != dict(lines=n, mark=before):
                return "lines are missing from the end"
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            return f"the ledger cannot be read: {type(e).__name__}"
        return None


def declare(folder, plan, eic_digest, problems):
    """Write the declaration into an empty folder that only the evaluator can read, and seal its mark as the first line of the ledger."""
    folder = Path(folder).resolve()
    _complete(plan)
    if plan["problems"]["set"] == "held out" and any((p / ".git").exists() for p in (folder, *folder.parents)):
        raise Refused("held-out problems are never written inside a repository")
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise Refused("a declaration is made once, in an empty folder, before anything was run")
    folder.chmod(0o700)
    whole = dict(plan, eic=eic_digest, evaluator=tree_digest(HERE, (".py",)), problem_mark=digest(problems))
    (folder / "declaration.json").write_text(json.dumps(whole, indent=1), encoding="utf-8")
    (folder / "problems.json").write_text(json.dumps(problems), encoding="utf-8")
    Ledger(folder).add("declared", declaration=digest(whole))
    return whole


def _complete(plan):
    if set(plan) != NEEDED:
        raise Refused(f"the declaration lacks {sorted(NEEDED - set(plan))} and has too much: {sorted(set(plan) - NEEDED)}")
    names = [a["name"] for a in plan["arms"]]
    if len(set(names)) < len(names) or not plan["comparisons"] or any({c["new"], c["old"]} - set(names) or c["new"] == c["old"] for c in plan["comparisons"]):
        raise Refused("every arm needs a name of its own, and every comparison two of them")
    if set(plan["limits"]) != LIMITS or not plan["seeds"]:
        raise Refused(f"limits must be exactly {sorted(LIMITS)}, and seeds may not be empty")
    if not (plan["sample"].get("families") and str(plan["sample"].get("reason", "")).strip()):
        raise Refused("the sample needs a number of families and the reason for it")
    if not 0 <= plan["worthwhile"] <= 1 or not 0.5 < plan["sure"] < 1 or not plan["primary"]:
        raise Refused("the smallest worthwhile gain, the certainty or the primary measure is missing")
    if not set(plan["primary"]) <= {CORRECT, RIGHTLY_NOT}:
        raise Refused("only a right answer, or being right that there is none, can count as success")
    if any(set(x) != {"family", "reason"} for x in plan["exclusions"]):
        raise Refused("an exclusion names a family and a reason, and is made before anything is run")


def declared(folder, mark=None):
    """The declaration and the problems, if neither they, the ledger nor the evaluator were changed since. Otherwise it is refused.

    mark: the ledger's mark as it was printed when the declaration was made. Whoever holds the folder holds its key too and could
    seal another declaration in it. Only a mark that was written down elsewhere shows that.
    """
    folder, ledger = Path(folder), Ledger(folder)
    bad = ledger.fault()
    if bad:
        raise Refused(f"the ledger was tampered with: {bad}")
    lines = ledger.lines()
    if not lines or lines[0]["what"] != "declared":
        raise Refused("nothing was declared here")
    if mark and lines[0]["mark"] != mark:
        raise Refused("this is not the declaration whose mark was written down")
    try:
        whole = json.loads((folder / "declaration.json").read_text(encoding="utf-8"))
        problems = json.loads((folder / "problems.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Refused(f"the declaration cannot be read: {e}") from None
    if digest(whole) != lines[0]["declaration"]:
        raise Refused("the declaration is not the one that was sealed")
    if digest(problems) != whole["problem_mark"]:
        raise Refused("the problems are not the ones that were declared")
    if tree_digest(HERE, (".py",)) != whole["evaluator"]:
        raise Refused("the evaluator was changed after the declaration")
    return whole, problems, ledger
