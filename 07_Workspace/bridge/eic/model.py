"""The language model inside EIC, with which it understands plain language and gets ideas.

It is one mechanism among others. What it says is a proposal and never a result by itself: other means check it before it
counts. Any server with the common chat interface will do. EIC looks for one on this machine, so nothing leaves it unless
EIC_MODEL_URL names a server elsewhere.
"""
import json
import os
import re
from math import exp
from threading import BoundedSemaphore, Event, Lock
from time import monotonic, sleep, time
from weakref import WeakKeyDictionary

import httpx

OFF = "none"                        # EIC_MODEL_URL=none: work without a language model on purpose
HERE = ("http://127.0.0.1:8820/v1", "http://127.0.0.1:8080/v1", "http://127.0.0.1:11434/v1", "http://127.0.0.1:1234/v1")     # where such servers usually listen
AGAIN = 20.0                        # seconds before looking for a model again when none was found
SILENCE = 900.0                     # seconds without a word after which the model counts as gone. A small machine may read a long request for minutes before it says the first one


class Silent(RuntimeError):
    """The model cannot be reached or gave no usable reply."""


class Empty(Silent):
    """It has thought, and then said nothing."""


class Cut(RuntimeError):
    """What was being said is no longer needed."""


def loads(text):
    """The JSON object in a reply, also when something stands around it."""
    try:
        return json.loads(text)
    except ValueError:
        start = text.find("{")
        while start >= 0:
            try:
                return json.JSONDecoder().raw_decode(text[start:])[0]
            except ValueError:
                start = text.find("{", start + 1)
    raise Silent("The model's reply could not be read.")


def held(pieces, field):
    """How likely a model held what it put into one field of a JSON reply. pieces: [(word part, logarithm of its chance)]."""
    text = "".join(t for t, _ in pieces)
    opened = re.search(rf'"{field}"\s*:\s*("?)', text)
    if not opened:
        return None
    end, at, total = re.compile(r'(?<!\\)"' if opened[1] else r"\s*[,}]").search(text, opened.end()), 0, 0.0
    for token, chance in pieces:
        if at + len(token) > opened.end() and at < (end.start() if end else len(text)):
            total += chance
        at += len(token)
    return round(exp(total), 4)


def firmness(pieces, words):
    """How firmly a model held some words of its reply where they stand for the first time: the chance of their least likely part, as a chain is no stronger than its weakest link. None if they do not stand there.
    What is said again later only repeats what was decided there, and always sounds certain."""
    text, at, out = "".join(t for t, _ in pieces), 0, []
    found = re.search(rf"(?<!\w){re.escape(words)}(?!\w)", text, re.I) if words else None
    for token, chance in pieces if found else ():
        if at < found.end() and at + len(token) > found.start() and re.search(r"\w", token):
            out.append(chance)
        at += len(token)
    return round(exp(min(out)), 4) if out else None


def read(arguments):
    """What a call was given, which the server hands on as JSON. None if it was cut off or is no object."""
    try:
        given = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        return None
    return given if isinstance(given, dict) else None


ALIKE = 0.1                         # the part of a talk that a slot has to hold already for the talk to go there, as the model's server has it by itself


def spoken(messages):
    """A talk as one text, so that it can be seen how far two talks are the same from their beginning. A reply that has been begun stands open at its end, as whatever is written goes on from there."""
    said = [(m.get("content") or "") + (json.dumps(m["tool_calls"]) if m.get("tool_calls") else "") for m in messages]
    return "".join(words + (f"\x1f{m['role']}\x1e" if m is not messages[-1] or m["role"] != "assistant" else "") for words, m in zip(said, messages))


class Said(str):
    """A reply, whether it was cut off because it had grown to the length that was allowed, and whether that was because it did not come to the point. pieces: its word parts, each with the logarithm of its chance, where that was asked for."""
    cut = aimless = held = False                    # held: it is not over, but waits for somebody else to finish
    seat = None                                     # the slot of the model's server in which it was written
    pieces, parts, calls = (), 0, ()                # calls: what the reply calls of the tools that were offered, each {"name", "arguments"}. arguments is None where they could not be read


