"""The outside evaluator: judges EIC and compares ways of running it. EIC never imports it and never sees what it finds.

    reading.py     its own reading of a description, from FORMAT.md, sharing no code with EIC
    judge.py       whether an answer, or a claim that nothing can work, is right
    families.py    problems of different structure, made here; some families are held out
    declare.py     the declaration made before any outcome is opened, and the sealed ledger
    arms.py        runs one attempt in a process, folder and user account of its own
    child.py       the only part that runs beside EIC; it knows the problem and nothing else
    stats.py       paired comparison at the level of families
    replay.py      runs with a method, without it and with it again
    compare.py     the command: declare, run, score
    planted.py     wrong answers planted on purpose, to test the judge

The problems and this code come from the same engineering team as EIC. A good result here is development evidence. It is
not evidence from outside.
"""
