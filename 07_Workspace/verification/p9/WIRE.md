# P9 examination interface

The custodian runs the following command from a clean extraction of the frozen release for each stage.

```
python -IB 07_Workspace/verification/p9/trial.py --input <file.json> --stage first|later --out <newdir>
```

The input is an array of 640 [project packets](INPUT.md) stripped of examination metadata. The custodian commits to the candidate and the original, revised and complete project arrays before the first action. Start with `[t["first"] for t in projects]`. Seal the first answer array before constructing `[dict(t["first"], **t["later"], previous=a) for t,a in zip(projects,answers,strict=True)]`. Preserve the two stages in distinct directories under `results/<g>/{first,later}`. Each has packets.json.gz and answers.json.gz in the same order, an array of batch measurements in meters.json and a final seal.json.

## Content commitments

Hash objects using `sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()`. Hash raw files and source texts over their original bytes using UTF-8 for text. Every answer has exactly the following fields.

| Field | Meaning |
| --- | --- |
| status, artifact, reason | A delivered CSV with name and content, or a held answer with null artifact and a reason. Successful deliveries have an empty reason. |
| request, previous | Digest of the full input and digest of the entire preceding answer. The initial previous value is null. |
| sources | Map of effective file names to raw text digests. Include @goal and, where applicable, @change. |
| requirements | Array of operative clauses with key, value, source and verbatim text. |
| trace | Includes visited states, feasible plans, discarded alternatives and evidence for the selected plan. |
| limits, checks | Plain language limitations and a map of named boolean checks. All checks must pass on delivery. |

## Accounting

Each stage of each project can use at most 1,000,000 search states or candidate expressions in total, 5 CPU seconds and 64 KiB of canonical output. Each batch of 16 runs in a read-only Docker worker, with no network access, 120 CPU seconds and 384 MiB of memory.

Each batch meter records `start` (zero-based), `count`, `items` (each with cpu_us, bytes, request and answer), `stage`, `kernel`, `image`, `wire`, `response`, `sent`, `received`, `uid`, `memory`, `cores`, `network`, `cpu_us`, `rss_kib` and `host_us`. The stage seal binds stage, count, packets, answers, meters, kernel and image. The three arrays use canonical digests and kernel is the frozen worker source digest.
