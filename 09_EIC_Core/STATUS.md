# Status, December 22, 2026

The design now follows Cody's flow map *EIC-Superintelligence-Runtime* (7 pages). The care pathway is the operating
loop of the whole system: current state, underlying problem, desired state, route. No mechanism has been scored.
Superintelligent performance remains unproven.

## What runs

`eic/foundation/` takes a structured description of a system and its purposes and works on it until the result is built,
checked by a second route, written as a Python module and run. In practice it does the following.

- It finds that a member who broke a limit could not have known, and makes the record that was missing.
- It works backwards from a lost purpose to a new move, then repairs what that move breaks.
- It places the new parts in BCSO by what they do. BCSO's links for those classes then raise things nobody checked.
- It separates the method from the answer, tries it elsewhere with and without it, and keeps it for this project only.
- It uses a kept method on another subject, and builds a further one on top of it.
- A new fact withdraws everything that rested on the old one. If the purposes and limits can no longer all be kept,
  it says which purpose stands in the way and what would work without it. The owner decides.

`eic/` (the numeric controller) still runs on systems described by changing readings. It is not joined to the foundation.

## Whose result this is

The dispatch board, telescope and document results are engineer-assisted. They do not count as EIC's own. The engineer
had read the flow map's worked answer (page 5) before writing the building blocks, and wrote all three problems.

| Building block | How close it already is to the answer |
| --- | --- |
| Add a condition to a move; set a record in a move | General |
| Add a record for one or two kinds, held by a member or agreed in advance | General, but the search looks for exactly this when a member could not have known |
| A record that starts true for one holder only | Half of exclusive ownership |
| A new move made by two members of the same kind together | The shape of a handoff. Its conditions and what the giver loses are searched for |
| A single keeper with a "not taken" record, its condition and its update, added in one step | A complete central lock, so the online check is the engineer's |

The BCSO relations used to describe a new part were chosen after looking at the links of Permission gate and Handoff.
The two risks that are tried, a half-finished handoff and copying, were written by the engineer. The map names copying.
What the search did was choose, join and order the blocks, find the missing conditions from its own failures, and match
the method's roles to another subject.

## Limits

- The foundation reads structured descriptions. Free wording needs the LLM partner, and no LLM call has been made.
- Systems have members, records and moves. Quantities, clocks and probabilities are not in this form yet.
- A result is checked in every situation up to one more member of each kind. Larger sizes are not proven.
- Two methods are known to have been kept so far, both from the same family of problems.
- One trial of each method is on a problem EIC made from the first one. That is weaker evidence than a stranger's problem.
- Actions outside the case are blocked without permission, and `effects.py` sends once
  and reads back. The only real outside so far is a folder of files, and `EIC.pursue` does not use it yet.

## Failing tests

`test_person` (2), `test_loop` (1) and `test_exam` (1) in the numeric controller. Two practice cases also hold support
too long. The older notes on the test worlds are in Git history before this date.
