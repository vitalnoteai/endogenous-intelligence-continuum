"""The request as connected tasks, and the words that stop, pause or take up work.

"Write a leaflet, translate it into Spanish and send it to the clinic" is three tasks. The second needs the first, and the
third needs the second. `split` finds them from the orders in the message and from what each one refers to. What holds for all of
them, such as a rule or a deadline, is kept once, beside them.

`halt` reads whether a message stops, pauses or resumes the work. It takes only a message that says nothing else, because "stop
the leak" is a request. `barred` reads whether one takes back what EIC may do outside. Words can take a permission back.
They can never give one.
"""
import re

from .reader import POLITE, act, sentences, verb, wished
from .words import base, content

ORDER = re.compile(r"^(?:(?:and|so|but|now|next|first|second|third|finally|lastly|also|then|just|after that|afterwards|once (?:that|it)(?:'s| is) done)[, ]+)+", re.I)
AFTER = re.compile(r"\b(?:then|next|after that|afterwards|finally|lastly|once (?:that|it)(?:'s| is) done)\b", re.I)
CUT = re.compile(r";\s+|,?\s+(?:and then|then|and also|and)\s+|,\s+", re.I)
POINTS = re.compile(r"^(?:\W*\w+\W+){1,4}?(?:it|them|that|this|those|these)\b|\b(?:from|with|for|of|on|in|to|into|about|using) (?:it|them|that|this|those|these)\b", re.I)
BOTH = re.compile(r"^((?:an?|one|two|three|some) (?:(?!(?:about|of|for|to|with|on|in|that|by|from|which)\b)[\w'-]+ ?)+?),? and ((?:an?|one|two|three|some) [\w' -]+?)(?= (?:for|to|about|that|which|by|with|in|on|so|because)\b|[.!?]?$)", re.I)
THING = r"(?: (?:working|work))?(?: (?:on|with))?(?: (?:it|this|that|everything|all of it|all this|the request|the work|this request|for now|right now|now|please|entirely|altogether|again|here|there|a moment|a minute|until (?:i|we) (?:say|tell)[^.]*))*"
HALTS = (("stopped", r"stop|cancel|abort|scrap|drop|forget|never ?mind|call it off|leave it"), ("paused", r"pause|hold off|hold on|wait|not now|not yet|put it on hold|put this on hold"),
         ("open", r"resume|go on|carry on|continue|keep going|pick (?:it|this) up|start again|take it up"))
BARS = re.compile(r"\b(?:don't|do not|you may not|you must not|you can't|you cannot|never|stop) (?:act\w*|chang\w* anything|do\w* anything|touch\w* (?:anything|the (?:live )?system)|tak\w* (?:any )?(?:steps?|actions?)|run\w* anything)"
                  r"(?: (?:outside|there|in the (?:live )?system|on (?:my|our) behalf|without asking|any ?more|for now|yourself|by yourself))*\s*[.!]*$|\b(?:i|we) (?:take back|withdraw|revoke) (?:my|our|the|that|your) (?:permission|consent|approval|yes)\b", re.I)


def halt(message):
    """"stopped", "paused" or "open" when that is all the message says, else None."""
    text = POLITE.sub("", re.sub(r"^(?:no|ok|okay|actually|sorry|please)[, ]+", "", message.strip(), flags=re.I)).strip(" .!")
    return next((state for state, words in HALTS if re.fullmatch(rf"(?:{words}){THING}", text, re.I)), None)


def barred(message):
    """Whether the message takes back what EIC may do outside."""
    return any(BARS.search(s) for s in sentences(message))


def _pieces(sentence):
    """The orders in one sentence, each with whether a word says that it comes after the one before."""
    out, start, text = [], 0, sentence.strip(" .!?")
    cuts = [m for m in CUT.finditer(text) if verb(_order(text[m.end():])) and not re.match(r"\w+ing\b", text[m.end():])]
    for m in [*cuts, None]:
        piece = text[start:m.start() if m else len(text)]
        out.append((piece, bool(AFTER.search(ORDER.match(piece)[0] if ORDER.match(piece) else "") or start and AFTER.search(link))))
        if m:
            start, link = m.end(), m[0]
    return out


def _order(piece):
    bare = POLITE.sub("", ORDER.sub("", piece.strip())) if not wished(ORDER.sub("", piece.strip())) else ORDER.sub("", piece.strip())
    return bare[:1].upper() + bare[1:]


def split(message):
    """The tasks in a message: id, what to do (word for word), the verb, and the ids of the tasks each one needs."""
    out = []
    for sentence in sentences(message):
        kind, wish = act(_order(sentence)), wished(_order(sentence))
        if kind not in ("instruct", "ask") or wish and re.search(r"\b(?:have|has|need|needs) to be\b", sentence, re.I):
            continue
        for piece, after in _pieces(sentence):
            do = _order(piece)
            does = verb(do)
            if not does and out and piece is not sentence.strip(" .!?") and not wish:
                out[-1]["do"] += ", " + piece                # "and the reasons" belongs to the task before it
                continue
            rest = re.sub(r"^\w+\s+", "", POLITE.sub("", do), count=1) if does else ""
            two = BOTH.match(rest) if does else None         # "a logo and a flyer" are two things to make
            for what in ([two[1], two[2]] if two else [None]):
                end = rest[two.end():] if two else ""
                text = f"{does.capitalize()} {what}{end}" if two else do
                words = [w for w in content(text) if w != base(does or "")]
                needs = []
                if out and what in (None, two and two[1]):
                    if after or POINTS.search(do):
                        needs = [out[-1]["id"]]
                    needs += [t["id"] for t in out if t["id"] not in needs and t["made"] and t["made"] in words]
                out.append(dict(id=len(out) + 1, do=text, does=does or ("make" if wish else "answer"), needs=sorted(needs), made=_made(text, does)))
    return [{k: v for k, v in t.items() if k != "made"} for t in out]


def _made(text, does):
    """The thing a task leaves behind, by which a later one may name it."""
    m = re.match(r"\w+ (?:me |us )?(?:an?|the|my|our|some) ((?:[a-z-]+ )*?[a-z-]+)(?= (?:for|to|about|of|that|which|by|with|in|on|from|so|because)\b|[,.]|$)", text, re.I) if does else None
    return base(m[1].split()[-1].lower()) if m else None
