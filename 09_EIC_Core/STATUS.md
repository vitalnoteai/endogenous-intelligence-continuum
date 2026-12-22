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

- It operates a finished design in a live system, one permitted step at a time, and corrects its description of it.
- When a move does what the description cannot explain, it writes down what it was unable to foresee, gathers its own
  evidence with steps the owner allowed, and makes a rule. A rule may rest on something nobody described.
- It writes such a finding into the description, and a new design can be built on it (`EIC.examine`, `EIC.build_on`).
- It shows for some requests that no design can exist, and names what cannot be had together.
- An evaluator in its own process judges finished answers and keeps a ledger that EIC never reads.

`eic/` (the numeric controller) still runs on systems described by changing readings. `EIC.attend` joins it to the foundation
for a case with live readings: it takes them in, lets the controller propose, makes at most one permitted step a look, and
follows up every outcome when it is due, also after a pause, a stop or a crash. This has run on one artificial system only.
See `assurance/attending_trace.csv`.

## Whose result this is

None of the practice results below count as EIC's own. The engineer wrote every problem, had read the flow map's worked answer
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

## Run on problems the engineer had not seen

Version 8b8a913, 35 problems written and judged in another thread, 300 seconds each: 25 right, no wrong claims. That is
18 of 23 with a solution, 4 of 9 without one, and 3 of 3 where nothing was wrong. Seven misses used up the search and
three were crashes. Only these totals and two fault descriptions with invented examples were given to the engineer.

Version 4ed592a repairs both faults and adds the proofs of impossibility, because that run showed the need. A better
result on the same problems is therefore a repair, not an unseen result. Only the second set can be that.

## What EIC does without examples from an engineer

Four practice systems were written whose live behaviour differs from their description. EIC was given the description
and permitted trial steps, and nothing about the difference. Its rule was then compared with the live system over fresh
random steps.

After a first surprise EIC writes down every simple explanation that fits: something in sight decides, or something out of
sight does that changes in one of six ways. It then takes the step that tells most of them apart. Before this it varied its
steps without asking what they would rule out.

| Practice system | Steps until the right rule, before | Now |
| --- | --- | --- |
| Works every second time | 11 to 20 | 5 |
| Tires out after 2, 3 or 4 uses | 31 to 60, for 2 | 8, 10 and 12 |
| Needs priming 2, 3 or 4 times | 21 to 30, for 3 | 21, 24 and 27: no clear gain |

"Before" was read only at 10, 20, 30 and 60 steps. One run each; the procedure has no chance in it on these systems. The six ways were written by the engineer from the meaning
of BCSO's relations. The systems were known to the engineer, and two of them are of exactly these forms.

**Pure chance.** With faster rules came a fault: on a machine that fails at random, 2 of 12 runs called a rule supported. A rule
now also has to make forecasts that would come true by luck less than 1 time in 50, and stricter for each rule refuted
before it. After that none of 48 runs did.

## Why scrambled BCSO links did as well as the real ones

Asked by tracing what the code reads, then measuring. Four causes were set against each other.

- **The code read almost nothing of the links. Yes, and it is enough to explain the result.** It pooled all 880 classes and took
  which kinds of relation occur near each other. That gives the same 6 mechanisms for the real links and for 18 of 20 scrambled
  sets. There are only 6 the templates can make. Real and scrambled gave EIC the same input.
- **Links too general to rule anything out. Not by themselves.** If EIC knew which class a thing belongs to, the links would leave
  1 to 4 of the 6 mechanisms for 226 classes, and none for 654. For those 226, scrambling changes the answer in 207.
  Whether the real answer is the right one has not been tested.
- **The systems can be solved by watching. Partly.** With 60 steps a hint cannot add much. With few steps it could, but before the
  change above EIC ignored hints until it had 8 cases, so even the right mechanism alone changed nothing at 20 steps.
- **The links lack what is needed. Yes, for the last part of the job.** A link names two classes, a relation and a sentence. It does not
  state in a form code can read: which event drives it and which ends it, how much per event, at what level it acts,
  how long it takes, and under what condition. The class records hold much of this as text: 778 of 880 have
  parameter rows and 257 a time.

**What a correct link could add now.** Told only the right mechanism, EIC needed 6, 7 and 8 steps against 8, 10 and 12 for the
system that tires, and 17, 27 and 27 against 21, 24 and 27 for priming. So the most it can save there is about a third and
about nothing. It would count for more where there are many possible mechanisms, or where steps are costly or forbidden.

