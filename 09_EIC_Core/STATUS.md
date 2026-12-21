# World rebuild, stopped 2026-12-21 about 23:10 UTC

Written on Opus 5.6. Stopped by Cody's rule after a second safety-check stop. Saved on a work branch, unfinished. Practice measurements only: no stage 0 score.

## World B, the computer service: runs
One run per cell, seed 3, repair requested one tick after the fault. Lower harm is better.

| Fault | No repair | Right repair | Wrong repairs |
| --- | ---: | ---: | ---: |
| leak | 203.1 | 5.1 | 226.1 to 231.1 |
| stuck | 166.5 | 5.1 | 179.0 to 215.1 |
| slow | 242.4 | 6.6 | 237.5 to 258.5 |
| evict | 1.8 | 6.0 | 18.3 to 26.1 |
| none (healthy) | 0.0 | - | 5.1 to 6.0 |
| surge (busy, healthy) | 0.0 | - | 3.3 to 4.2 |

Failed: "evict" is too mild. Repairing it costs more than leaving it alone, so it is not a fair fault yet.
Not done: truth-told against best-blind comparison, automated tests, repeat runs.

## World A, the hidden bleed: not built
Only the engine link (pulse_bridge/bridge.cpp) is written. It has not been compiled or run. The Pulse compile was about two thirds done. Commit c73bea4, all options on, pybind11 3.0.4 from PyPI because the GitHub download is refused here.
