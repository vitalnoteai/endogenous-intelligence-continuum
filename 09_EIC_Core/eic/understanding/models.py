"""The three models of one request, and what each has to say against the others.

The user model holds what is known about the person: settings, earlier requests, their field. The reality model holds what
the sides of reality that stand out make likely. The application model holds what the use of the result asks for. Each gives
an opinion on the settings it knows something about. Where an opinion goes against what counts now, that is a challenge:
an assumption is then held less firmly, which can make it worth a question. What the user said stands, and the challenge is
only shown.
"""
from .questions import BY_ID
from .shared import DIRECT, FOUND, IMPLIED, PERMANENT, PROJECT, STATED
from .store import UNSURE

USER, REALITY, USE = "you", "reality", "use"
DOUBT = .6                        # how firmly an assumption is still held after a good challenge
LOUD = .5                         # how strong an opinion has to be to challenge
WORSE = ("little", "waste", "loss", "injury", "many")
# What cannot both hold in use: (setting, values, other setting, its values, why). A deadline is counted in days.
APART = (
    ("operator", ("itself",), "form", ("document", "media", "rules", "theory"), "Something that is read cannot run by itself"),
    ("level", ("new",), "operator", ("expert",), "It would take an expert to run it, and they know little about it"),
    ("lasts", ("once",), "operator", ("itself",), "It is used once, so it does not have to run by itself"),
    ("proof", ("repeat", "tested"), "deadline", (0, 1, 2), "There is no time left to test it before the deadline"),
    ("use", ("publish", "convince"), "proof", ("none",), "Others will ask how you know"),
    ("worst", ("injury", "many"), "proof", ("none",), "Someone could be hurt, and nothing would show that it is right"),
)


def _has(value, wanted):
    return any(v in wanted for v in (value if isinstance(value, list) else [value]) if isinstance(v, (str, int)))


def opinions(picture, raised):
    """setting -> [(who, value, how strong, why)], strongest first."""
    out = {}
    for e in picture.entries():
        if e.value != UNSURE and (e.how in (PROJECT, PERMANENT) or e.by in ("earlier requests", "understanding") and e.how in (FOUND, IMPLIED)):
            out.setdefault(e.id, []).append((USER, e.value, e.confidence, e.basis))
    for id, values in raised.items():
        if id in BY_ID and values and BY_ID[id].kind != "many":
            value = max(values, key=values.get)
            out.setdefault(id, []).append((REALITY, value, values[value], "The sides of reality it touches"))
    return {k: sorted(v, key=lambda x: -x[2]) for k, v in out.items()}


def challenges(picture, raised):
    """Every place where one model speaks against what counts now: setting, held, by, says, why, and whether it is open."""
    held, out = picture.held(), []
    for id, those in opinions(picture, raised).items():
        e = held.get(id)
        if not e or e.value == UNSURE:
            continue
        if e.how in (DIRECT, STATED) and id != "worst":        # a guess does not argue with the user, except where someone could be hurt
            continue
        for who, value, strong, why in those:
            worse = id != "worst" or not isinstance(e.value, str) or value in WORSE and WORSE.index(value) > WORSE.index(e.value)
            if value != e.value and strong >= LOUD and worse and not (e.how in (PROJECT, PERMANENT) and who == USER):
                out.append(dict(setting=id, held=e.value, how=e.how, by=who, says=value, why=why))
                break
    value = {k: e.value for k, e in held.items() if e.value != UNSURE}
    if isinstance(value.get("deadline"), str) and len(value["deadline"]) == 10:
        value["deadline"] = max(0, (type(picture.today).fromisoformat(value["deadline"]) - picture.today).days)
    for a, these, b, those, why in APART:
        if a in value and b in value and _has(value[a], these) and _has(value[b], those):
            weak = min((a, b), key=lambda k: held[k].rank)     # the one that rests on less is in question
            strong = b if weak == a else a
            out.append(dict(setting=weak, held=held[weak].value, how=held[weak].how, by=USE, says=None, why=why, against=strong))
    for c in out:
        c["open"] = c["how"] not in (DIRECT, STATED, PROJECT, PERMANENT)
    return out


def doubted(found):
    """setting -> how firmly it is still held."""
    return {c["setting"]: DOUBT for c in found if c["open"]}


def route(picture, aim_of):
    """Another way to the same end, or None. The user asked for one thing and gave trouble as the reason: "a leaflet, because
    many skip the last dose". The thing asked for helps only if it is a cure for that trouble, so work on the trouble itself is
    named beside it. aim_of: what a sentence about trouble asks for, as an outcome. Nothing here says that it is better."""
    wanted, why = picture.best("outcome"), picture.value("why")
    if not wanted or not isinstance(why, str) or picture.value("swap") == "no" or wanted.value not in ("make", "explain", "answer", "learn", "run"):
        return None
    direct = aim_of(why)
    if direct is None or direct == wanted.value:
        return None
    return dict(value=direct, basis=f"You gave trouble as the reason: {why}")
