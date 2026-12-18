# External replication kit

A registered replication protocol that an outside group can run against the two core EIC results: structural identification (19/20, 0/20) and the five-policy controller comparison. Read [PROTOCOL.md](PROTOCOL.md) first; it fixes every input, command, expected value and pass rule before anyone runs anything.

| Tier | What it tests | How to run |
| --- | --- | --- |
| 0 Integrity | Released bytes and the ten input hashes | `run_tiers_0_1.py` |
| 1 Computational reproduction | Maintainer scripts reproduce archived outputs | `run_tiers_0_1.py` |
| 2 Independent re-analysis | Your own code reproduces 16 values and a decision-rule audit | your code, then `check_tier2.py` |
| 3 Closed-form re-derivation | Manuscript Eq. 7 from its stated rules | your enumerator, then `check_tier3.py` |
| 4 New seeds | Fresh, externally derived seeds through the specified procedure | `derive_seeds.py`, witnessed run, `check_tier4.py` |

## Quick start (Tiers 0 and 1)

```sh
git clone https://github.com/vitalnoteai/endogenous-intelligence-continuum.git eic
cd eic
git checkout replication-kit-v1.0
python 08_External_Replication/run_tiers_0_1.py --out ../eic_replication_output
```

Python 3.9 or later, standard library only. Write outputs outside the repository, or Tier 0 will see extra files.

## Before Tier 2

Register first with [templates/REGISTRATION.md](templates/REGISTRATION.md). Write your Tier 2 program from the data dictionary and manuscript sections listed in PROTOCOL.md section 4, and register the SHA-256 of its `tier2.json` before you open `04_Reproduction/`, `expected/` or `kitlib.py`.

## Files

| File | Purpose |
| --- | --- |
| `PROTOCOL.md` | The frozen protocol; its SHA-256 goes in the OSF registration |
| `inputs.sha256` | The ten analysis inputs, checkable with `sha256sum -c` from the repository root |
| `run_tiers_0_1.py` | Tier 0 and Tier 1 runner; writes `tier01_report.json` |
| `check_tier2.py`, `expected/tier2_expected.json` | Tier 2 scoring; expected values only, no analysis code |
| `check_tier3.py` | Tier 3 scoring against Eq. 7 and its all-examples variant |
| `derive_seeds.py` | Tier 4 seeds from a registration identifier |
| `check_tier4.py` | Tier 4 endpoints S1-S4, G1-G3 (seed 303 relative-gate test), C1-C4 |
| `kitlib.py` | Shared statistics and hashing helpers |
| `templates/` | Registration, report, deviation log and witnessed-run requirements |
| `reports/` | Completed replication reports, pass or fail |

These checks validate the released records and the specified procedures. They do not establish clinical validity, and Tier 4C verifies a witnessed process rather than independently written generator code.
