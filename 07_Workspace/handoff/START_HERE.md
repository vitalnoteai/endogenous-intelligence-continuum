# Start here

This is the state of EIC on 26 December 2026, for whoever goes on with it. Building stopped on the owner's order, after an audit of everything that had been built and tested.

The current system is on the branch `claude/epic-albattani-755cdk`, in `07_Workspace`. `main` still holds the older system that this branch replaces.

```bash
git clone --branch claude/epic-albattani-755cdk https://github.com/vitalnoteai/endogenous-intelligence-continuum
```

**Where it stands:** on 90 new questions EIC got 69 right, and the small language model inside it got 62 alone, a gap that chance can explain (p = 0.059). Its core is learning that makes the next piece of work better. That has been seen on one research task and on a few pairs of questions the builder made, and not on the practice questions. EIC is not superintelligent, and it is not for decisions about patients.

## Read in this order

1. [WHAT_IS_BROKEN.md](WHAT_IS_BROKEN.md): every known fault, how it showed, why, what is missing, and where it sits in the code.
2. [ENGINEERING.md](../ENGINEERING.md): the brief in the owner's words, the 21 requirements, the pass marks, and why things were decided as they were.
3. [REPORT.md](../REPORT.md): every measurement so far, with the failures.
4. [README.md](../README.md): how to start EIC and what each part is meant to do. Several parts it describes have never worked on a real request. Fault 15 in the list says which.

## What the owner wants first

1. The learning cycle has to work and be proven, on an extremely hard intelligence test with problems EIC has not seen. The pass mark is requirement R7 in [ENGINEERING.md](../ENGINEERING.md): better or sooner with experience than without it, p < 0.05. The owner has not named the test.
2. Then EIC is trained like a person who studies, and has to get better by itself.
3. Then comes the invention mechanism.

Four rules hold throughout. No answers, reasoning sequences or strategies are written into the code by hand. What counts is measured by tests that others made, including all nine tests of the Artificial Analysis Intelligence Index. The owner's ontology in [08_BCSO_Class_Baseline](../../08_BCSO_Class_Baseline) is to be used and engineered further. Mechanisms are translated from the healthcare lifecycle: assessment, diagnosis, treatment, reassessment, recovery.

## What lies where

| Place | What it is |
| --- | --- |
| [bridge/eic](../bridge/eic) | EIC itself, 48 files. `pathway.py` is the entry, `mind.py` the controller, `state.py` the shared memory, `thinking.py` how a request is worked on, `experience.py` learning, `worlds.py` unknown worlds, `place.py` work in a machine |
| [tests](../tests) | The builder's own tests. [run_tests.py](run_tests.py) runs them |
| [evaluation](../evaluation) | Drawing outside questions, asking them, scoring them, comparing with the model alone |
| [unfinished](unfinished) | Two pieces of code that are written and not yet proven, as patches |
| [records](records) | What EIC did with its 303 practice requests, without the words of any question, and a program that works the audit's figures out from it |
| [machine_jobs](machine_jobs) | Four small jobs in a machine with tests, for the kinds of work EIC was never tried on |
| [learning_trial](learning_trial) | The outside test chosen to prove that EIC learns, with its rules. It was never run |

## Start it

[README.md](../README.md) has the steps. The measurements were made like this:

- **Machine:** Linux, four processor cores, 16.9 GB of memory of which 14.3 could be used, no graphics card, Python 3.13.
- **Language model:** `MiniCPM5-15B-A2.5B-Q4_K_M.gguf`, 9.1 GB, from [openbmb/MiniCPM5-15B-A2.5B-GGUF](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF).
- **What runs it:** `llama-server` of llama.cpp 1.2.0, compiled on that machine. Older versions do not know this model. The command: `llama-server -m <model> --port 8820 -t 3 -c 32768 -np 2 --jinja --cache-ram 2500 -b 2048 --spec-type ngram-map-k --spec-ngram-map-k-size-n 12 --spec-ngram-map-k-size-m 24`
- **EIC:** `EIC_MODEL_URL=http://127.0.0.1:8820/v1 EIC_SEED=none EIC_WORKERS=2 OPENBLAS_NUM_THREADS=1 EIC_LIBRARY=<folder> EIC_STATE_DIR=<folder> python -B -m bridge.server`. It listens on port 8714. `EIC_SEED=none` leaves out the experience that is built into EIC. The library is four books, 44 GB, named in the README. Copy the memory folder before you measure anything.
- **A setting not to copy:** most runs had `EIC_STUDY_SECONDS=0`, which switches EIC's own study off. That is one of the faults.

