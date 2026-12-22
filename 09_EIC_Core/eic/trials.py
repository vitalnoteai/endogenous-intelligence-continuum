"""What the slow loop tests on: real replays of a case, and real known cases (boxes 10, 11 and 14).

  Replay        one case run again from one part's step, with that part's output replaced. Everything before that step
                is taken from the record, so only what follows is thought through again. Needs a world that gives the
                same case for the same seed; one that cannot is not replayed, and the Cause finder says so.
  answer_error  the Evidence gate's trial for lessons, links, classes and tools: how much odds EIC's own answer puts
                on anything but the true cause, with the claim and without it, on fresh known cases
  settings_run  the Rebuilder's `evaluate`: whole cases played with a version's settings, scored by harm

None of these may be given scored cases.
"""
from . import cases, compiler, grounder, instruments, problem_finder, reasoner
from .contracts import Settings


class _Enough(Exception):
    """The replayed action has been judged. The rest of the case does not matter."""


class Replay:
    def __init__(self, make_world, seed, build, stake, controller):
        """`make_world()` gives the same case again. `build(**options)` gives a controller with the same knowledge."""
        self.make_world, self.seed, self.build, self.stake = make_world, seed, build, stake
        self.past = {(s.tick, s.part): s.output for s in controller.steps}
        self.count = 0

    def __call__(self, tick, part, replacement):
        """The outcome of the first move from `tick` on, or None if it was never judged."""
        order = ("problem_finder", "grounder", "compiler", "instruments", "reasoner", "llm_partner", "planner")
        kept = {k: v for k, v in self.past.items() if k[1] in order and
                (k[0] < tick or k[0] == tick and order.index(k[1]) < order.index(part))}
        eic = self.build(past=kept, swap=lambda name, at, output: replacement if (name, at) == (part, tick) else output)
        found = []

        def step(port):
            eic(port)
            action = next((a for a in eic.actions if a.asked is not None and a.asked >= tick), None)
            if action and action.outcome:
                found.append(action.outcome)
                raise _Enough
        self.count += 1
        try:
            cases.run(self.make_world(), seed=self.seed, controller=step, stake=self.stake)
        except _Enough:
            pass
        return found[0] if found else None


def error(knowledge, episode, stake, after):
    """Odds EIC's own answer gives to anything but the truth, `after` ticks from the onset."""
    readings = tuple(r for r in episode.readings if r.tick <= episode.key["onset"] + after)
    if len(readings) <= after:
        return None
    settings, practice = knowledge.settings, knowledge.practice
    problem = problem_finder.find(episode.brief, stake, readings, practice, settings)
    grounding = grounder.ground(knowledge.ontology, episode.brief, stake, readings, settings, practice)
    models = compiler.compile_models(knowledge.ontology, episode.brief, grounding, readings, practice, settings)
    if knowledge.tools:
        models = instruments.weigh(knowledge.tools, models, grounding, readings)
    answer = reasoner.reason(knowledge.ontology, models, episode.brief, problem, stake, readings, settings)
    right = {episode.key["cause"], "none"} if episode.key.get("repaired_at") in range(readings[-1].tick + 1) else {episode.key["cause"]}
    return 1 - sum(h.odds for h in answer.rivals if h.cause in right)


def answer_error(loop, draw, stake, *, after=8):
    """The gate's trial. `draw(n, seed)` gives fresh known cases. `loop` says what EIC knows with and without a claim."""
    def trial(claim, n, seed):
        without, with_it = loop.knowledge(leave_out=claim), loop.knowledge(add=claim)
        return [(error(with_it, e, stake, after), error(without, e, stake, after)) for e in draw(n, seed)]
    return trial


def settings_run(play):
    """`play(settings, problem, seed)` runs one whole case and gives (harm, cost). Higher scores are better."""
    def evaluate(version, problems, seed):
        settings = Settings(**{k: v for k, v in version["values"].items() if k in ("effort", "caution", "pace")})
        done = [play(settings, p, seed) for p in problems]
        return [None if d is None else -(d[0] + d[1]) for d in done], 1e-9 + sum(d[1] for d in done if d)
    return evaluate
