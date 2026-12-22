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

None of the results below count as EIC's own. The engineer wrote every problem, had read the flow map's worked answer
(page 5) before writing the building blocks, and changed the code after seeing results on these same problems.

Three building blocks were too close to the answer and are gone: a record that starts true for one holder, a new move by
two members of the same kind, and a complete central lock. These more general ones took their place:

| Building block now | How close it still is |
| --- | --- |
| A record for one or two kinds, held by any kind, a new one included, starting empty, full, or true at any one position | "One position" contains the old one-holder start as one choice among several |
| A new move by the holder alone, or with one more member of any kind | Contains the handoff's shape as one choice among several |
| A record added together with a condition, and optionally one change to it | A lock can be put together from this. It is no longer supplied whole |
| One more member takes part in a move | General |
| A comparison with a whole number | General. Added because of the hidden budget problem |

Still the engineer's: the relations used to describe a new part to BCSO were chosen after looking at Permission gate and
Handoff, and the two risks that are tried (a half-finished handoff and copying) were written by hand.

What the search does is choose, join and order the blocks and find missing conditions from its own failures.

## Practice results

Each was solved from an empty start unless noted, and each answer was checked against the original description.

| Problem | Result |
| --- | --- |
| Telescopes shared by sites | Met |
| Dispatch board, then documents, with the method kept from telescopes | Met, at a small part of the search effort |
| Deadlock over shared tools; overfilling a tank; order of loading a ship; one confirmation per crew | Met |
| Hidden budget shared by buyers | Met in about 30 s with 300 s allowed. Not met with 60 s allowed, because time is divided between stages |
| Two members must each be able to act alone, but never both | Shown to be impossible |
| Dispatch board with copied devices | Reports that the purposes and limits conflict, and names the purpose to give up |

Repairs first try to keep every move usable that was usable before. If that fails, EIC tries without it and lists what
was taken away in `given_up`. This was added after a practice answer quietly made one of the owner's moves useless.

The rule for keeping a method was also changed after a test failed under the old rule. A method on trial is now offered
beside the methods already kept, and is judged only where it was used. The second kept method rests on a single trial,
on a problem EIC made from the first one, where it saved about a quarter of the effort (32 against 43). That is weak evidence.

## Limits

- The foundation reads structured descriptions. Free wording needs the LLM partner, and no LLM call has been made.
- Numbers are small whole ranges. Clocks, probabilities and continuous quantities are not in this form yet.
- A result is checked in every situation up to one more member of each kind. Larger sizes are not proven.
- "No step is left to try" means this set of building blocks ran out. Only a result marked `proven` is a proof, and that covers one kind of conflict: things that must each be possible alone and may never both happen.
- `EIC.operate` carries a finished design out one permitted step at a time and reads the result back. It has only run
  against simulated live systems written by the engineer. It trusts its readings: a sensor that is missing is handled, one
  that lies is not. A correction to a wrong description needs two matching observations and a simple effect.

## Failing tests

`test_person` (2), `test_loop` (1) and `test_exam` (1) in the numeric controller. Two practice cases also hold support
too long. The older notes on the test worlds are in Git history before this date.
