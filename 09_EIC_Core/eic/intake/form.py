"""The forms intake works with: where words came from, what they were taken to mean, and what is still open.

None is unknown and stays unknown. Nothing here fills a gap.
"""
from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Part:
    """A stretch of a passage that came from one place, with what else it could say there."""
    start: int
    end: int
    at: dict
    sure: float = 1.0
    others: tuple = ()
    note: str = None


@dataclass(frozen=True)
class Passage:
    """One sentence or one row: its words, and the exact places they came from."""
    source: str                   # "request", or the name of a file
    text: str
    parts: tuple
    start: int = None             # where it begins in the request, when it was typed
    made_from_cells: bool = False
    quoted: bool = False          # it begins inside quotation marks, so these are somebody else's words

    @property
    def places(self):
        return [p.at for p in self.parts]

    @property
    def sure(self):
        return min((p.sure for p in self.parts), default=1.0)


@dataclass(frozen=True)
class Statement:
    """What a passage was taken to say. `args` is plain data; `strength` is hard, unclear, preferred or supposed."""
    form: str
    args: dict
    passage: Passage
    text: str                     # as read, which for an unsure passage may be one of several readings
    strength: str = "hard"

    @property
    def meaning(self):
        return repr((self.form, self.strength, sorted(self.args.items(), key=lambda x: x[0])))

    def span(self):
        p = self.passage
        return dict(source=p.source, text=p.text, at=p.places, **({} if p.start is None else dict(start=p.start, end=p.start + len(p.text))),
                    **({} if self.text == p.text else dict(read_as=self.text)))


@dataclass(frozen=True)
class Evidence:
    """One thing a source shows, with everything needed to go back and look."""
    id: str
    text: str
    source: str
    source_version: str
    locator: list
    observed_at: str
    valid_to: str
    rights: str
    extraction_method: str
    confidence: float
    parent_ids: list
    disputed_fields: list         # what is unsure, and what else it could be


@dataclass(frozen=True)
class Question:
    """Asked only because the readings on offer end in different work or different permission."""
    id: str
    about: str
    says: str
    options: list                 # what may be answered; empty when it is a number, a zone or words
    blocks: str                   # "answer", "permission" or "schedule"
    because: list                 # spans


@dataclass(frozen=True)
class Goal:
    """What the person asked for. Every field that is filled has spans under the same name in `sources`."""
    revision: int
    principal: str
    audience: list = None
    outcome: str = None
    deliverable: list = None
    hard_limits: list = None
    preferences: list = None      # in the order given, the first one first
    horizon: dict = None
    loss: str = None
    allowed_effects: list = None  # None: nothing was said, which permits nothing
    forbidden_effects: list = None
    acceptance: list = None
    suppositions: list = None     # what the person only supposes; never used as known
    sources: dict = field(default_factory=dict)

    def meaning(self):
        """What two requests must share to be the same request, however each was written down."""
        return {k: v for k, v in asdict(self).items() if k not in ("revision", "sources")}