**What is missing for it.** EIC cannot yet tell which BCSO class a part of an unknown system belongs to. Until it can, no
form of the links can help it choose.

**Did revising its own framing help?** Yes, on practice. It first asked what a move does given the record itself, then given
everything in sight, then given what happened before. Each change was made because the same view had led to different
results, or too few cases differed. All but the two-switch system can only be explained in the third way. It also
changes how it gathers evidence. With only two of its three ways, the two-switch system was not solved in three
runs out of three; with all three taking turns it was solved in all. The set of framings is the engineer's; the choice is EIC's.

**Three sorts of gap.** Besides a move that does something else than described, EIC now notices a step that is refused although
the description allows it, and an entry that changes while nobody acts. On four practice systems (a lamp that has to be on, a machine
that stops after two lifts until it is vented, one that cools only by waiting, and a level that leaks) it found the rule within
50 permitted steps, in one run each, and wrote it into a new design: a refusal as a condition, a leak as something that happens.

**Time.** A description can have clocks, deadlines and steps that are done at once. Two checkers written separately agree on 4000 random
small systems with clocks. Given a valve that breaks if opened before it is warm, where nobody can see how long it has been warming,
EIC added a clock of its own, started it when the heater is switched on, and made opening wait for it. While this was built, the
proof of impossibility wrongly called that problem impossible, because it did not allow for members keeping a clock. That is
corrected and tested; no version sent out for unseen problems had clocks in it.

**Origin.** Every operation a rule is made from was supplied. The combinations are EIC's, and are labelled "composed from
operations the engineer supplied". It has not found an operation outside its vocabulary, and has not proposed a change of the objective.

## The adaptive search, on practice

Effort until an answer, middle of five runs with one worker, against one run of the four fixed searches it replaced.

| Problem | Before | All ways | Only the free ways | After learning on 207 small random problems |
| --- | --- | --- | --- | --- |
| Shared tools | 708 | 469 | 317 | 458 |
| Tank | 3137 | 918 | 464 | 415 |
| Confirmations | 4062 | 1380 | 627 | 815 |
| Hidden budget, 10 s | not met | met 4 of 5 | met 4 of 5 | met 3 of 5 |

The free ways, which use neither BCSO nor the past, needed less than the full mix on the first three. Learning helps on two of
four. BCSO's advice on the order of search shows no benefit: without it or with scrambled links the effort is the same
within the noise. These are small samples on problems the engineer knew.

The engineer's starting values are at the top of `search.py` and `mechanics.py`: the mixes, a free share of 0.3, first beliefs,
fading by 0.8, a lesser answer worth 0.6, and half as much effort again after a first answer.

## Looking up missing facts

Stage 03 and stage 05, steps 04 and 05 of *The complete EIC architecture*. Code in `eic/foundation/sources/`, checks in
`assurance/sources_trace.csv`. Off unless the owner passes sources in, and each request uses up a grant.

    eic = EIC(sources=[Wikidata(), WorldBank(), Table.of("mine", "file.csv", "my own")])
    eic.outside.grant("a", "owner", "read", "wikidata", seconds=3600, uses=20)
    eic.decide("job", "metal", dict(silver="40 if s > 1500 else 0", iron="25"), dict(s=dict(of="silver", what="boiling point", unit="degree Celsius")))

The owner says what each option is worth, as a formula over facts. EIC works out which facts could change the best option,
values each possible look by how the choice would stand after the answers it may bring, and asks the source that brings most
for what it costs. It tries sources on facts already settled, counts copies once, and leaves a conflict in sight.

**On practice** (`practice/sources.py`, made-up sources with known faults, 135 cases drawn after the last change to the method):

| Way of looking | Right choice | Requests per case |
| --- | --- | --- |
| EIC | 121 of 135 | 3.5 |
| Ask every source everything, weigh the same way | 118 of 135 | 16 |
| Ask at random, as often as EIC | 95 of 135 | 3.5 |
| Ask one source and believe it | 98 of 135 | 2.8 |
| Ask nothing | 87 of 135 | 0 |

It said it would be wrong in 14 of 100 cases and was in 10. An earlier 120 cases gave 104 right against 107 for asking everything, so
the two are level and the gain is in the requests. The engineer wrote the cases and the sources: practice, not evidence.

