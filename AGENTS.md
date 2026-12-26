# For whoever works on this repository with an agent

EIC, the system under construction, lives in `07_Workspace` on the branch `claude/epic-albattani-755cdk`. `main` holds an older version.

Read [07_Workspace/handoff/START_HERE.md](07_Workspace/handoff/START_HERE.md) first. It says where EIC stands, what is broken, what the owner wants first, how to start, test and measure it, and what is not in this repository.

- A part counts as working once it has worked on a real request that came in through `eic.request`. Passing the tests in `07_Workspace/tests` is not enough.
- Do not write answers, reasoning sequences or strategies for known tests into EIC.
- Do not put questions or answers of public tests into this repository, and do not open what `evaluation/ordinary.py draw --half final` draws before the final trial.
- Say what was measured, with the failures, and leave out what was not.
