# EIC external replication protocol, v1.0

Status: release candidate. This protocol becomes binding when the SHA-256 of this file and the commit of the `replication-kit-v1.0` tag are recorded in an OSF Registries entry (see section 3). Until then it may change, and any change before registration does not need a new version number.

Analysis inputs are frozen against commit `70ef560a3152edd27a5d1c669128622708579f26` (main, release 1.2.0, 2026-12-18). The kit files themselves were added in a later commit; that does not alter any input listed in section 4.

## 1. What the kit can and cannot establish

An outside group can fully replicate the arithmetic and statistics of the two core EIC results today, and can check a new-seed run of both experiments through a witnessed CI execution of the private generator (Tier 4C).

The kit covers structural identification (19/20 hidden edges identified, 0/20 false promotions, 62.45% error reduction) and the five-policy controller comparison (96.98%, 99.00% and 63.42% deficit reductions). It does not cover the thirty-domain atlas, the December 2026 competitive validation or Series II, which have their own reproduction paths and different experimental units.

The public scripts in `04_Reproduction/` recalculate stored results. They read archived JSON and recompute proportions, intervals and means; they cannot regenerate a trial, because the generator is part of the proprietary Physenic runtime. The tiers below make that boundary explicit, so a replicator reports exactly which level they reached.

The original study was not preregistered and its results are public. Registration here binds the replicator's analysis plan, not the original author's predictions. Reports must describe the work as a registered replication.

## 2. Evidence tiers

A replicator reports the highest tier passed and every tier attempted. Tiers 0 to 3 use public material only. Tier 4 runs as 4C until a written generator specification makes 4B possible.

| Tier | Question | Uses maintainer code? |
| --- | --- | --- |
| 0 Integrity | Are these the exact released bytes? | Yes (`verify_release.py`) |
| 1 Computational reproduction | Do the maintainer's scripts give the reported numbers on the replicator's machine? | Yes |
| 2 Independent re-analysis | Does the replicator's own code, written from the data dictionary, give the same numbers, and do all recorded promotion decisions follow the stated rule? | No |
| 3 Closed-form re-derivation | Does the program-search cost law (manuscript Eq. 7) follow from its stated rules? | No |
| 4 Independent regeneration | Do new, externally derived seeds produce comparable rates? | Generator only (4C) |

Tier 4 labels: **4A** frozen generator container run by the replicator; **4B** replicator-written generator from a published specification; **4C** maintainer runs the private generator in a public CI job the replicator can inspect. Every Tier 4 number carries its label. A 4C result verifies the process and the scoring, not the generator's code.

## 3. Freeze and registration

1. The maintainer finalizes this file and `inputs.sha256`, regenerates the release inventory, and tags the commit `replication-kit-v1.0`.
2. The maintainer creates an OSF Registries entry holding the tag's commit hash and the SHA-256 of this file. A Zenodo DOI for the tag is linked from it. The OSF entry is the timestamp.
3. The replicator files their own registration referencing that entry, using `templates/REGISTRATION.md`: team, tiers to attempt, Python version, OS, and any planned deviation. Declared deviations are not counted against them.
4. Tiers run in the order 0, 1, 3, 2, 4. Tier 2 code is written, and the SHA-256 of its `tier2.json` registered, before the replicator opens `04_Reproduction/*.py`, `04_Reproduction/*_OUTPUT.txt`, `expected/` or `kitlib.py`.
5. Results are reported with `templates/REPORT.md` whether they pass or fail. The maintainer may append a response but cannot edit or withhold the report.

A change to this file after step 2 creates v1.1 with a new registration. A replicator registered against v1.0 stays on v1.0.

## 4. Exact inputs

`inputs.sha256` lists ten files; check them with `sha256sum -c 08_External_Replication/inputs.sha256` from the repository root (or let `run_tiers_0_1.py` do it).

