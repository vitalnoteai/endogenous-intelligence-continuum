"""Who does what to whom, from the order of the words. "The nurse calls the doctor" and "the doctor calls the nurse" hold the
same words, and only their order says who acts.

`roles` gives one row for each clause: who acts, what they do, to what, for or to whom, and whether it is denied. In "the pump
was repaired by Ana" the one who acts comes last, and it is found there. A clause it cannot take apart is left out.
"""
import re

from .knowledge import is_a, kinds
from .words import base, share

BE, HAVE = set("am is are was were be been being gets got get".split()), set("have has had having".split())
AUX = BE | HAVE | set("keep keeps kept start starts started do does did can could will would shall should may might must cannot can't won't don't doesn't didn't couldn't wouldn't shouldn't isn't aren't wasn't weren't".split())
NOT = set("not never no nobody none cannot hardly neither nothing".split())
SMALL = set("a an the my our your his her its their this that these those some any all both each every many few most other another".split())
WHO = set("i we you he she it they who which that them us him me nobody everyone everybody someone somebody anyone people".split())
PLACES = set("in on at by for to with from of about into onto over under after before during without against between through near behind until since as than".split())
CUT = re.compile(r"[.;:!?,]+\s*|\s+(?:and|but|or|so|because|while|when|whenever|if|although|though|then|after|before|until|unless|where)\s+(?=(?:(?:the|a|an|my|our|your|his|her|their|its|some|all|many|most|every|each|this|that) )?(?:[\w-]+ ){0,2}?[\w'-]+)", re.I)
IRREGULAR = dict(broke="break", broken="break", took="take", taken="take", gave="give", given="give", sent="send", lost="lose", told="tell", wrote="write", written="write", forgot="forget",
                 forgotten="forget", left="leave", went="go", gone="go", came="come", stole="steal", stolen="steal", hurt="hurt", bought="buy", sold="sell", paid="pay", kept="keep",
                 held="hold", found="find", made="make", saw="see", seen="see", said="say", read="read", hit="hit", ran="run", fell="fall", felt="feel", met="meet", built="build", brought="bring",
                 taught="teach", caught="catch", understood="understand", chose="choose", chosen="choose", drove="drive", driven="drive", shut="shut", cut="cut", put="put", bit="bite", bitten="bite")


def plain(word, least=.2):
    """The verb a word is a form of, or None."""
    w = word.lower()
    if w in IRREGULAR:
        return IRREGULAR[w]
    for a, b in (("ies", "y"), ("ied", "y"), ("es", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e"), ("s", ""), ("", "")):
        if w.endswith(a) and len(w) - len(a) >= 2:
            stem = w[:len(w) - len(a)] + b if a else w
            for s in (stem, stem[:-1] if a in ("ed", "ing") and len(stem) > 3 and stem[-1:] == stem[-2:-1] else ""):
                if s and kinds(s, "v") and share(s, "v") >= least:
                    return s
    return None


def _group(words):
    """A group of words without what comes before its names, or "" when nothing is left."""
    words = [w for w in words if w.lower() not in SMALL | NOT and not (w.lower().endswith("ly") and len(w) > 4)]
    return " ".join(words)


def _verbal(low, i):
    """How likely the word at this place is the verb of the clause."""
    w, before, after = low[i], low[i - 1], low[i + 1] if i + 1 < len(low) else ""
    if w in PLACES | SMALL | WHO | NOT or before in SMALL | PLACES or not plain(w, .02):
        return 0.0
    score = 1.0 if w in IRREGULAR or w.endswith("ed") else share(plain(w, .02), "v")
    score += .5 if before in WHO or acts(before) else .25 if before.endswith("s") != w.endswith("s") else 0       # one of the two carries the s
    return score + (.4 if after in SMALL | WHO else .2 if after in PLACES or not after else 0) - (.3 if acts(w) else 0)


def _clause(words):
    low = [w.lower() for w in words]
    denied = any(w in NOT or w.endswith("n't") for w in low)
    place = None
    for i, w in enumerate(low):
        if w in AUX:
            j = next((j for j in range(i + 1, len(low)) if low[j] not in AUX | NOT and not low[j].endswith("ly")), None)
            if i and j is not None and plain(low[j]) and low[j] not in SMALL and low[j] not in PLACES:
                place = (i, j)
            break
        if i == len(low) - 1 or i > 11:
            break
    if not place:                                             # no helping word: the likeliest verb after the first word
        best = max(((_verbal(low, i), -i) for i in range(1, min(len(low), 12))), default=(0, 0))
        place = (-best[1], -best[1]) if best[0] >= .6 else None
    if not place:
        return None
    i, j = place
    stop = next((k for k in range(i) if low[k] in PLACES), i)
    first, verb, rest = _group(words[:stop]) or _group(words[stop + 1:i]), plain(low[j], .02), words[j + 1:]      # "many of my patients"
    passive = any(w in BE for w in low[i:j]) and (low[j].endswith(("ed", "en")) or low[j] in IRREGULAR) and not low[j].endswith("ing")
    parts, key = {"": []}, ""
    for w in rest:
        if w.lower() in PLACES:
            key = w.lower()
            parts.setdefault(key, [])
        else:
            parts[key].append(w)
    what, to = _group(parts[""]), _group(parts.get("to") or parts.get("for") or [])
    if passive:
        who, what = _group(parts.get("by") or []), first
    else:
        who = first
    if not to and not passive and verb in ("give", "send", "tell", "show", "teach", "offer", "ask", "bring") and parts[""]:
        names = [k for k, w in enumerate(parts[""]) if w.lower() in SMALL]
        if len(names) >= 2 or parts[""][0].lower() in ("me", "us", "him", "her", "them"):       # "gives the patient a leaflet"
            cut = 1 if parts[""][0].lower() in ("me", "us", "him", "her", "them") else names[1]
            to, what = _group(parts[""][:cut]), _group(parts[""][cut:])
    return dict(who=who, does=verb, what=what, to=to, denied=denied)


def roles(text):
    """Rows of who, does, what, to and denied, one for each clause that says so."""
    out = []
    for piece in CUT.split(text):
        words = re.findall(r"[A-Za-z][\w'’-]*|\d+", (piece or "").replace("’", "'"))
        found = _clause(words) if 2 <= len(words) <= 30 else None
        if found and (found["who"] or found["what"]):
            if out and found["who"].lower() in ("it", "they", "he", "she", "that", "which", "who"):       # stands for the last one that fits
                before = [r[k] for r in reversed(out) for k in ("what", "who") if r[k] and r[k].lower() not in WHO]
                said = found["who"].lower()
                people = [b for b in before if acts(b)]
                found["who"] = next(iter(people if said in ("he", "she", "who") else people or before if said == "they" else before), found["who"])
            out.append(found)
    return out


def acts(name):
    """Whether a name is that of a person, and not of a thing."""
    last = (name.split() or [""])[-1]
    return last.lower() in WHO - {"it", "that", "which"} or is_a(last, ("person", "social_group")) >= .5
