"""What the hidden side of the labelled systems does, in the words of the cards. Written from the `truth` functions in labelled.py before the
cards of the labelled classes had been looked at. EIC never gets this.

system -> (the part it is about, {slot: the kind of thing that is so there})
"""
WAYS = {
    "hoist": ("lift", {"amount": "each", "ended by": "other"}),
    "stock": ("refill", {"condition": "before"}),
    "gate": ("act", {"amount": "each", "ended by": "other", "condition": "before"}),
    "line": ("serve", {"amount": "each", "ended by": "other"}),
    "shop": ("mend", {"amount": "each", "ended by": "other", "condition": "before"}),
    "shield": ("expose", {"amount": "each", "ended by": "never"}),
    "dose": ("give", {"amount": "each", "ended by": "other"}),
    "tank": ("put", {"condition": "before"}),
    "outbreak": ("clear", {"condition": "before"}),
    "stages": ("check", {"condition": "before"}),
    "leak": ("w", {"ended by": "itself"}),
    "skill": ("s", {"ended by": "other"}),
    "cells": ("grow", {"ended by": "other"}),
}
