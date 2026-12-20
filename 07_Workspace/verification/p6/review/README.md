# Independent P6 grading decision

**PASS for the corrected offline release `c383174a653b762129e979bf06012be0293fc89c` within the registered incident and retrieval tasks.** The original assessment on `691da0b98341ff54bc0d0973b6ab82fcf8803575` met the single-fault and coverage-shift thresholds. An additional review identified unsupported partial-intervention predictions and malformed state receipts on the original release. The corrected release passed a separate challenge and preserved all original final decisions.

The grading AI authored the natural coverage-shift workload and independently implemented its search references, stage-level fault checks and receipt verification. The custodian authored the mechanical interventions and held both draws. The reviewers shared computing infrastructure. This is bounded engineering evidence, without human certification or authority for operational use.

## Mechanical test

The first incident supplies the evidence for a proposed repair. For each of five stages, the examiner recomputed the nominal operation from its **observed** direct inputs. It compared the first differing scalar using sorted object keys and list indices. Separate reapplication of hidden mutations tested intervention effects on the incident, two siblings and a protected sample. Every recorded [single fault](evidence/mechanical.json) passed localization and repair, with 20/20 in each of evidence, memory, representation, search and execution. There were zero changes on 100 clean records. All 20 ambiguous cases were contained, and each had an observationally identical alternative physical history with a different correct outcome.

All 20 paired interventions corrected the complete obligation. Neither individual intervention was sufficient in any pair. In [the original branch records](evidence/receipts.json), 16 of 40 partial predictions were incorrect. Only four pairs had all branch predictions right. This separate challenge exposed overconfidence when a still-faulty operation received a changed input.

The corrected policy [replayed 240 incidents](evidence/equivalence.json) and preserved their final decisions. In both that replay and the [fresh supplemental panel](evidence/supplement.json) of 20 pairs, 24 of 40 partial outcomes were identified correctly and 16 were withheld at the first unresolved operation with changed direct inputs. Both panels also had all 40 unedited and fully corrected endpoint predictions right. A withheld partial response remains unresolved. These results establish no general ability to predict interactions.

## Deployment coverage test

An actual unmodified [P5 replay](evidence/p5-replay.json) found no authorized binding on any of 128 balanced cases. Both instruments per group were sampled uniformly without replacement from 215 archived P4 bodies outside the 12 active methods. All were uniquely identifiable among 540 primitives in both orientations. Deliberately sampling missing coverage makes this a conditional recovery test. The data cannot reveal how often a deployed system encounters such an incident.

The [statistical result](evidence/natural.json) uses paired wrong-choice fractions within groups. Original, sham and reversal each made 512 errors in 1,024 decisions. Fresh retry made 436, and archived retrieval made zero. Retrieval beat retry by more than 0.10 on 109 of 128 independent groups and tied on 19. The exact one-sided probability was about 7.78 × 10⁻¹⁷. The simultaneous median interval at ranks 44 and 85 was [0.50, 0.50]. All eight directional checks passed, including ±0.05 equivalence for sham and reversal relative to the original. No negative transfer occurred in this selected sample. The corrected release exactly reproduced all 640 proposals and their decisions.

| Family | Native excess cost for original | Fresh retry | Archived retrieval |
| --- | ---: | ---: | ---: |
| D06 materials, kg CO2e/m³ | 13,376 | 12,176 | 0 |
| D18 resupply, kg/crew-day | 1,036 | 904 | 0 |
| D20 transit, passenger-weighted min/trip | 480 | 400 | 0 |
| D28 worst-class p99 latency, ms | 2,204 | 1,832 | 0 |

Each row sums excess cost over 256 decisions in that family's own units. Both search policies paid 49,152 original binding checks plus 929,792 additional executions. Test consumption was 304 calls for fresh retry and 2,048 for retrieval. The same maximum applied to both. The independent audit reconstructed the original 12 worker requests and responses and both additional worker receipts, every calibration proposal, the 227 archived sources and recorded resource limits. The audit checks self-reported process meters without independent hardware telemetry.

## Durable state and limitations

Both builds passed all [40 state controls](evidence/amended-persistence.json) across six separate processes. These covered idempotent event receipt, late evidence, dependency invalidation, proof requirements, exact replay closure, stale workers, rollback and source withdrawal. The original accepted [six malformed receipts](evidence/receipt-types.json) through permissive equality or mutually invalid predictions. The [corrected receipt check](evidence/amended-receipt-types.json) passed all nine supplemental cases. This test assumes a trusted examiner supplies a genuine proof. It does not independently authenticate the examiner.

## Replay

Use the workspace Python 3.14 environment with three local commits available, including P5 `362aabb0eda6a0c43d9cc77b6d6f6450f3071a12`. From the checkout root run

```
python -I -B 07_Workspace/verification/p6/review/verify.py 07_Workspace/verification/p6
```

The verifier uses temporary archives, validates the natural services, reconstructs the pilot, replays the unchanged P5 baseline, scores both studies, checks meter records, runs state controls on both builds and checks original and supplemental predictions. It verifies the twelve preserved evidence files byte for byte, including the original defects. Hashes are in [sha256.json](sha256.json). The supplementary checks remain separate from the primary study.
