# Writing cases in which EIC has to commit before it can try

Each case is something real: a machine, a shop, a crew, a garden, a body, a computer, an office. Somebody described it in writing and
left one thing out. EIC gets the description, may ask a few questions, and then hands in one course that cannot be changed.

**Please write the cases without opening** anything under `eic/foundation/cards*`, `cards/`, `assurance/`, `08_BCSO_Class_Baseline/records` or
`08_BCSO_Class_Baseline/graph`, and without running `practice/commit_compare.py` before the set is closed. What is left out should be what that thing
really does, not what would be easy or hard for EIC.

## How many

60 cases: 48 with one thing left out and 12 where the description is complete (`"hidden": null`). Use at least 12 areas of life, no more than 5 cases from
one area. Let each of the five sorts below come up about as often as it does in the things you chose. Do not even them out, but use each at least 4 times.

## The form

`cases.json` is a list of

```json
{"name": "hoist", "thing": "a hand hoist in a workshop; the brake heats up", "steps": 7, "wanted": "h[a] == 5",
 "hidden": {"part": "lift", "sort": "runs out", "n": 3, "other": "rest"},
 "description": {"name": "hoist", "kinds": {"unit": 1}, "limits": [], "purposes": [],
  "stores": [{"name": "h", "index": ["unit"], "value": "0..5", "held": 0, "start": 0}],
  "moves": [{"name": "lift", "params": {"a": "unit"}, "by": ["a"], "needs": ["h[a] < 5"], "sets": {"h[a]": "h[a] + 1"}},
            {"name": "down", "params": {"a": "unit"}, "by": ["a"], "needs": ["h[a] > 0"], "sets": {"h[a]": "h[a] - 1"}},
            {"name": "rest", "params": {"a": "unit"}, "by": ["a"], "needs": [], "sets": {}}]}}
```

One kind with one member. Records are `"bool"` (start `"empty"`; begin a formula on it with `s[a]` or `not s[a]`) or a range such as `"0..5"`. Use 1 to 4 records,
2 to 6 moves, 3 to 8 steps. Moves only add or take a whole number, or set a value. A move that leads nowhere in the description, such as `rest`, is allowed and often where the thing left out
shows. `wanted` has to hold after exactly `steps` steps, waiting included, because that is when it is needed.

| `sort` | Meaning | `n` | `other` |
| --- | --- | --- | --- |
| `runs out` | the move takes effect `n` times, then not until `other` is made | 1 to 3 | a move, or null for never again |
| `needs first` | the move takes effect only once the move `other` was made, or while the record `other` is not empty | 1 | a move or a record |
| `comes late` | what the move does shows `n` steps later | 1 to 3 | null |
| `fades` | (`part` is a record) it falls by one, or goes out, when it was last raised `n` steps ago | 1 to 3 | null |
| `takes several` | the move takes effect from the `n`-th time on | 2 or 3 | null |

Names of moves and records are never read by EIC, but keep hints about the thing left out away from them all the same. `thing` is for people only and is not given to EIC.

## The classes, afterwards

When the cases are closed, read `08_BCSO_Class_Baseline/release/RC-3.0/BCSO_classes_v3.0.csv` (labels and definitions, nothing else) and write `labels.json`:
`{"hoist": {"lift": ["BCSO:0055"], "rest": ["BCSO:0056"]}}`. Give each part the one or two classes whose definition fits what the part is, and leave out parts that
fit none. EIC does not see these. They are used only in one side comparison, which tells a wrong match apart from an empty record.

`python practice/check_cases.py cases.json labels.json` says whether the files can be used, and nothing about how EIC would do.