| File | Role |
| --- | --- |
| `03_Data/EIC/causal_discovery_validation.json` | 40 structural trials (seeds 300-319, hidden and control) with promotion receipts |
| `03_Data/EIC/unified_comparison.json` | 15 controller runs (5 policies x 3 seeds) |
| `03_Data/EIC/trial_values.csv` | Tabular copy of the 40 trials, used as a cross-check |
| `03_Data/EIC/controller_summary_original.txt` | Archived policy means |
| `04_Reproduction/reproduce_reported_eic_results.py` | Tier 1 main script |
| `04_Reproduction/calculate_statistics.py` | Tier 1 interval script |
| `04_Reproduction/verify_release.py` | Tier 0 integrity check |
| `04_Reproduction/RECALCULATION_OUTPUT.txt` | Expected Tier 1 main output |
| `04_Reproduction/ORIGINAL_STATS_OUTPUT.txt` | Expected Tier 1 interval output |
| `01_Manuscript/Endogenous_Intelligence_Continuum_Corrected_2026.pdf` | Procedure specification, sections 3.6 to 3.9 |

For Tier 2 the replicator may read only the two JSON files, the CSV, `05_Deposit_Metadata/Data_Dictionary_and_Methods.md` and manuscript sections 3.6, 3.7 and 3.9.

## 5. Environment and commands

CPython 3.9 or later, standard library only; no network access after the clone. The maintainer ran Tiers 0 and 1 on CPython 3.13.18 (Linux) on 2026-12-18; both outputs were byte-identical to the archived files.

```sh
git clone https://github.com/vitalnoteai/endogenous-intelligence-continuum.git eic
cd eic
git checkout replication-kit-v1.0
git status --porcelain            # must print nothing
python 08_External_Replication/run_tiers_0_1.py --out ../eic_replication_output
```

The runner checks the ten input hashes, runs Tier 0 and Tier 1, stores raw outputs and writes `tier01_report.json`. The output directory must be outside the repository. The equivalent manual commands are in `04_Reproduction/README.md`.

Tier 2 has no maintainer command by design: the replicator writes a program that emits `tier2.json` with the keys listed in section 6, registers its hash, then scores it with `check_tier2.py`.

Tier 3 is the replicator's own enumerator built from manuscript section 3.8, writing `tier3.csv` (columns `n,r,counted,policy`) for n in {1, 2, 4, 8, 16, 32, 64}, r in {1, 2, 3} and both policies, scored with `check_tier3.py`.

Tier 4 seeds come from `derive_seeds.py`; records are scored with `check_tier4.py`.

## 6. Expected outputs and pass criteria

Each tier is scored PASS, FAIL or NOT ATTEMPTED (Tier 3 may also be SPEC INSUFFICIENT). There is no partial credit.

**Tier 0.** `verify_release.py` prints `Release integrity: PASS (N files)` where N is the `file_count` in `FILE_MANIFEST.json`, exits 0, and all ten input hashes match. Any other result is FAIL and stops the run.

**Tier 1.** PASS if both outputs are byte-identical to the archived files, or differ only in float digits beyond 1e-12 relative difference with every integer and every non-numeric character identical. The main script must end with `Data-level checks: PASS` and exit 0.

**Tier 2.** Counts must match exactly; other values within the stated absolute tolerance. Key names are those used by `tier2.json`.

| Key | Quantity | Expected | Tolerance |
| --- | --- | --- | --- |
| `hidden_correct` / `hidden_trials` | Hidden-edge trials correctly identified | 19 / 20 | exact |
| `false_promotions` / `control_trials` | Promotions in complete-graph controls | 0 / 20 | exact |
| `identification_wilson_low_pct`, `_high_pct` | Identification Wilson 95% interval, percent | 76.39, 99.11 | 0.01 |
| `false_promotion_wilson_low_pct`, `_high_pct` | False-promotion Wilson 95% interval, percent | 0.00, 16.11 | 0.01 |
| `success_error_before` | Mean held-out global error before, over the 19 successes | 0.00570174 | 1e-8 |
| `success_error_after` | Same, after promotion | 0.00214097 | 1e-8 |
| `success_error_reduction_pct` | Relative error reduction, percent | 62.45 | 0.01 |
| `integrated_mean_deficit` | Integrated policy mean accumulated deficit, 3 seeds | 0.009537 | 1e-6 |
| `reduction_vs_reactive_pct` | Deficit reduction vs reactive | 96.98 | 0.01 |
| `reduction_vs_current_only_pct` | Deficit reduction vs current-only | 99.00 | 0.01 |
| `reduction_vs_recursive_global_pct` | Deficit reduction vs recursive-global | 63.42 | 0.01 |
| `csv_json_disagreements` | CSV rows disagreeing with JSON trials | 0 of 40 | exact |

