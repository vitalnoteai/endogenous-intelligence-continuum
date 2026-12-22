# What BCSO gives EIC, each use by itself

Development evidence. All systems, labels and problems were made by EIC's engineer, so nothing here is outside evidence or EIC's own discovery.

## What was built

A part of an unknown system gets several candidate classes with odds, and the odds that no class fits (`eic/foundation/binding.py`).
Evidence is what the part does to the others. How much a link of BCSO counts was counted on 18 labelled systems, which were written and
saved before the matcher (`practice/labelled.py`). Links keep their relation, direction and target (`eic/foundation/forecasts.py`). Each
explanation of a surprise says what the next step will do, so results rule explanations out, and the classes whose links favoured those lose
odds. BCSO's forecasts start with even trust and lose it when they prove wrong. `eic/foundation/uses.py` switches the three uses separately.
The settings in force are the old ones; nothing changes until somebody switches.

## What was measured

| Use | Without BCSO | As it was | Through the parts | Real links against shuffled or scrambled ones |
|---|---|---|---|---|
| Naming a part, 38 named parts of 18 systems, each system left out in turn | not possible | not measured this way | right class first for 2, in the first five for 8 | no better: first 0 to 8, in the first five 1 to 10, over 5 shuffles |
| Mechanism proposals, rules found right in 18 live systems at 8, 15 and 30 steps | 3, 5, 6 | 3, 10, 13 | 3, 10, 13 | the same, also with the right classes filled in by hand (3, 9, 13) |
| Checks, 14 real risks among 22 on 38 finished designs | 0 found | 4 found with 5 tries | 10 found with 17 tries | the same or, for the old way, 0 to 4 |
| Search order, solved of 12 problems at equal effort | 6 | 6 | 6, for about half as much time again | shuffled targets 6; scrambled links 4, both misses in one family |

A risk is real when a limit breaks, or somebody can no longer reach a purpose, if it happens.
With 18 systems, only a large difference could have been shown. "No better" means that none was seen, not that there can be none.

## Reading it

In these systems EIC found more rules with mechanism proposals than without (13 against 6 at 30 steps). By the evaluator's own rule even that
is not shown yet, since 18 systems are too few (interval -0.27 to 0.57). What gain there is comes from the few forms the engineer wrote from the meanings of BCSO's
relations: used up, made good, held back. The forms are the same whichever classes the links join. So it is the relations that help and
not the 5,281 links.

Why the links do not help:

1. What can be seen of a part is its role: it uses something, or fills it. Dozens of classes share a role, and shuffling the targets
   keeps the roles. Nothing visible in a small system tells Consumption from another class that uses something up.
2. The links are about what is said between classes. With the right classes filled in by hand, BCSO states 8 of the 50 connections looked for, all
   of them about something used or refilled.
3. A surprise is about what a move does unseen, which often differs from what it does openly. The class of the open part says little of it.
4. The links hold no order, amount, duration or condition. Those are in the records as prose. A forecast for the next step needs them.

## What to do with it

- Try every risk (`checks={"by": "all"}`). It found all 14 real risks for 22 tries, and the present pick found 4. This is the one change recommended now.
- Keep the mechanism forms, and say that they come from the relations.
- Leave search order and the parts-based forecasts off by default. They cost time and have shown no gain.
- Give the records fields that code can read. `proposals/bcso_fields.csv` shows it for six classes, and the BCSO files have not been touched.
  Conditions such as "ends by itself" and "reversed by stopping" are what separates a refractory state from something used up, and EIC could test them.
  Amounts and durations hold for the case they were measured in, 200 ms for heart muscle, and must never be used as numbers for another system.

Run again: `python3 practice/calibrate_binding.py`, `python3 practice/live_systems.py out.json`, `python3 practice/risks.py out.json --each 8`, and
`evaluator/compare.py` with a setting for each use, `{"search": "off"}`. Traceability is in `assurance/bcso_trace.csv`.
