"""Necessary completion bounds shared by all service policies. No ordering or target costs."""


def bounded(step):
    def feasible(task, state, move):
        transition = step(task, state, move)
        if transition is None or task["kind"] == "tank":
            return transition
        (done, clock, _, energy, scrap, last), _ = transition
        pending = [j for j in task["jobs"] if j["id"] not in done]
        if not pending:
            return transition
        if task["kind"] == "track":
            gap = task["separation"]
            setup = len(pending) * gap
        else:
            gap = 0
            setup = len({j["batch"] for j in pending} - {last}) * task["setup"]
            if energy + setup + sum(j["energy"] for j in pending) > task["energy_cap"]:
                return None
            if scrap + sum(j["scrap"] for j in pending) > task["scrap_cap"]:
                return None
        if clock + setup + sum(j["duration"] for j in pending) > task["horizon"]:
            return None
        for release in {j["release"] for j in pending}:
            later = [j for j in pending if j["release"] >= release]
            if release + sum(j["duration"] for j in later) + gap*(len(later)-1) > task["horizon"]:
                return None
        return transition
    return feasible
