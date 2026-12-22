"""Request intake: a person's words and files become one goal, traceable evidence and, when fully read, a description.

    desk = Desk(eic, {"ana": key})
    got = desk.receive(sealed(key, "ana", words, files), files)      # goal, questions, what was not used and why
    desk.pursue("ana", got["case"])                                  # the foundation's own work, once nothing is open

GRAMMAR.md says exactly which sentences, tables and files can be read. There is no language model here.
"""
from .desk import Desk, Instruction, NotAllowed, sealed
from .files import File
from .form import Evidence, Goal, Question

__all__ = ["Desk", "Evidence", "File", "Goal", "Instruction", "NotAllowed", "Question", "sealed"]