The language model takes about 11 GB, and each search may take up to 3 GB more. With two workers that is about 17 GB beside EIC itself. With less, they can fill the memory together, and the language model is killed. That is not mended (fault 11).

## Test it

In `07_Workspace`, without a language model:

```bash
python handoff/run_tests.py 3
```

That is 836 tests, each in a process of its own, three at a time. On the code of `9f572b6` all of them passed, 681 in one run and the other 155 in another. The older test files in `tests` were not run on this code. The tests show that parts do what the builder meant. They do not show that EIC does what the owner asked for.

## Measure it

[evaluation/README.md](../evaluation/README.md) has the commands for ordinary questions, and `python evaluation/index.py --help` has those for the Artificial Analysis index. For learning, `evaluation/ordinary.py course`, `ask --tell` and `learnt` ask the same course with every outcome told and with none. Always give `--url http://127.0.0.1:8714`, because the programs assume another port than the one EIC starts on.

Seeds 1, 7, 8, 10 to 25, 31, 41, 51, 61, 62, 71, 72 and 81 were used for drawing. A new seed brings some of the old questions back, so compare what you draw with `question` in [records/requests.csv](records/requests.csv). Of the 300 public questions of AA-Omniscience, the 60 that `index.py draw --sample 60 --seed 1` gives are practice material. The other 240 were never asked. Keep them for the end, like the 48 research tasks that [research_tasks.json](../evaluation/research_tasks.json) lists as final.

All questions asked with `ordinary.py` so far came from the half marked `development`. The half marked `final` was drawn once, 110 questions, and never opened or asked. Leave it so until the code is finished, and put no more questions or answers into this repository.

## What is not in this repository

| What | Why | How to get it |
| --- | --- | --- |
| The language model, 9.1 GB | too big | the first start fetches it |
| The library, 44 GB | too big | the README names the files, and `evaluation/make_library.py` makes the fourth |
| The practice questions and their answers | published, they would spoil the tests they come from. About thirty single ones are quoted all the same, some with the right answer, in REPORT.md, `test_eic_sources.py`, `test_eic_thinking.py` and `test_ordinary.py`. They are used up and must not be counted as new | `evaluation/ordinary.py draw` and `evaluation/index.py draw` |
| EIC's memory of its 303 requests | it holds those questions and answers | the owner has it as a file, `EIC_memory_2026-12-26.zip`. [records](records) has everything but the words |
| Raw outputs of single probes, and the rule written before each | too many, and full of those questions | their results stand in REPORT.md and ENGINEERING.md |
| The two Terminal-Bench tests | never attached | [terminal-bench](https://github.com/harbor-framework/terminal-bench) and [terminal-bench-science](https://github.com/harbor-framework/terminal-bench-science) |
| The 60 research tasks | big, and public | [ASI-Bench-seed31415](https://huggingface.co/datasets/Apexintelligence-AI/ASI-Bench-seed31415), revision `0fa1421` |
| The two public GDP.pdf tasks | for evaluation only | [surgeai/GDP.pdf-v1.1](https://huggingface.co/datasets/surgeai/GDP.pdf-v1.1), revision `48e4890` |

## What only the owner can give

- **The flowmap.** The architectural diagram governs the design, and the builder never had the picture. 19 of the 28 connections in the code are guesses.
- **Which language model EIC runs on:** a stronger one behind a key of the owner's, which could also read charts but means that requests leave the machine; the small one of today; or a bigger one on a machine with a graphics card.
- **How EIC reaches facts that its books do not hold:** a contact address for the online encyclopedia, a key for a search service, a bigger library, or as it is.
- **The owner's ontology agent**, `BCSO_UBSRL_Standard_AI_Agent_v1.0.zip`, which [the crosswalk](../../03_Data/Domain_Source_Crosswalk.csv) names and which is not included.
