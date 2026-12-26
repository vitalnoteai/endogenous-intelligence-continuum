# Start here

This is the state of EIC on 26 December 2026, for whoever goes on with it. Building stopped on the owner's order, after an audit of everything that had been built and tested.

The current system is on the branch `claude/epic-albattani-755cdk`, in `07_Workspace`. `main` still holds the older system that this branch replaces.

**Where it stands:** on 90 new questions EIC got 69 right, and the small language model inside it got 62 alone, a gap that chance can explain (p = 0.059). Its core, learning that changes what it does next, does not work. It is not superintelligent, and it is not for decisions about patients.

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
| [tests](../tests) | The builder's own tests |
| [evaluation](../evaluation) | Drawing outside questions, asking them, scoring them, comparing with the model alone |
| [unfinished](unfinished) | Two pieces of code that are written and not yet proven, as patches |
| [records](records) | What EIC did with its 303 practice requests, without the words of any question, and a program that works the audit's figures out from it |
| [machine_jobs](machine_jobs) | Four small jobs in a machine with tests, for the kinds of work EIC was never tried on |

## Start it

[README.md](../README.md) has the steps. The measurements were made like this:

- **Machine:** Linux, four processor cores, 13.4 GB of memory, no graphics card, Python 3.13.
- **Language model:** `MiniCPM5-15B-A2.5B-Q4_K_M.gguf`, 9.1 GB, from [openbmb/MiniCPM5-15B-A2.5B-GGUF](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF).
- **What runs it:** `llama-server` of llama.cpp 1.2.0, compiled on that machine. Older versions do not know this model. The command: `llama-server -m <model> --port 8820 -t 3 -c 32768 -np 2 --jinja --cache-ram 2500 -b 2048 --spec-type ngram-map-k --spec-ngram-map-k-size-n 12 --spec-ngram-map-k-size-m 24`
- **EIC:** `EIC_MODEL_URL` pointed at that server, `EIC_WORKERS=2`, `EIC_SEED=none`, `OPENBLAS_NUM_THREADS=1`, and `EIC_LIBRARY` at a folder with four books, 42 GB, named in the README.
- **A setting not to copy:** most runs had `EIC_STUDY_SECONDS=0`, which switches EIC's own study off. That is one of the faults.

On a machine with less than about 16 GB the language model and EIC's searches can fill the memory together. That crash is not mended (fault 11).

## Test it

In `07_Workspace`, without a language model:

```bash
EIC_MODEL_URL=none EIC_SEED=none OPENBLAS_NUM_THREADS=1 python -B -W ignore -m unittest discover -s tests -p "test_eic_*.py"
```

The builder's set was these files and `test_index.py`, `test_baseline.py` and `test_ordinary.py`: 681 tests, 0 failed, on the code of `9f572b6`. They show that parts do what the builder meant. They do not show that EIC does what the owner asked for.

## Measure it

[evaluation/README.md](../evaluation/README.md) has the commands for ordinary questions, and `python evaluation/index.py --help` has those for the Artificial Analysis index. For learning, `evaluation/ordinary.py course`, `ask --tell` and `learnt` ask the same course with every outcome told and with none. Always give `--url http://127.0.0.1:8714`, because the programs assume another port than the one EIC starts on.

All questions asked with `ordinary.py` so far came from the half marked `development`. The half marked `final` was drawn once, 110 questions, and never opened or asked. Leave it so until the code is finished, and put no more questions or answers into this repository.

## What is not in this repository

| What | Why | How to get it |
| --- | --- | --- |
| The language model, 9.1 GB | too big | the first start fetches it |
| The library, 42 GB | too big | the README names the files, and `evaluation/make_library.py` makes the fourth |
| The practice questions and their answers | published, they would spoil the tests they come from. About thirty single ones are quoted all the same, some with the right answer, in REPORT.md, `test_eic_sources.py`, `test_eic_thinking.py` and `test_ordinary.py`. They are used up and must not be counted as new | `evaluation/ordinary.py draw` and `evaluation/index.py draw` |
| EIC's memory of its 303 requests | it holds those questions and answers | [records](records) has everything but the words. EIC starts with an empty memory |
| Raw outputs of single probes | too many, and full of those questions | their results stand in REPORT.md and ENGINEERING.md |
| The two Terminal-Bench tests | never attached | [terminal-bench](https://github.com/harbor-framework/terminal-bench) and [terminal-bench-science](https://github.com/harbor-framework/terminal-bench-science) |
| The two public GDP.pdf tasks | for evaluation only | [surgeai/GDP.pdf-v1.1](https://huggingface.co/datasets/surgeai/GDP.pdf-v1.1), revision `48e4890` |

## What only the owner can give

- **The flowmap.** The architectural diagram governs the design, and the builder never had the picture. 19 of the 28 connections in the code are guesses.
- **Which language model EIC runs on:** a stronger one behind a key of the owner's, which could also read charts but means that requests leave the machine; the small one of today; or a bigger one on a machine with a graphics card.
- **How EIC reaches facts that its books do not hold:** a contact address for the online encyclopedia, a key for a search service, a bigger library, or as it is.
- **The owner's ontology agent**, `BCSO_UBSRL_Standard_AI_Agent_v1.0.zip`, which [the crosswalk](../../03_Data/Domain_Source_Crosswalk.csv) names and which is not included.
