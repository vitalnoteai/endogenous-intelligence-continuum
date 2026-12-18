# Architecture development program

Founder: Cody Baine Burgamy, Vitalnote AI LLC. Record date of this program: 17 December 2026.

This directory is the development program for the Endogenous Intelligence Continuum, the Bioclinical Source Ontology, and the Universal Bioclinical Systems Reasoning Language. It runs on the public deposit with the Python standard library. It is not a new scientific result and it is not a claim of superintelligence.

The bioclinical healthcare lifecycle is the scientific source named by the deposit. The relationship this program can read, recompute, and test is the archived synthetic structural-identification record in `03_Data/EIC/causal_discovery_validation.json`, together with the counts restated in `README.md` and `04_Reproduction/RECALCULATION_OUTPUT.txt`. Those trials are not patient records. The program does not copy a private runtime and it does not select a machine.

## Run

From the repository root:

```sh
python 07_Development_Program/workflow.py
```

The process prints each pass as `support` or `abstain`, then whether employee 10 completed because no new candidate was returned. Artifacts are written outside the repository, under the system temporary directory, unless `--out` names another directory outside this checkout. `--demo empty` runs the same employees against missing evidence; that pass abstains and still completes.

A direct check of the employees on this deposit is:

```sh
python 07_Development_Program/test_workflow.py
```

## Employees

The order is fixed. Each employee reads the previous artifact and writes its own. The workflow is the single entry point.

1. Source the bioclinical relationship from the public files named above.
2. Extract one candidate foundation. Observation clauses restate the sourced counts. Translation clauses ask whether those counts establish a zero underlying rate, clinical validation, or superintelligence.
3. Test every clause against the trial ledger, the JSON summary, the README, and the archived recalculation. Release-inventory hashes are checked first. A clause is admitted only when its own check passes. Any refusal makes the pass abstain, and the refusal is written.
4. Develop mathematics only from a relationship that survived. The mathematics is the Wilson interval already used by `04_Reproduction/reproduce_reported_eic_results.py`. A disagreement with the archived output adopts no new interval.
5. State how the surviving relationship can exist and operate: a ledger and comparisons, carried by any medium that can store them. No machine is selected.
6. Realize the surviving recounts by running that gate again. The gate is a construct of this program. It is not an identifier in the public deposit.
7. Restate what the capability admits and what it refuses, and list any hidden trial marked not correct. The row is named. It is not explained.
8. Exercise the gate as a procedure on the surviving recounts and on a zero-rate claim. The procedure is not a device and not a performance claim.
9. Advance by returning a new candidate only when the pass abstained and the supported clauses are a narrower set that has not been tested. A pass that survived adds no further foundation. No new empirical claim is added.
10. Record completion, the next unanswered question, and that continuous advancement is the runnable loop. Stop when this pass produced no new candidate. Completion means the pass finished, not that every future discovery is done.

Employee 9's returned candidate goes back to employee 3. Employee 10 is the record that stops the run. The loop has a safety cap of eight passes so a programming error cannot continue without a stop record; reaching that cap is a program error, not a scientific conclusion.

## What a verdict means

`support` means every clause in that candidate agreed with the recorded public evidence. `abstain` means at least one clause was refused, or no evidence was available. Neither verdict is written into the program as a fixed flag. Changing the archived counts, removing a required source, or breaking an inventory hash changes the verdict.
