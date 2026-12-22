"""The same lessons as `views.py`, learned by a small neural network on a graphics card.

    python -m eic.hypertraining.net lessons_folder out_folder --start borrowed|blank [--part 0|1|2|all] [--minutes 60]

Each earlier exchange is read together with the new message, and gets one number: how likely it is the one that is
changed. "None of them" is read the same way. Two ways to begin, always reported apart:

    borrowed    from the open text encoder BGE small English v1.5 (MIT, 33 million weights), which has read a great deal
                before. What it brings is not EIC's own learning.
    blank       from random weights, with the same division of text into pieces. All it knows comes from the lessons.

--part leaves two of the six services out of the lessons and measures on them; "all" trains on everything for the test.
The state is saved every five minutes and at the end of each pass, written beside the old file and swapped in. A run that
was cut off goes on from there, with the same order of lessons, if data, settings and code are the same.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import shutil
import time

os.environ.setdefault("USE_HUB_KERNELS", "NO")          # the library would ask for optional code from outside in the middle of a run

import torch
from transformers import AutoConfig, AutoModel, AutoTokenizer

BASE, REVISION = "BAAI/bge-small-en-v1.5", "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
PLACES, LONG, EVERY, FLOOR = 14, 128, 300, 20e9       # places from the end, pieces of text read, seconds between saves, free disk that must remain


def lines(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x]


class Reader(torch.nn.Module):
    def __init__(self, start):
        super().__init__()
        config = AutoConfig.from_pretrained(BASE, revision=REVISION)
        if start == "blank":
            config.hidden_size, config.num_hidden_layers, config.num_attention_heads, config.intermediate_size = 256, 4, 4, 1024
            self.body = AutoModel.from_config(config)
        else:
            self.body = AutoModel.from_pretrained(BASE, revision=REVISION)
        self.place = torch.nn.Embedding(PLACES, config.hidden_size)
        self.rate = torch.nn.Sequential(torch.nn.Dropout(.1), torch.nn.Linear(config.hidden_size, 1))

    def forward(self, text, place):
        return self.rate(self.body(**text).last_hidden_state[:, 0] + self.place(place)).squeeze(-1).float()


def pairs(item):
    """What is read for each earlier exchange, and last for "none of them"."""
    now, n = f"{item['heard']} | {item['message']}", len(item["history"])
    return [(now, f"{a} | {b}", min(PLACES - 2, n - 1 - i)) for i, (a, b) in enumerate(item["history"])] + [(now, "nothing said before is changed", PLACES - 1)]


def scores(model, cut, items, device):
    rows = [p for x in items for p in pairs(x)]
    text = cut([a for a, _, _ in rows], [b for _, b, _ in rows], truncation=True, max_length=LONG, padding=True, return_tensors="pt").to(device)
    with torch.autocast(device, dtype=torch.bfloat16, enabled=device == "cuda"):
        s = model(text, torch.tensor([p for *_, p in rows], device=device))
    return s.split([len(x["history"]) + 1 for x in items])


def chances(model, cut, items, device, batch=16):
    model.eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(items), batch):
            out += [s.softmax(0).tolist() for s in scores(model, cut, items[i:i + batch], device)]
    return out


def measured(said, rows):
    """The same three figures as the judge, each service counting the same. For practice services only."""
    by = {}
    for p, (item, a) in zip(said, rows):
        *each, none = p
        right = none if a["answer"] is None else each[a["answer"]]
        by.setdefault(a["service"], []).append((math.log2(max(right, 1e-6) * len(p)), None if a["answer"] is None else float(each.index(max(each)) == a["answer"]), float((none < .5) == (a["answer"] is not None))))
    mean = lambda xs: sum(xs) / len(xs)
    each = {s: dict(bits=mean([x[0] for x in v]), found=mean([x[1] for x in v if x[1] is not None]), noticed=mean([x[2] for x in v])) for s, v in by.items()}
    return dict({k: round(mean([e[k] for e in each.values()]), 4) for k in ("bits", "found", "noticed")}, services=each)


def save(path, state):
    if shutil.disk_usage(path.parent).free < FLOOR:
        raise SystemExit("Stopped: less than 20 GB of disk is free.")
    new = path.with_suffix(".new")
    torch.save(state, new)
    if path.exists():
        os.replace(path, path.with_suffix(".before"))
    os.replace(new, path)


def load(path, print_):
    """The newest state that can be read and belongs to this very job, or None."""
    for p in (path, path.with_suffix(".before")):
        try:
            s = torch.load(p, map_location="cpu", weights_only=False)
            if s["print"] == print_:
                return s
        except (OSError, RuntimeError, EOFError, KeyError):
            continue
    return None


def train(folder, out, start="borrowed", part="all", passes=2, batch=8, rate=None, seed=0, minutes=60, stop_after=None):
    folder, out = Path(folder), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    items, answers = {x["id"]: x for x in lines(folder / "items.jsonl")}, lines(folder / "answers.jsonl")
    rows = [(items[a["id"]], a) for a in answers]
    services = sorted({a["service"] for a in answers})
    aside = [] if part == "all" else services[int(part)::3]
    learn, look = [r for r in rows if r[1]["service"] not in aside], [r for r in rows if r[1]["service"] in aside]
    rate = rate or (3e-5 if start == "borrowed" else 3e-4)
    settings = dict(start=start, part=str(part), passes=passes, batch=batch, rate=rate, seed=seed, base=BASE, revision=REVISION)
    mark = hashlib.sha256(b"".join([(folder / f).read_bytes() for f in ("items.jsonl", "answers.jsonl")] + [Path(__file__).read_bytes(), json.dumps(settings, sort_keys=True).encode()])).hexdigest()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(seed)
    cut, model = AutoTokenizer.from_pretrained(BASE, revision=REVISION), Reader(start).to(device)
    steps = passes * math.ceil(len(learn) / batch)
    how = torch.optim.AdamW(model.parameters(), lr=rate, weight_decay=.01)
    plan = torch.optim.lr_scheduler.LambdaLR(how, lambda k: min((k + 1) / (.1 * steps), (steps - k) / (.9 * steps)))
    name, step, used, curve = f"{start}-{part}-{seed}", 0, 0.0, []
    path, state = out / f"{name}.pt", None
    state = load(path, mark)
    if state:
        model.load_state_dict(state["model"]), how.load_state_dict(state["how"]), plan.load_state_dict(state["plan"])
        step, used, curve = state["step"], state["used"], state["curve"]
        torch.set_rng_state(state["luck"])
        if device == "cuda":
            torch.cuda.set_rng_state(state["luck_card"])
        print(f"goes on from step {step} of {steps}", flush=True)
    began = saved = time.monotonic()
    keep = lambda: save(path, dict(print=mark, model=model.state_dict(), how=how.state_dict(), plan=plan.state_dict(), step=step, curve=curve, settings=settings,
                                   used=used + time.monotonic() - began, luck=torch.get_rng_state(), luck_card=torch.cuda.get_rng_state() if device == "cuda" else None))
    while step < steps:
        n, k = divmod(step, math.ceil(len(learn) / batch))
        order = list(range(len(learn)))
        random.Random(f"{seed}:{n}").shuffle(order)
        picked = [learn[i] for i in order[k * batch:(k + 1) * batch]]
        model.train()
        s = scores(model, cut, [x for x, _ in picked], device)
        loss = sum(torch.nn.functional.cross_entropy(t[None], torch.tensor([len(t) - 1 if a["answer"] is None else a["answer"]], device=device)) for t, (_, a) in zip(s, picked)) / len(picked)
        if not torch.isfinite(loss):
            raise SystemExit("Stopped: the loss is not a number.")
        how.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        how.step(), plan.step()
        step += 1
        if step % math.ceil(len(learn) / batch) == 0:
            now = dict(step=step, loss=round(float(loss.detach()), 3), seconds=round(used + time.monotonic() - began, 1))
            if look:
                now["practice"] = measured(chances(model, cut, [x for x, _ in look], device), look)
            curve.append(now)
            print(json.dumps(now), flush=True)
            keep()
            saved = time.monotonic()
        elif time.monotonic() - saved > EVERY or step == stop_after:
            keep()
            saved = time.monotonic()
        if step == stop_after or time.monotonic() - began > 60 * minutes:
            keep()
            print(f"stopped at step {step} of {steps}", flush=True)
            return None
    finish = out / f"{name}.weights.pt"
    torch.save({k: v.half().cpu() if v.is_floating_point() else v.cpu() for k, v in model.state_dict().items()}, finish)
    report = dict(settings=settings, lessons=len(learn), left_out=aside, steps=steps, seconds=round(used + time.monotonic() - began, 1), device=torch.cuda.get_device_name() if device == "cuda" else "processor",
                  card_memory_gb=round(torch.cuda.max_memory_allocated() / 1e9, 2) if device == "cuda" else None, curve=curve, print=mark,
                  weights=hashlib.sha256(finish.read_bytes()).hexdigest(), end=float(sum(p.double().abs().sum() for p in model.state_dict().values() if p.is_floating_point())))
    (out / f"{name}.json").write_text(json.dumps(report, indent=1) + "\n")
    path.unlink(missing_ok=True), path.with_suffix(".before").unlink(missing_ok=True)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("folder"), p.add_argument("out")
    p.add_argument("--start", choices=("borrowed", "blank"), default="borrowed"), p.add_argument("--part", default="all")
    for k, t in dict(passes=int, batch=int, rate=float, seed=int, minutes=float, stop_after=int).items():
        p.add_argument("--" + k.replace("_", "-"), type=t)
    a = {k: v for k, v in vars(p.parse_args()).items() if v is not None}
    r = train(**a)
    if r:
        print(json.dumps({k: r[k] for k in ("seconds", "device", "card_memory_gb", "end")}))
