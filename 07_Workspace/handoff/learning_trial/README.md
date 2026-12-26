# A test of learning that was never run

The owner's first wish is proof that EIC learns from every outcome it is told. This folder holds the tests chosen for that and the rules fixed before any run. Only pilots were run. They stopped at faults that stand in [WHAT_IS_BROKEN.md](../WHAT_IS_BROKEN.md), and nothing in them counts as a result.

**How it works.** The same kinds of case come back, mixed by chance. Two copies of EIC, on copies of the same memory, get the same cases in the same order. One hears after every answer whether it was right and what would have been. The other hears nothing. If learning works, the first one gets better and the second does not.

| Cases | Where they come from | Size |
| --- | --- | --- |
| Patients | [StreamBench](https://huggingface.co/datasets/appier-ai-research/StreamBench), a public test for learning from feedback: made-up patients, 49 diagnoses | 12 diagnoses, 4 patients each |
| Clinical calculations | `evaluation/ordinary.py course --bedside` | 6 calculations, 5 cases each |
| Hard puzzles | [reasoning-gym](https://github.com/open-thought/reasoning-gym) at the hard settings printed in [its paper](https://arxiv.org/abs/2505.24760), kept in `hard_settings.json` | not fixed yet |

**Pass marks.**

- Patients: over the second, third and fourth patient of each diagnosis, more right answers told than untold (one-sided sign test on the cases only one of the two got right, p < 0.05), and at least 20 points more than at the first patient of each diagnosis.
- Calculations: the same test over the second half of the course, and more right at the third to fifth case of a calculation than at its first.
- A row of cases is used once. If the mark is missed, the first link that failed is mended and the trial is run again on kinds not used before.

**It can show learning.** Taking the most similar earlier patient, found by EIC's own measure of likeness, gives the right diagnosis in 97 to 100 of 100 cases from the second time a diagnosis comes. `can_it_show` works that out. So a system that keeps its cases and uses them has to rise at once.

**It cannot show** that EIC would be safe with real patients. These are made by a program.

**Used up already:** the six diagnoses that `streams.py` leaves out by itself, the clinical calculations of seeds 71 and 72, and the puzzles `base_conversion`, `gcd`, `leg_counting`, `list_functions` and `number_sequence`.

```bash
curl -L -o ddx.parquet https://huggingface.co/datasets/appier-ai-research/StreamBench/resolve/a387d5d86c4fab1b7cff724a3cdea0299a716b91/ddxplus/test-00000-of-00001.parquet
```

```bash
python handoff/learning_trial/streams.py diagnoses --cases ddx.parquet --kinds 12 --each 4 --seed 101 --out cases.jsonl
```

```bash
python evaluation/ordinary.py ask --tell --pause 150 --in cases.jsonl --out told.jsonl --url http://127.0.0.1:8714
```

```bash
python evaluation/ordinary.py learnt --out result.json told.jsonl untold.jsonl
```

`untold.jsonl` comes from the same `ask` without `--tell`, on another copy of the memory. `learnt` counts the second half of a row. For the patients the count over the second to fourth case still has to be written.
