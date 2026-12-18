# Replication record for The Future State of Computation

**Scientific Research Series II**  
Cody B. Burgamy MSN, M.Sc., RN, NREMT-P

These study programs reconstruct and extend the published mechanisms. The programs are separate implementations created within this project by six AI-assisted teams working from the manuscripts. Their agreement on different hardware is evidence about reproducibility. A separate research group has yet to test them. The general architecture, private models, original language runtime and production deployments are outside this package.

## Check the numerical results

From this directory, use Python 3.12 and Node 22 or 24. No packages or network access are needed for the following checks.

```sh
python3 verify.py --extract
```

The file measurements.b64 is gzip-compressed UTF-8 JSON encoded with standard Base64. The SHA-256 of the decompressed bytes is `8467c2af92b0fbf75442420bfb42129bbd15d185a79d7eb3e0b34f00c6ab5440`. The command extracts into decoded, reruns the 30 fixed-input studies and replays the 12 sets of observations freshly recorded on each external machine. It also reruns the supplementary Day 01 and Day 03 comparisons and checks the recorded Day 26 and Day 30 calculations. Repeating the Python experiments themselves is a separate operation below.

| Files in decoded | Measured values |
|---|---|
| node, x86, arm | Primary observations, checks, timing data, SHA-256 digests and machine descriptions. The external files also contain the independent catalog calculation. |
| rx86, rarm and their new-inputs files | Fresh host measurements. Structural observations can coincide. Compression time and job completions vary. |
| mlocal, mx86, marm | Day 01. Changing an instrument fee individually. The one-edge comparison asks about the last breadth-first vertex. |
| dlocal, dx86, darm | Day 03. Changing the delivery cadence. |
| clocal, cearly, cx86, carm | Day 26. Timings in microseconds as CPU and wall pairs. The primary comparison uses cx86 and carm. The early x86 run is retained. |
| olocal, ox86, oarm | Day 30. Two healthy optimizers crossed with two loss-set representations. The local run uses only the time-zone records. |
| medians | Sums of within-panel medians in milliseconds for the primary study implementations. Compare only matching panels. Day 07 windows runs only on single requests. |

Each fixed study returns a two-dimensional table of observed outcomes, separate timing data and a count of executed checks. A check may concern a matrix cell or a feasible assignment. It is not an independent random draw. The study hash is SHA-256 over JSON.stringify of the observation table. Wall-clock measurements are excluded. The individual chapter modules contain workload construction, comparison algorithms and control tests. The repository companion identifies assumptions and reference works for each day.

## Repeat the Python studies

For the source data tests, use Ubuntu with standard tzdata. The original GitHub machines used the 2026f release. The UCI catalog tests download three public archives and record their SHA-256 values. Verify that 14 complete trials are returned. An unavailable source produces a separate acquisition error.

```sh
python3 catalog.py
python3 other30.py
python3 -m venv .venv
.venv/bin/pip install numpy==2.3.5 scipy==1.17.0 statsmodels==0.15.0 nifty-ls==1.1.0 finufft==2.6.0 openpyxl==3.1.5 sympy==1.14.0
.venv/bin/python spectra.py
PYTHONHASHSEED=0 .venv/bin/python refresh.py
```

The last command takes new measurements, so numerical equality is inappropriate. For Day 13 it uses eight hex digits in place of four so scheduled pauses longer than 65,535 microseconds cannot truncate a reading. If a Python standard library contains fewer than 600 eligible files, the refresh script cycles through the beginning of the file list once. Use a temporary environment for the full installation. The workflow allows compilation from source on ARM. An earlier binary-only installation failed on ARM and is retained in [run 49451653526](https://github.com/vitalnoteai/endogenous-intelligence-continuum/actions/runs/49451653526).

## Independent replication protocol

A group wishing to run a fresh test should record its evaluator, affiliations and conflicts, freeze a commit and environment, and specify the new workloads, acquisition costs, required outputs, error gates, competing solvers and primary endpoint before examining the stored answers. Run on a machine controlled by that group. Retain failed and tied panels. Record all solver preparation and answer delivery under comparable resource limits. Distinguish a rerun with the enclosed implementations from a reconstruction without access to them. Publish the input hashes, per-panel results, changed assumptions and executable code together with a signed assessment. The results here carry no third-party endorsement.

## Data notes

Numeric inputs come from new program recordings and the publicly identified sources in the research record. They include modified measurements from UCI Iris, Wine, Breast Cancer Wisconsin (Diagnostic) and Optical Recognition of Handwritten Digits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See SOURCES.md and the individual program comments for transformations, attribution, package sources, fonts, geographic records and other datasets. Clinical analogies motivate the questions. The workloads contain no patient data.
