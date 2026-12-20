"""Discover recurrent procedures from positional traces. Standalone stdlib worker.

The input contains integer event and response sequences, never names, scripts,
the application database, example sources, confirmation cases or an oracle.
"""
from collections import Counter, deque
import json
import sys


def evidence(samples):
    # Edges initially distinguish every observed history. For stochastic
    # traces keep the distribution, including incompatible observations.
    tree = [{}]
    for symbols, answers in samples:
        state = 0
        for symbol, answer in zip(symbols, answers, strict=True):
            if symbol not in tree[state]:
                tree[state][symbol] = (len(tree), Counter())
                tree.append({})
            state, votes = tree[state][symbol]
            votes[answer] += 1
    return tree


def majority(counts):
    return min(counts, key=lambda label: (-counts[label], label))


def merge(table, left, right):
    """Fold two histories together, also unifying all forced successors.

    A conflicting output on a shared continuation refutes the proposed fold.
    Successful folds can introduce cycles of arbitrary learned topology.
    """
    changes, redirects = {}, {}
    pairs = [(left, right)]

    def rep(node):
        while node in redirects:
            node = redirects[node]
        return node

    while pairs:
        a, b = map(rep, pairs.pop())
        if a == b:
            continue
        a, b = sorted((a, b))
        redirects[b] = a
        edges = changes.setdefault(a, dict(table[a]))
        for key, (target, votes) in changes.get(b, table[b]).items():
            if key in edges:
                old_target, old_votes = edges[key]
                if majority(old_votes) != majority(votes):
                    return None
                pairs.append((old_target, target))
                edges[key] = (old_target, old_votes + votes)
            else:
                edges[key] = (target, votes)
    return {node: {k: (rep(dest), v) for k, (dest, v) in changes.get(node, links).items()}
            for node, links in table.items() if node not in redirects}


def induce(samples, budget):
    raw = evidence(samples)
    if len(raw) > 1024:
        raise ValueError("Too many distinct prefixes")
    start = {i: state for i, state in enumerate(raw)}
    conflicts = sum(sum(v.values()) - max(v.values()) for st in raw for _, v in st.values())
    experiments = []
    # Alternative merge orders can yield different recursions. Prefer small,
    # complete procedures using development traces alone.
    for mode in ("breadth", "support", "tail"):
        graph = start
        tried, rejected = 0, 0
        while len(graph) > 1 and tried < budget:
            nodes = sorted(graph)
            if mode == "support":
                nodes.sort(key=lambda n: -sum(sum(v.values()) for _, v in graph[n].values()))
            elif mode == "tail":
                nodes.reverse()
            success = False
            for i, right in enumerate(nodes):
                for left in nodes[:i]:
                    tried += 1
                    candidate = merge(graph, left, right)
                    if candidate is not None:
                        graph = candidate
                        success = True
                        break
                    rejected += 1
                    if tried >= budget:
                        break
                if success or tried >= budget:
                    break
            if not success:
                break
        ids, queue, edges = {0: 0}, deque([0]), []
        while queue:
            node = queue.popleft()
            for key, (dest, votes) in sorted(graph[node].items()):
                if dest not in ids:
                    ids[dest] = len(ids)
                    queue.append(dest)
                edges.append([ids[node], key, majority(votes), ids[dest], sum(votes.values())])
        experiments.append(dict(mode=mode, states=len(ids), edges=edges, tried=tried, rejected=rejected))
    chosen = min(experiments, key=lambda v: (v["states"], -len(v["edges"]), v["tried"]))
    return dict(states=chosen["states"], edges=chosen["edges"], mode=chosen["mode"],
                prefixes=len(raw), conflicts=conflicts,
                attempts=[{k: v for k, v in r.items() if k != "edges"} for r in experiments])


if __name__ == "__main__":
    tasks = json.load(sys.stdin)
    json.dump([induce(task, 2200) for task in tasks], sys.stdout, allow_nan=False)
