# Describing a system to EIC

A description is plain data (JSON or a Python dict). `systems.load(description)` reads it, or raises `Unfit` and says
what is wrong. EIC then changes the system until every limit holds and every purpose is possible, or reports that it
found no way. There is no field for a solution. Do not put hints in names: EIC ignores them, but a reader may not.

| Field | Meaning |
| --- | --- |
| `name` | Any text |
| `kinds` | `{kind: how many}`. Use small numbers, usually 2. EIC also checks one more of each kind. |
| `stores` | The records that make up the state |
| `moves` | What can happen |
| `exact` | Optional list of kinds of which there are never more than stated. EIC does not check more of these. |
| `keep` | Optional list of moves that must not become useless. Without it EIC tries to keep them all, and says if it could not. |
| `limits` | What must hold in every situation that can arise |
| `purposes` | What must stay possible |

**A store** has `name`, `index` (a list of kinds), `value`, `held` and an optional `start`.

- `value` is a kind (the entry is a member of that kind, or `None`), `"bool"`, or a range of whole numbers such as `"0..5"`.
- `held` is the position in `index` of the member that keeps the entry and is the only one who sees it; `"fixed"`, known to
  all and never changed; or `"nobody"`, out in the world, changed by moves and seen by no one.
- `start` is `"empty"` (no member, false or 0), `"all"` (true), `"first"` (member 0), a number for a range, or `"at:1"`
  (true where index position 1 is member 0).

- `runs`, for a range only, makes the entry a clock: `"up"` or `"down"`. All clocks move by one together each time a unit
  of time passes, and stop at their end. A move may set a clock, and conditions may read it, like any number.

**A move** has `name`, `params` (`{name: kind}`), `by`, `needs`, `sets`, and optionally `copies`, `open`, `sure` and `urgent`.

- `by` lists the params that act together. An empty `by` is something that just happens. It can break a limit, but no
  purpose may rely on it unless the move says `sure: true` (time passing, a queue draining). Members of one kind who act
  together are always different members.
- `needs` is a list of conditions. `sets` is `{entry: new value}`, all taking effect at once from the old values.
- A move may read and change only what its actors hold. It may also change `"nobody"` stores without reading them,
  except that an entry may be changed from its own old value (`"level[t]": "level[t] - 1"`). What
  just happens (`by` empty) may read and change anything that is not fixed.
- A move that would take a number out of its range cannot be made.
- `copies: [a, b]` replaces everything member `b` holds with what member `a` holds. `open: false` means EIC may not add
  conditions to the move.

- `urgent: true` means the move is made as soon as it can be: time does not pass while it can still be made. A deadline can
  only be kept by such moves. Moves that could follow each other at once for ever are reported as breaking "time goes on".
- `prompt`, a list of kinds beside `exact`, says whose members do at once what a move added by EIC asks of them.

**A limit** has `name`, `params` and `holds`, a condition for every way of filling the params.

**A purpose** has `name`, `each`, `some`, `reach` and optionally `alone` and `always`. For every filling of `each` there
must be a filling of `some` for which `reach` can come about from the start. With `alone: [params]`, only moves whose
actors are all among those members count. With `always: true`, it must stay possible from every situation that can
arise, by moves with actors or sure ones.

**Conditions** use entries such as `stock[a,b]`, param names, `None`, `True`, `False`, whole numbers, `+`, `-`, `==`, `!=`,
`<`, `<=`, `>`, `>=`, `and`, `or`, `not`. An index is always a param name. Nothing else is accepted.

Keep the number of reachable situations under about 20,000 at one more member of each kind.

Examples are in `tests/test_foundation.py`. To run one:

```python
from eic.foundation import EIC
eic = EIC()
eic.ask("case 1", description)
result = eic.pursue("case 1", effort=2_000_000, seconds=300)   # met, why, answer, question
```

To find out what a description leaves out, connect the live system, allow the steps, and let EIC try them:

```python
eic.outside.ports["move"] = live                              # send(key, target, body), look(key, target), state(), wait()
eic.outside.grant("g1", "owner", "move", "lift", 3600, 50)    # one grant for each move: an id of its own, seconds, uses
found = eic.examine("case 1", live, trials=60)                # abilities, reframed, missing
eic.build_on("case 1", "case 2", limits=[...], purposes=[...])   # a new design on what was found
```

When a result has `question["proven"]`, no design can exist, and `limits` and `purposes` name what cannot be had together.

To run a folder of descriptions, one JSON file each, and check every answer against its description:

```
python -m eic.foundation.run problems/ results.json --seconds 300
```