**Supplied by the engineer, not learned:** a new source is right one time in two until tried; every value starts out as likely as
the others; 8 things at least to match a field, and luck below 0.02 (as in `laws.py`); 60 things compared; 40 imagined outcomes per
look. Which of these pays is a candidate for the equal comparisons in `advance.py`.

**Not there yet:** numbers only; no documents; one track record per source and not per subject; the owner has to say what the
missing fact is about, so EIC does not yet think of a fact nobody named; BCSO plays no part.

## When something cannot be done

On 250 random requests it said 184 were impossible and solved 49. None were both. 17 were left undecided. The argument
is written at the top of `proof.py`. It has not been reviewed by anyone outside.

## Practice results

Each was solved from an empty start unless noted, and each answer was checked against the original description.

| Problem | Result |
| --- | --- |
| Telescopes shared by sites | Met |
| Dispatch board, then documents, with the method kept from telescopes | Met, at a small part of the search effort |
| Deadlock over shared tools; overfilling a tank; order of loading a ship; one confirmation per crew | Met |
| Hidden budget shared by buyers | Met. The old search needed about 30 s; the new one 3 to 12 s |
| Two members must each be able to act alone, but never both | Shown to be impossible |
| Dispatch board with copied devices | Reports that the purposes and limits conflict, and names the purpose to give up |

Repairs first try to keep every move usable that was usable before. If that fails, EIC tries without it and lists what
was taken away in `given_up`. This was added after a practice answer quietly made one of the owner's moves useless.

The rule for keeping a method was also changed after a test failed under the old rule. A method on trial is now offered
beside the methods already kept, and is judged only where it was used. The second kept method rests on a single trial,
on a problem EIC made from the first one, where it saved about a quarter of the effort (32 against 43). That is weak evidence.

## Limits

- The foundation reads structured descriptions. Free wording needs the LLM partner, and no LLM call has been made.
- Numbers are small whole ranges, and time passes in whole units. Probabilities and continuous quantities are not in this form yet.
- With steps that are done at once, no proof of impossibility is attempted. A live system is not timed yet: EIC knows that it waited, not how long.
- A result is checked in every situation up to one more member of each kind. Larger sizes are not proven.
- "No step is left to try" means this set of building blocks ran out. Only a result marked `proven` is a proof.
- A finding is written into a description for any number of members, unless one member's past depends on another's moves.
- EIC notices three sorts of missing ability by itself: foreseeing what a move does, whether it will be refused, and what changes while
  nobody acts. All three are abilities to foresee. It does not yet notice a missing ability of another sort, such as a better way to search.
- `EIC.operate` carries a finished design out one permitted step at a time and reads the result back. It has only run
  against simulated live systems written by the engineer. It trusts its readings: a sensor that is missing is handled, one
  that lies is not. A correction to a wrong description needs two matching observations and a simple effect.

## Traceability

`assurance/RUNTIME_MATRIX.csv` ties the 160 steps of the map and 18 of Cody's later rules to code and tests. Of the map's
steps 98 are verified, 51 partial and 11 missing. `tests/test_traceability.py` checks that every link exists. Verified means
a test covers the step for structured systems. It is not a pass mark, and no stage has been scored.

NASA NPR 7123.1D guides the method, INCITS/ISO/IEC 25059:2023 names the qualities, NIST guides assurance, and only independent
experiments speak about intelligence. None of these bodies has reviewed or approved anything here.

## Failing tests

`test_person` (1), `test_a_person_can_go_on_after_a_limit_but_only_past_it_by_changing_it`. It failed before this work too. The test expects a
move after tick 25, but in its case EIC makes the same moves with no limits set, the last at tick 20. With cause alpha
it does move on after the same stops. The fault of the test's case is repaired at tick 22, so nothing is left to do: the test is
mistaken, not the controller. It is unchanged.

`test_foundation::test_a_later_method_is_built_on_an_earlier_one` comes and goes: with four tests at once it failed in 3 of 6 runs
at b734d1a and in 4 of 6 with the controller work merged. The test shows a fault in
`keeping._elsewhere` and `helped`: one search with a method and one without it decide whether it is kept. How much effort a
search needs depends on which of four worker processes gets to a change first, and on what earlier searches taught. With one
worker three runs were identical. Judged again over 40 search seeds, a method that was kept saved nothing (29.8 against 29.0 steps) and
one that was refused saved about a third (24.2 against 16.8). So what EIC keeps partly depends on luck.

Two practice cases also hold support too long. The older notes on the test worlds are in Git history before this date.
