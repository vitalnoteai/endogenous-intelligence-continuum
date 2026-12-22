"""What the user's own answers ask of a result, setting by setting.

An answer works in one of two ways. It makes something more or less likely or weighty (`leanings`): a place far from help
makes a lost connection likely, and a mistake that cannot be undone makes a second look worth more. Or it is a demand the
result has to meet (`terms`), with a sign or a line by which a written draft can be checked. `eic/understanding/questions.py`
says for each setting which it is.

The numbers in LEAN are the engineer's starting values. A share says how likely a value becomes, a factor how much more a part
weighs. What the user reports as missing or not needed moves the weight of the parts (experience.py).
"""
from .questions import BY_ID
from .shared import PERMANENT
from .store import UNSURE

MINE = ("grasp", "tone", "words", "present")                # how EIC should speak to this user, not to anyone else the result goes to
AT_WORK = ("standards", "judge", "ambitions", "equipment", "review", "means")      # habits of the user's work, for requests that belong to it
FAR = .5                                                     # below this fit, a habit of work is left out of a request

# (setting, answer) -> more likely values, and factors for the weight of parts. "crowd" is how dear each further part is.
LEAN = {
    ("touches", "health"): dict(worst=("injury", .8)), ("touches", "people"): dict(worst=("loss", .6)), ("touches", "living"): dict(worst=("loss", .4)),
    ("touches", "nature"): dict(worst=("loss", .5), lasts=("years", .4)), ("touches", "machines"): dict(events=("parts", .5)), ("touches", "software"): dict(events=("change", .5)),
    ("touches", "places"): dict(lasts=("decades", .5)), ("touches", "matter"): dict(worst=("waste", .4)), ("touches", "groups"): dict(events=("change", .4)),
    ("touches", "space"): dict(events=("parts", .8), worst=("loss", .7)), ("touches", "ideas"): dict(use=("know", .5)), ("touches", "culture"): dict(level=("some", .4)),
    ("setting", "home"): dict(operator=("anyone", .7)), ("setting", "work"): dict(operator=("trained", .6)), ("setting", "care"): dict(worst=("injury", .7)),
    ("setting", "school"): dict(level=("new", .6)), ("setting", "outside"): dict(events=("weather", .8)), ("setting", "moving"): dict(events=("offline", .7)),
    ("setting", "online"): dict(events=("attack", .7)), ("setting", "remote"): dict(events=("offline", .9)), ("setting", "harsh"): dict(events=("parts", .9)),
    ("setting", "anywhere"): dict(operator=("anyone", .5)),
    ("scale", "one"): dict(factors={"rush": .2, "upkeep": .7}), ("scale", "tens"): dict(events=("mistakes", .7)), ("scale", "thousands"): dict(events=("rush", .8)),
    ("scale", "millions"): dict(events=("rush", .95), worst=("many", .3)), ("scale", "all"): dict(events=("rush", .95), worst=("many", .4)),
    ("undo", "yes"): dict(factors={"second look": .6, "safe fallback": .7}), ("undo", "hard"): dict(factors={"second look": 1.3}),
    ("undo", "no"): dict(factors={"second look": 1.7, "safe fallback": 1.5, "trial": 1.3}),
    ("trigger", "problem"): dict(factors={"ready to use": 1.4}), ("trigger", "risk"): dict(factors={"safe fallback": 1.4}), ("trigger", "duty"): dict(factors={"sources": 1.4}),
    ("trigger", "routine"): dict(lasts=("years", .8)), ("trigger", "curious"): dict(use=("know", .8)),
    ("served", "family"): dict(receiver=("other", .8)), ("served", "team"): dict(receiver=("other", .8)), ("served", "customers"): dict(receiver=("other", .9)),
    ("served", "care"): dict(receiver=("other", .8), worst=("injury", .5)), ("served", "public"): dict(receiver=("other", .9), level=("new", .7)),
    ("served", "future"): dict(lasts=("decades", .8)), ("served", "nature"): dict(worst=("loss", .5)), ("served", "machine"): dict(operator=("itself", .8)),
    ("served", "me"): dict(receiver=("me", .9)),
    ("speed", 1): dict(factors={"trial": .5, "upkeep": .5, "crowd": 1.5}), ("speed", 2): dict(factors={"trial": .8, "upkeep": .8, "crowd": 1.2}),
    ("speed", 4): dict(factors={"upkeep": 1.2, "trial": 1.2}), ("speed", 5): dict(factors={"upkeep": 1.5, "trial": 1.5, "crowd": .8}),
    ("simple", 1): dict(factors={"crowd": 2.0}), ("simple", 2): dict(factors={"crowd": 1.4}), ("simple", 4): dict(factors={"crowd": .7}), ("simple", 5): dict(factors={"crowd": .4}),
    **{("fragile", k): dict(worst=("injury", .5)) for k in ("children", "patients", "older", "disabled", "workers", "consent", "bystanders")},
    ("fragile", "animals"): dict(worst=("loss", .5)), ("fragile", "habitat"): dict(worst=("loss", .6)),
}
# (setting, answer) -> (what the result must have, a sign of it in a draft)
DEMAND = {
    ("new", 1): ("Only ways that have worked elsewhere, and where", r"\b(proven|used (?:by|in)|worked|established|standard)\b"),
    ("new", 2): ("Mostly known ways, with what is new in it named", r"\b(new|known|proven)\b"),
    ("new", 4): ("At least one way that is not the usual one", r"\b(new|unusual|different|instead)\b"),
    ("new", 5): ("What is new in it, held against what there is already", r"\b(new|first|unlike|no one|nobody)\b"),
    ("since", "always"): ("Whether it could ever have worked the way it was made", r"\b(design|made|never)\b"),
    ("since", "change"): ("What was changed just before it began, looked at first", r"\b(chang|since|before|update)\w*\b"),
    ("since", "gradual"): ("What wears, fills up or grows with time, looked at first", r"\b(wear|worn|grow|build|slow|time)\w*\b"),
    ("since", "sudden"): ("The last thing that happened before it", r"\b(sudden|before|last|broke)\w*\b"),
    ("since", "sometimes"): ("What the bad times have in common", r"\b(when|each time|pattern|common|only)\b"),
    ("ahead", "hours"): ("A forecast for the next hours, with how sure it is", r"\bhours?\b|%"), ("ahead", "days"): ("A forecast for the next days, with how sure it is", r"\bdays?\b|%"),
    ("ahead", "months"): ("A forecast for the next months, with how sure it is", r"\bmonths?\b|%"), ("ahead", "years"): ("A forecast for the next years, with how sure it is", r"\byears?\b|%"),
    ("ahead", "decades"): ("A forecast over decades, with how fast it becomes unsure", r"\bdecades?\b|%"),
    ("trigger", "problem"): ("What helps right now, before anything else", r"\b(now|first|immediately|right away)\b"),
    ("trigger", "chance"): ("What it takes, and what waiting would cost", r"\b(cost|wait|until|chance)\w*\b"),
    ("trigger", "duty"): ("How it shows that the duty is met", r"\b(requir|meet|met|comply|duty)\w*\b"), ("trigger", "dream"): ("A first step that can be taken now", r"\b(first|start|begin)\w*\b"),
    ("price", 1): ("The cheapest way that still works, and what it costs", r"\b(cost|cheap|price|free)\w*\b|[$€£]"), ("price", 2): ("What it costs", r"\b(cost|price|free)\w*\b|[$€£]"),
    ("price", 4): ("How well it performs, in numbers", r"\d"), ("price", 5): ("How it compares with the best there is, in numbers", r"\d"),
    ("bound", "law"): ("The laws it falls under, and that it keeps to them", r"\b(law|legal|regulation|act)\w*\b"), ("bound", "standard"): ("The standards it has to meet", r"\b(standard|ISO|norm)\w*\b"),
    ("bound", "contract"): ("What the contract or license allows", r"\b(contract|licen[sc]e|terms)\w*\b"), ("bound", "ethics"): ("What needs ethics approval before it starts", r"\b(ethic|approv)\w*\b"),
    ("bound", "privacy"): ("Which personal data it uses, and why it may", r"\b(personal|data|privacy|consent)\w*\b"), ("bound", "faith"): ("Respect for the customs and beliefs it touches", r"\b(custom|belief|faith|tradition)\w*\b"),
    ("bound", "policy"): ("That it keeps to the rules of the organization", r"\b(policy|rule)\w*\b"),
    ("private", "inside"): ("Who may see it, written on it", r"\b(confidential|private|only for|not to be shared)\b"), ("private", "closed"): ("Nothing in it that asks for it to be sent out", r"\b(local|this computer|offline)\b"),
    ("review", "event"): ("What change means that it has to be looked at again", r"\b(review|again|if .* change)\w*\b"), ("review", "month"): ("A look back every month", r"\bmonth"), ("review", "year"): ("A look back every year", r"\b(year|annual)"),
    ("grasp", "why"): ("How it works first, then the terms", r"\b(because|works|so that)\b"), ("grasp", "example"): ("An example before the rule", r"\b(for example|for instance|imagine|say)\b"),
    ("grasp", "whole"): ("The big picture before the parts", r"\b(overall|in short|the whole|altogether)\b"), ("grasp", "steps"): ("One step at a time, in order", r"\b(first|step|then|next)\b"),
    ("tone", "direct"): ("Short sentences that come to the point", ""), ("tone", "warm"): ("A warm and patient tone", r"\b(you|your|please|thank)\b"), ("tone", "formal"): ("A formal tone, without short forms", ""),
    ("words", "plain"): ("Everyday words for you", ""), ("words", "mine"): ("Explained in the terms of your own field", ""), ("words", "exact"): ("The exact technical terms", ""),
    ("present", "reader"): ("Headings and picture descriptions that a screen reader can read", r"^#|alt="), ("present", "large"): ("Large text", ""), ("present", "contrast"): ("High contrast", ""),
    ("present", "captions"): ("Text for everything that is only heard", r"\b(caption|transcript)\w*\b"), ("present", "short"): ("Short pieces, each with one thing in it", ""), ("present", "motion"): ("Nothing that moves by itself", ""),
    **{("fragile", k): (f"What protects {v} in it", rf"\b({s})\w*\b") for k, v, s in (("children", "children", "child|kid|parent"), ("patients", "sick or injured people", "patient|sick|injur"),
        ("older", "older people", "older|elderly|age"), ("disabled", "people with disabilities", "disab|access"), ("workers", "the people doing the work", "worker|staff|safe"),
        ("consent", "people who cannot agree for themselves", "consent|guardian|behalf"), ("bystanders", "people nearby", "nearby|neighbo|bystand|others"), ("animals", "animals", "animal"), ("habitat", "protected land and species", "protect|species|habitat"))},
}
# Settings in the user's own words: what the result has to do with them. "not" marks what it must stay away from.
SPEAK = dict(options="Weighs this option", wrong="Answers what goes wrong", now="Holds itself against how it is now", threat="Shows how this is kept from happening", learner="Starts from the people who learn it",
             against="Says what finding would show it wrong", sides="Gives every side its say", about="Fits what it refers to", asker="Fits the role you ask in", change="Leads to what should be different in a year",
             where="Fits the place it is for", safe="Does this when it is unsure", money="Stays within what it may cost", means="Works with what you have", judge="Goes past the person who judges it",
             standards="Meets the standards of your work", ambitions="Fits what you are working towards", equipment="Uses what you can call on", reject="not", tried="not")


