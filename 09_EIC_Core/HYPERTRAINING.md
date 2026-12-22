# Hypertraining

Follows page 8 and pages 30 to 35 of the owner's architecture (EIC-Architecture.pdf, December 22, 2026). It replaces every earlier plan
for hypertraining. The rules of each test, and what failed, are in `HYPERTRAINING_DECLARED.md`. Nothing here is evidence of
superintelligence, and no trained part is in use in EIC until the owner has released it.

## The way of every skill

| Step of page 8 | Where it is done |
| --- | --- |
| Define the gap: parent, failure, metric, gain that matters, budget | `arms.Gap`, written into the manifest of every run |
| Separate families: related examples stay together, final cases stay outside | `arms.reserve`, whole rooms and conversations in the readers; the test folder is only ever read by `judge.py` |
| Create practice from people's evidence, frozen teachers, replayable worlds | `corrections.py`, `wanted.py`, `grounded.py`, `programs.py`, `foresight.py`; teachers not connected yet |
| Four arms from one checkpoint: unaided, single source, uniform, adaptive | `arms.practise`, every discarded branch charged |
| Freeze before the outside judge gets it | `arms.freeze`, fingerprints in the declaration |
| Independent qualification without teachers | `judge.py`: own process, connections blocked, a folder is used once |
| Release with scope, older skills, the owner's approval and a way back; otherwise keep the prior version | `release.py` |

## Where each stage stands

| Stage | Practised with | Standing |
| --- | --- | --- |
| 01, 02 what a message changes | Taskmaster-1, MultiWOZ | First state not fit for use. New states await the third test |
| 01, 02, 04 words tied to what happens | ALFRED, in place of TEACh, whose files the source refuses to serve | Passed its test on rooms never seen. Candidate, not released |
| 03, 04, 08, 13 what foretells a measured quantity | UCI household power and seven other records | Three declared tests failed, the last by one case of eight. Candidate, not proposed for release |
| 06, 10, 11 methods from cases and results | Mostly Basic Python Problems, numbers only | Practice alone did not help on other problems. EIC's first round of making operations kept none, so the second test was not run |
| 09, 13 which source to practise with | The four arms | Works in development. Whether it is worth its cost is part of the third test |
| 05, 07, 12 | none yet | Not begun here. The core thread builds these stages |

## The 45 resources

Licenses as seen at their sources are in `assurance/SOURCES.csv`. All count as candidates and none is on by default.

- **Used for practice:** Taskmaster-1, Mostly Basic Python Problems, UCI household power, BGE small (as a borrowed start, compared and not kept), PyTorch.
- **Added, not in the register:** MultiWOZ 2.2 (MIT), ALFRED (MIT). Only for tests: Taskmaster-2 (CC BY 4.0), Schema-Guided Dialogue (CC BY-SA 4.0),
  UCI 275, 374, 381, 492 and 849 (CC BY 4.0), NOAA tide heights and USGS river flow (public domain).
- **Never for practice or tuning:** ARC-AGI (evaluation only) and every benchmark that the scoreboard thread has reserved.
- **Excluded:** WebLINX.
- **Tried, not usable so far:** TEACh, access refused at the source.
- **All others:** not used yet.

## Compute

The owner's graphics card (8 GB) trains a small network on 4,620 lessons in 13 to 57 seconds. On services left out it reached 0.92 bits from
a borrowed start and 0.71 from nothing. The much smaller readable state that EIC's own search built reached 1.15 on the same split, so the network is not
used for this skill.
