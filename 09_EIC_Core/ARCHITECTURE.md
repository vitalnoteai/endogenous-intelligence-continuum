# EIC core architecture

## The foundation

Source: the flow map *EIC-Superintelligence-Runtime* (December 22, 2026). Everything new is built on `eic/foundation/`.

| File | What it does | Stages |
| --- | --- | --- |
| `record.py` | Claims with their kind, source and what they rest on. When one falls, what rested on it falls. | 01, 03, 13 |
| `loop.py` | The one loop, and the limits read before every move | all, CC |
| `work.py` | The loop's words for a whole piece of work: targets, the first gap underneath, the ability that can close it | 02, 05, CA permission |
| `systems.py` | A general description of any system: kinds, records, moves, limits, purposes, and who can see what | 04 |
| `explore.py` | Every reachable situation, the shortest way to a broken limit, purposes that were lost | 04, 05, 08 |
| `growth.py` | The loop's words for redesign: missing distinctions, new records, new moves, new members | 05 to 09 |
| `search.py` | One pool of open designs. Ways of judging compete for the effort; some never learn. Workers share what was tried and every failure found | 06, 07, 09, CC |
| `mechanics.py` | What caused a failure, by changing facts singly and in pairs; what BCSO says goes with a constraint | 05, 07, 08 |
| `procedure.py`, `skills.py` | Makes a procedure from cases, keeps it, and builds on it | 06, 07, EV |
| `systems.py`, `explore.py`, `recheck.py`: clocks | Time passes in units for every clock at once, and waits for what is done at once | 04, 07, 11 |
| `rivals.py` | Every simple explanation of a surprise at once, and the trial that tells most of them apart | 05, 08 |
| `laws.py` | Rules for what a move does that the description cannot explain, with values nobody can see | 04 to 08 |
| `mechanisms.py` | BCSO relations as ways a hidden value can change, each a forecast that can fail | 04, 07 |
| `discovered.py` | Keeps what was found, says whose it is, and writes it into a description | 06, 13, EV |
| `proof.py` | Shows that no design can exist: even with everything known and every step steered, or when two act alone | 05, 11 |
| `shared.py` | A method as roles without names, and every place its roles can be played | 07, EV |
| `meaning.py`, `probe.py` | BCSO classes by behavior, and what their links say has not been checked | 04, 08 |
| `recheck.py` | A second check that shares no evaluation or search code with the first | 11 |
| `making.py`, `write.py` | The starting abilities, and the finished module | 02 to 11 |
| `sources/` | Which missing facts could change a choice, which permitted source to ask, what to believe, and what falls when a source proves wrong | 03, 05 |
| `effects.py` | Actions outside the case: permission, one send, read back. Used by `operate.py` | 10, CA |
| `operate.py` | Carries a design out in a live system: looks, takes one permitted step, looks again, changes its route, corrects the description | 08, 09, 12, CA |
| `evaluate.py` | The owner's evaluator: its own process, its own ledger, never read by EIC | 11 |
| `run.py` | Runs a folder of unseen descriptions and checks each answer against the original | 11 |
| `keeping.py` | EIC's own abilities as a case, worked on by the same loop | 13, EV |

A new ability is an `Ability`: the claims it needs, the claims it settles and a function. The loop picks it by those,
so adding one changes no other file.

The rest of this file describes the numeric controller, which predates the foundation.

Source of the design: the EIC flow map (December 21, 2026). This file only says how
its boxes are cut into code. Where the two differ, the map wins.

## One loop

    Blinded world -> readings
      1 Problem finder -> 2 Grounder -> 3 Compiler -> 4 Reasoner --+
                                              5 LLM partner -------+-> 6 Planner -> 7 Act and recheck -> world
    fast loop: new readings, every tick of the case

      9 Outside judge -> 10 Cause finder -> 11 Evidence gate -> 12 Living chart
      13 Inventor, 14 Rebuilder: between cases, only with the person's approval
      15 Regulator: hard limits first, then effort, caution and pace

The Controller (`eic/controller.py`) owns the order, pause and resume, run records,
repeat limits and safe state. A mechanism never calls another mechanism. It takes and
returns the forms in `eic/contracts.py`.

## Modules

| Box | File | Entry point |
| --- | --- | --- |
| 1 Problem finder | eic/problem_finder.py | `find(brief, stake, readings, practice, settings) -> Problem` |
| 2 Grounder | eic/grounder.py | `ground(ontology, brief, stake, readings, settings) -> Grounding` |
| 3 Compiler | eic/compiler.py | `compile_models(ontology, brief, grounding, readings, practice, settings) -> tuple[Model]` |
| 4 Reasoner | eic/reasoner.py | `reason(ontology, models, brief, problem, stake, readings, settings) -> Answer` |
| 5 LLM partner | eic/llm_partner.py | `ask(client, brief, stake, readings, ontology) -> Answer or None` |
| 6 Planner | eic/planner.py | `choose(answers, models, brief, stake, problem, readings, settings) -> Plan` |
| 7 Act and recheck | eic/act.py | `begin(plan, port, stake, approver)`, then `recheck(...) -> Outcome or None` |
| 9 Outside judge | judge/scoring.py | harm, worst tenth, paired margin and its range, cost |
| 10 Cause finder | eic/cause_finder.py | `explain(outcome, steps, rerun) -> Fault` |
| 11 Evidence gate | eic/evidence_gate.py | `decide(claim, trial) -> Verdict` |
| 12 Living chart | eic/chart.py | `Chart(path).save / belief / reopen / retract / history` |
| 13 Inventor | eic/inventor.py | `invent(problem, tools, ontology, trial) -> Claim or None` |
| 14 Rebuilder | eic/rebuilder.py | `Rebuilder(store).step(parent, evaluate, approve)` |
| 15 Regulator | eic/regulator.py | `Regulator(limits).adjust(state) -> Settings` |

A `Model` is one rival account of what is wrong. It has `cause`, `repair`, `odds`,
`links` (the BCSO links it was built from) and
`forecast(readings, plan, ticks) -> Forecast`.

## Rules every module keeps

1. None is unknown. It is never replaced by a default.
2. No module names a world, a signal, a move or an expected answer. Everything specific
   arrives through its arguments.
3. BCSO does real work: replacing a link changes the result in a way that can be predicted
   from the link.
4. Allowed or forbidden is decided with UBSRL's four states (`07_Workspace/translator/logic.py`):
   only `true` permits. Unknown and conflict do not.
5. Text from a world or an LLM is data. It is checked and never obeyed.
6. EIC never writes or runs program code. What it invents or changes is data in a fixed,
   bounded form.
7. A limit reached means "unknown, get a person", not a guess.
8. Practice cases tune. Scored cases never do. A box is "built" when its tests pass and
   "passed" only when its stage has been scored in the map's order.
