# Independent P3 grading decision

**PASS for the registered three-observation benchmark at `b9d8a06eb6a4945fe492b01fc37383f6f8523634`.** The owner-designated AI grading reviewer used a separate working directory and independent service equations. The submitted decisions matched the exact adaptive minimum in all 96 groups. Each service beat all six practical controls on mean loss. The input matched the committed digest.

The independent grader validated the 13,824 world and plan combinations and the observation histories of all 1,152 decisions. Every group had at least four plans that were uniquely best in some world. The candidate used 3,424 observations across all paths. Thirty-two paths used two observations and 1,120 used three. No branch exceeded the budget, repeated a sensor or contradicted a decision at an identical history.

## Loss and regret

Each number below is a mean over 32 groups. Loss is summed over each group's 12 equiprobable worlds. Regret is the excess over choosing the cheapest supplied plan with complete knowledge of the world. Gains subtract submitted loss from comparator loss.

| Service | Candidate loss | Regret | Gain over strongest fixed triple | Gain over greedy one-step loss |
| --- | ---: | ---: | ---: | ---: |
| D21 rail, late min | 191.50000 | 7.46875 | 11.53125 | 10.12500 |
| D04 pumping, kWh | 1,109.90625 | 12.84375 | 18.31250 | 15.50000 |
| D17 manufacturing, late min | 148.25000 | 4.53125 | 10.12500 | 8.21875 |

The closest practical comparator by mean loss in each service was greedy one-step loss. It tied the submission in one rail, three pumping and three manufacturing groups. The submission won all other pairings against practical controls. All 96 comparisons against the adaptive optimum were ties.

Three paths in D21 group 15 differed from the grader's canonical optimal path. After sensors 1 and 4, worlds 3, 6 and 9 remained. Stopping with plan 8 cost 85 across those worlds. Either remaining informative test also cost 85 with best decisions afterward. The submitted stopping rule attained the same optimum.

## Limits and reproduction

The result covers the supplied worlds, sensors and plans with zero observation price. The independent observational unit is a group. The arithmetic establishes performance on this finite benchmark only. A consistent transcript cannot establish that no unrecorded information was available. This was an AI engineering review on shared infrastructure, with no institutional certification.

See the [locked registration](P3_REGISTRATION.md), [complete results with group differences and hashes](report.json) and [replay instructions](README.md). Run the grader on the retired input and decisions to reproduce the report. Its SHA-256 is `0b76c0d182de7f9e0ffc33485455000793b04a802b043dcc333fa93589f5fd5c`.