Tier 2 also includes a **decision-rule audit** (`rule_audit` object). For every trial with a candidate receipt, the replicator re-applies the section 3.6 promotion rule (training target reduction > 0.006, held-out target reduction > 0.006, held-out global improvement > 0.0003, lower final global error) and checks that it reproduces the recorded `promoted` flag, and that `correct` equals promoted with source and target matching `ground_truth_pair`. Expected: 22 receipts, 22 consistent, 18 trials with no candidate, 0 violations. The one missed hidden edge (seed 303) was the true pair, rejected because its held-out target reduction was 0.00543.

**Tier 3.** PASS if counted primitive operations equal (2n + 4)r + 10n in all 21 cells under the first-example policy, and 5(2n + 4)r + 10n in all 21 cells under the all-examples policy. If the enumerator cannot be built without inventing a rule the manuscript does not state, the result is SPEC INSUFFICIENT and the invented rules are listed.

## 7. New-seed replication design (Tier 4)

**Seeds.** Neither party chooses them. Seed i is `int(sha256(f"{registration_id}:{i}")[:8], 16)`, structural from i = 0 (100 seeds), controller from i = 100 (30 seeds). A seed equal to an original seed (300-319, 1024, 31415, 20261112) or already drawn is skipped and the next index used. `derive_seeds.py` implements this; seeds are unsigned 32-bit integers.

**Structural identification.** 100 hidden-edge trials and 100 matched complete-graph controls, one of each per seed, with every section 3.6 setting fixed: 12 observations (8 estimation, 4 promotion), residual threshold -0.045, pressure threshold 0.12, at most 20 candidates, strength grid 0.10-0.80, hidden strength 0.65, m = 17 functions. Each forwarded candidate's receipt must record training target reduction and held-out target and global errors before and after.

| Endpoint | Pass rule | At n = 100 | Chance of passing if the true rate is |
| --- | --- | --- | --- |
| S1 identification (primary) | Wilson 95% lower bound > 80% | at least 88 of 100 | 0.95: 99.9%; 0.90: 80%; 0.85: 25%; 0.80: 2.5% |
| S2 false promotion (primary) | Wilson 95% upper bound < 10% | at most 4 of 100 | 0.00: 100%; 0.02: 95%; 0.05: 44%; 0.10: 2.4% |
| S3 error reduction (secondary) | Mean held-out global error lower after promotion, across successes | direction only | estimated with 95% CI |
| S4 rule audit (secondary) | Every promotion follows the section 3.6 rule | zero violations | deterministic |

Structural identification replicates only if S1 and S2 both pass. Both bars are stricter than the original 20-trial sample could meet (its interval was 76.4-99.1% and 0-16.1%). An exploratory arm at hidden strengths 0.35 and 0.50 (50 trials each) maps where detection falls off; it has no pass rule and cannot rescue a primary failure.

**Seed 303 follow-up: pre-registered relative gate test (secondary, G1-G3).** The original miss was the true pair, rejected because its held-out target error started at 0.00595, below the 0.006 absolute threshold, so no candidate could clear it. That observation comes from the same 40 trials, so it is a hypothesis, not evidence. The alternative gate G-rel keeps every section 3.6 condition except one: held-out target reduction must be at least 50% of the held-out target error before, instead of greater than 0.006 absolute. Both gates are scored on the same Tier 4 trials and forwarded candidates, so the comparison is paired. The 50% value and the rule were fixed on 2026-12-18 after seeing the original 40 trials, which are excluded from its evaluation.

