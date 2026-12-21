# EIC core architecture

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