class Model:
    def __init__(self, url, name="", key="", slots=2):
        self.url, self.name, self.key, self.slots = url.rstrip("/"), name, key, max(1, slots)
        self.local = bool(re.match(r"https?://(127\.0\.0\.1|localhost|\[::1\])[:/]", self.url + "/"))
        self.room, self.lock = BoundedSemaphore(self.slots), Lock()
        self.speaking = set()                       # what each reply that is being written now can be stopped with
        self.begun = WeakKeyDictionary()            # and when its first word came
        self.seats = [{"text": "", "used": 0.0, "kept": False} for _ in range(self.slots)]         # what the server holds in each of its slots as far as it came from here, when that was written, and whether a reply waits there to go on
        self.sitting = set()                        # the slots in which a reply is being written now
        self.spent = {"calls": 0, "read": 0, "written": 0, "seconds": 0.0}
        self.http = httpx.Client(timeout=httpx.Timeout(20, read=SILENCE), headers={"Authorization": f"Bearer {key}"} if key else None, trust_env=not self.local)

    def say(self, messages, shape=None, most=900, heat=0.3, stop=None, seconds=180.0, think=0, seed=None, odds=None, until=None, soon=None, begin="", due=None, hold=None, tools=None):
        """One reply. seconds: how long it may be silent once it has begun to speak. How long it may speak follows from most and from the person, who waits only so long, because a slow machine is no fault of the reply. shape: a JSON schema the reply has to follow, in which case the parsed reply is returned. think: word parts it may think for before it answers. until: the reply ends with these words. soon: (words, letters), the reply is broken off if these words have not come within so many letters.

        begin: the words with which a reply starts. The model gets them as if it had written them already, so it goes on from there and does not begin with its thoughts.
        due: the time (as in time.time()) from which on what has been said by then has to do.
        hold: says whether somebody else needs the machine more. The reply then waits where it is, and goes on from there afterwards. Two replies at once are each written half as fast.
        until: the words with which a reply is over, or a function that says so of what has been written so far whenever a fence of a program is among the last of it.
        tools: what the reply may call, described as the model's server takes it. The server puts them before the model in the form that this model was trained on, and reads the model's call back from that form.
        A reply is over with its first call, which comes back in its field calls: whatever would follow was written before anybody saw what the call brings.
        odds: fields of the shape. How likely the model itself held what it wrote there, from 0 to 1, comes back as {field: chance} in the field "odds", None if the server does not say. True for a text: every word part comes back with its chance."""
        if isinstance(messages, str):
            messages = [{"role": "user", "content": messages}]
        body = {"messages": messages, "max_tokens": most, "temperature": heat, "stream": True, "stream_options": {"include_usage": True}}
        begin, stop = begin if self.local and not think else "", stop or Event()
        if begin:
            body["messages"] = [*messages, {"role": "assistant", "content": begin}]
        if self.name:
            body["model"] = self.name
        if seed is not None:
            body["seed"] = seed
        if self.local:
            body["chat_template_kwargs"] = {"enable_thinking": bool(think)}
            if think:
                body.update(reasoning_budget_tokens=int(think), reasoning_budget_message="\n\nTime is up, so I settle on the best answer so far.\n")
        if shape:
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": "reply", "strict": True, "schema": shape}}
        if odds:
            body.update(logprobs=True, top_logprobs=1)
        if tools:
            body["tools"] = tools
        pieces = []
        try:
            text = self._stream(body, stop, seconds, pieces, soon, until, due, hold if self.local and not think and not shape else None)
            while text.held:
                self.keep(text.seat, True)
                try:
                    while hold() and not stop.is_set() and not (due and time() >= due):
                        sleep(0.1)
                finally:
                    self.keep(text.seat, False)
                if stop.is_set():
                    raise Cut("no longer needed")
                body["max_tokens"] -= text.parts
                text.held, text.cut = False, body["max_tokens"] < 1 or bool(due and time() >= due)
                if text.cut:
                    break
                body["messages"] = [*messages, {"role": "assistant", "content": begin + text}]
                try:
                    more = self._stream(body, stop, seconds, pieces, soon, until, due, hold)
                except Empty:                   # it was at its end already
                    break
                text, said = Said(text + more), more
                text.cut, text.aimless, text.held, text.parts, text.seat = said.cut, said.aimless, said.held, said.parts, said.seat
        except Empty:                       # it has thought and then said nothing: it is asked once more, and answers at once
            if not think or not self.local:
                raise
            body["chat_template_kwargs"] = {"enable_thinking": False}
            text = self._stream(body, stop, seconds, pieces, soon, until, due)
        if shape:
            reply = loads(text)
        else:
            reply = Said((begin + text).strip())
            reply.cut, reply.aimless, reply.pieces, reply.calls, reply.seat = text.cut, text.aimless, pieces if odds else (), text.calls, text.seat
        return {**reply, "odds": {field: held(pieces, field) for field in odds}} if odds and shape else reply

    def seat(self, talk):
        """The slot of the model's server in which a reply is written. The server keeps in each slot what it read and wrote there last, and goes on from that without reading it again. So what continues a talk goes to
        the slot that holds the talk. Everything else goes where the least is lost: not where a reply waits to go on, and otherwise where nothing has been written for the longest time.

        Whoever knows the patient goes on where they stopped, and whoever is new reads the whole chart first. The server used to choose by itself, among the slots that were free at that moment. A reply that had just
        been cut off here had not left its slot yet. So the few words that asked a first answer for its conclusion went to the other slot, where the request and the answer were read anew: 26 seconds for 1,167 word
        parts, and the answer was handed over without the conclusion. A slot that is named is waited for."""
        with self.lock:
            free = [i for i in range(self.slots) if i not in self.sitting] or [0]
            near = {i: len(os.path.commonprefix((self.seats[i]["text"], talk))) for i in free}
            pick = max([i for i in free if not self.seats[i]["kept"]] or free, key=lambda i: (near[i] if near[i] >= ALIKE * len(talk) else 0, -self.seats[i]["used"]))
            self.sitting.add(pick)
            return pick

    def keep(self, seat, on):
        """A reply waits in its slot to go on, or no longer does."""
        with self.lock:
            if seat is not None:
                self.seats[seat]["kept"] = on

    def _stream(self, body, stop, seconds, pieces, soon=None, until=None, due=None, hold=None):
        while not self.room.acquire(timeout=0.2):
            if stop.is_set():
                raise Cut("no longer needed")
        began, parts, usage, why, last, called, second = monotonic(), [], {}, None, None, {}, False
        talk = spoken(body["messages"])
        seat = self.seat(talk) if self.local else None
        body = {**body, "id_slot": seat} if self.local else body
        self.speaking.add(stop)
        try:
            with self.http.stream("POST", f"{self.url}/chat/completions", json=body) as reply:
                if reply.status_code != 200:
                    raise Silent(f"The model's server answered {reply.status_code}: {reply.read()[:300].decode('utf-8', 'replace')}")
                for line in reply.iter_lines():
                    if stop.is_set():
                        raise Cut("no longer needed")
                    if last and monotonic() - last > seconds:
                        if body.get("response_format") or not any(parts):
                            raise Silent("The model took too long.")
                        why = "length"          # what was written until then is kept
                        break
                    if due and time() >= due and any(parts) and why is None:
                        why = "length"
                        break
                    if hold and any(parts) and why is None and hold():
                        why = "held"
                        break
                    if soon and len(said := "".join(parts)) > soon[1] and why is None:
                        if soon[0] not in said:
                            why = "aimless"
                            break
                        soon = None
                    if not line.startswith("data:") or line[5:].strip() == "[DONE]":
                        continue
                    piece = json.loads(line[5:])
                    if piece.get("error"):
                        raise Silent(str(piece["error"])[:300])
                    usage = piece.get("usage") or usage
                    for choice in piece.get("choices") or ():
                        why = choice.get("finish_reason") or why
                        parts.append((choice.get("delta") or {}).get("content") or "")
                        for call in (choice.get("delta") or {}).get("tool_calls") or ():
                            if call.get("index") or 0:          # a second call begins, so the first is complete
                                second = True
                                break
                            first, given = called.setdefault(0, {"name": "", "arguments": ""}), call.get("function") or {}
                            first["name"], first["arguments"] = first["name"] + (given.get("name") or ""), first["arguments"] + (given.get("arguments") or "")
                        last = monotonic()
                        self.begun.setdefault(stop, last)
                        pieces += [(t.get("token") or "", t.get("logprob") or 0.0) for t in (choice.get("logprobs") or {}).get("content") or ()]
                    if second:
                        why = "stop"
                        break
                    if until and parts and ("\n" in parts[-1] and until("".join(parts)) if callable(until) else until in "".join(parts[-40:])):         # looked for here and not by the server, which would also find it in what the model writes down for itself while it thinks
                        why = "stop"
                        break
        except (httpx.HTTPError, json.JSONDecodeError) as error:
            raise Silent(f"The model could not be reached: {type(error).__name__}") from None
        finally:
            self.speaking.discard(stop)
            with self.lock:
                if seat is not None:
                    self.sitting.discard(seat)
                    self.seats[seat].update(text=talk + "".join(parts).lstrip(), used=monotonic())
            self.room.release()
            with self.lock:
                self.spent["calls"] += 1
                self.spent["read"] += usage.get("prompt_tokens") or 0
                self.spent["written"] += usage.get("completion_tokens") or len(parts)       # whoever breaks off gets no account of it, and there is about one word part in each message
                self.spent["seconds"] += monotonic() - began
        text = Said("".join(parts).split(until)[0] if until and not callable(until) else "".join(parts))
        text.cut, text.aimless, text.held, text.parts = why in ("length", "aimless"), why == "aimless", why == "held", usage.get("completion_tokens") or len(parts)
        text.calls, text.seat = [{"name": call["name"], "arguments": read(call["arguments"])} for call in called.values()], seat
        if not text.strip() and not text.held and not text.calls:
            raise Empty("The model gave an empty reply.")
        return text

    def about(self):
        return {"name": self.name or "unnamed", "on this machine": self.local, **{k: round(v, 1) for k, v in self.spent.items()}}