| Endpoint | Pass rule |
| --- | --- |
| G1 false promotion under G-rel | Wilson 95% upper bound < 10% across the 100 controls |
| G2 identification, G-rel vs absolute gate | Exact McNemar test on discordant hidden trials; favors G-rel only if two-sided p < 0.05 with more G-rel-only successes |
| G3 near-miss census | Report every hidden trial with held-out target error before < 0.006, its outcome under both gates and which conditions failed |

G1-G3 cannot change S1 or S2, which stay on the originally specified absolute gate. If G1 passes and G2 favors G-rel, the relative gate becomes a candidate for the next version of the procedure, tested again under its own registration. The global-improvement condition also sat near its line for seed 303 (0.00032 against 0.0003); G3 shows which condition binds for each near miss.

**Controller comparison.** 30 paired seeds, five policies, 30 cycles, severe profile. The original integrated advantage over recursive-global appeared on one seed of three (1024), with ties on 31415 and 20261112. This protocol states in advance that C3 may not replicate and treats it as an estimate.

| Endpoint | Pass rule |
| --- | --- |
| C1 integrated vs reactive (primary) | Integrated deficit lower on at least 21 of 30 seeds (exact one-sided sign test p = 0.021 with no ties) and median paired reduction of at least 50% |
| C2 integrated vs current-only (primary) | Same rule |
| C3 integrated vs recursive-global (secondary) | Report wins, ties and losses with the Hodges-Lehmann median difference; the 63.42% figure counts as replicated only if Wilcoxon signed-rank one-sided p < 0.025 |
| C4 planning cost (co-reported) | Ratio of integrated to reactive planning transitions per seed; original ratios 2.23, 2.74, 2.48 |

The controller result replicates only if C1 and C2 pass. C4 must accompany any C1 claim: integrated control buys its stability with roughly 2.5 times the simulated planning work.

**Witnessed run (4C).** The maintainer runs the generator on the derived seeds in a public GitHub Actions job. Requirements are in `templates/WITNESSED_RUN.md`: the workflow file is committed before the run, the runner image and runtime build are identified by hash, raw records are uploaded as artifacts with SHA-256 values printed in the log, and the replicator scores the artifacts with their own procedure code and with `check_tier4.py`.

A dry run of `check_tier4.py` on the original archived records (`--label dry-run`) reproduces 19/20 and 0/20, an audit with zero violations, and the seed 303 near miss, and correctly fails S1, S2, C1 and C2 because 20 trials and 3 seeds cannot meet the Tier 4 bars.

## 8. Discordance handling and reporting

A failed check is classified using the first matching row, and the class goes in the report verbatim.

| Class | Trigger | Consequence |
| --- | --- | --- |
| Environment | Tier 0 fails, or a difference traced to line endings, locale or float printing | Fix the environment, rerun, report both runs |
| Spec insufficient | Replicator had to invent a rule the manuscript does not state | Not a failure of the result; the maintainer publishes the missing rule as an erratum and the tier is rerun under v1.1 |
| Data discrepancy | Tier 2 or the rule audit disagrees with the archived JSON | Counts as a failure of the archived record until explained in writing |
| Non-replication | A Tier 4 primary endpoint misses its pass rule | Reported as non-replication of that endpoint; no rerun with new seeds |
| Protocol deviation | Departure from this protocol without prior declaration | Reported but flagged; cannot count as a pass |

Raw outputs (`tier0.txt`, `tier1_*.txt`, `tier2.json`, `tier3.csv`, Tier 4 records and `tier4_report.json`) are attached to the report with their SHA-256 values. A non-replication is merged into `reports/` on the same terms as a success.

## 9. Decisions recorded on 2026-12-18

| Choice | Decision |
| --- | --- |
| Generator route | 4C witnessed CI run now; a written generator specification (4B) is the stated goal |
| Timestamp venue | OSF Registries, with a Zenodo DOI for the tag linked from it |
| Tier 4 thresholds | S1 lower bound > 80%, S2 upper bound < 10% |
| Seed 303 follow-up | Secondary endpoints G1-G3 on new seeds only |
