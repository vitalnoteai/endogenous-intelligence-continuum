# Physenic EIC v0.3 causal-discovery replay

The original executable identified 19 of 20 hidden edges and promoted zero edges in 20 negative controls. It missed the hidden edge at seed 303. Across the 19 successful identifications, mean global prediction error fell from 0.00570174 to 0.00214097. Each trial used 12 synthetic observations. Two fresh executions reproduced every value in the published JSON, including all 40 trial records and receipts. The canonical SHA-256 was `bea1179a00708de9ca30f10f591c47c6beb0dd29cccd97fb939abe429c7124e3` in both runs.

The full-object equality criterion and native entry point were frozen at commit `adb9e672e157e299cf3e1ee95b8144476178a22a`. The seed description in the frozen protocol contains an error. The native loop indices run from 0 through 19 and its seed argument runs from **300 through 319**. The two archival replays used the latter, as confirmed by the numerical rows in `results.json` and the public fixture. The protocol retains its original wording. A separate diagnostic passed literal seeds 0 through 19 to the native trial function, identifying 20 of 20 hidden edges with zero false positives in 20 controls. Two processes returned identical supplemental results. Those trial identities differ from the archival panel.

Use the owner-supplied v0.3 ZIP or its enclosing manuscript package with Python 3. The runners verify the original source hashes and stage the five required modules in a temporary directory. The original replay compares its complete structured result against [the published output](../../../../03_Data/EIC/causal_discovery_validation.json).

```text
python replay.py /path/to/Physenic_EIC_v0_3.zip
python -B seed_audit.py /path/to/Physenic_EIC_v0_3.zip
```

The experiment checks a fixed synthetic mechanism family. Its outputs supply an incumbent replay and a seed-sensitivity diagnostic. Neither trial panel measures relative inventive capability, cross-domain learning or a head-to-head competitor advantage.