def reach(url, name="", key=""):
    """The model behind an address, or None."""
    here = bool(re.match(r"https?://(127\.0\.0\.1|localhost)", url))
    try:
        with httpx.Client(timeout=2.0 if here else 10.0, headers={"Authorization": f"Bearer {key}"} if key else None, trust_env=not here) as http:
            listed = http.get(f"{url.rstrip('/')}/models")
            if listed.status_code != 200:
                return None
            names = [m.get("id") for m in listed.json().get("data") or () if m.get("id")]
            slots = 2
            if here:
                props = http.get(re.sub(r"/v1/?$", "", url) + "/props")
                slots = props.json().get("total_slots", 2) if props.status_code == 200 else 2
    except (httpx.HTTPError, ValueError, AttributeError):
        return None
    return Model(url, name or (names[0] if names else ""), key, min(4, slots)) if names or name else None


_held, _lock = {"model": None, "looked": -AGAIN}, Lock()


def found():
    """The model EIC works with, or None. Looked for again from time to time, since it may be started later."""
    url = os.environ.get("EIC_MODEL_URL", "").strip()
    if url.lower() == OFF:
        return None
    with _lock:
        if _held["model"] is None and monotonic() - _held["looked"] >= AGAIN:
            name, key = os.environ.get("EIC_MODEL_NAME", ""), os.environ.get("EIC_MODEL_KEY", "")
            _held["model"] = next((m for m in (reach(u, name, key) for u in ((url,) if url else HERE)) if m), None)
            _held["looked"] = monotonic()
        return _held["model"]


def forget():
    """Look for a model afresh at the next opportunity."""
    with _lock:
        _held.update(model=None, looked=-AGAIN)