def _values(value):
    return value if isinstance(value, list) else [value]


def leanings(picture):
    """What the answers make likelier, as setting -> {value: share}, and by how much they change the weight of parts."""
    raised, factors, answers = {}, {}, picture.answers()
    for (id, option), lean in LEAN.items():
        if id in answers and any(v == option and type(v) is type(option) for v in _values(answers[id])):
            for k, x in lean.items():
                if k == "factors":
                    for part, f in x.items():
                        factors[part] = factors.get(part, 1.0) * f
                else:
                    raised.setdefault(k, {})[x[0]] = max(x[1], raised.get(k, {}).get(x[0], 0))
    return raised, factors


def terms(picture, fit=1.0):
    """What the answers demand of the result: setting, part, and either a sign or a line to hold a draft against.
    How to speak to the user is left out when the result goes to somebody else, and habits of work where they do not belong."""
    out, to = [], picture.value("receiver")
    own = to is None or isinstance(to, str) and to.lower() in ("me", "us", "myself")
    for id, e in picture.held().items():
        if id not in BY_ID or e.value in (None, UNSURE) or id in MINE and not own or id in AT_WORK and e.how == PERMANENT and fit < FAR:
            continue
        for v in _values(e.value):
            if (id, v if isinstance(v, (str, int)) else "") in DEMAND:
                part, sign = DEMAND[id, v]
                out.append(dict(setting=id, part=part, sign=sign, line="", avoid=False, applies=e.applies))
            elif id in SPEAK:
                line = v.get("text") or v.get("other") if isinstance(v, dict) else v
                if isinstance(line, str) and line.strip():
                    avoid = SPEAK[id] == "not"
                    out.append(dict(setting=id, part=f"Stays away from this: {line}" if avoid else f"{SPEAK[id]}: {line}", sign="", line=line, avoid=avoid, applies=e.applies))
    return out


def picture_text(picture):
    """What the answers say about the matter itself, for finding the sides of reality it touches."""
    out = []
    for id in ("about", "field", "setting", "touches", "wrong", "now", "change", "where", "learner"):
        v = picture.value(id)
        for x in _values(v) if v is not None else ():
            label = dict(BY_ID[id].options).get(x, x) if isinstance(x, str) and BY_ID[id].kind in ("choice", "many") else x
            if isinstance(label, str) and x != "anywhere":
                out.append(label)
    return out
