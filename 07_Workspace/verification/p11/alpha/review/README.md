# Alpha decision on P11

**Veto advancement. Accept the two internal diagnostic records.** On frozen revision `5deba5343adf04d87201cfe639c4f4cbbc91b307`, model-assisted EIC, both direct model sessions and their three-session panel each delivered 28 of 28 accepted answers. Every area tied. No case shows a win against either direct model or the panel. The pilot cannot establish broad superiority. I also veto a claim that the original learned ranking improved either suite as a whole.

I independently authored A and graded B from its public specification using separate algorithms. I signed my independent cross-grader before receiving B's key or submissions. All 14 B references, including the 896 hidden probes, passed. Beta independently cross-graded A. Our blinded comparisons agreed on 196 of 196 decisions. These are seven related arms on 28 problems, with one lineage per suite, track and area. No item was removed. The one pre-release feasibility amendment is preserved in [the Alpha case record](sealed/README.md).

## What changed

| Delivered work | A structured | A open | B structured | B open |
| --- | ---: | ---: | ---: | ---: |
| Direct gpt-6.3-astra | 7 | 7 | 7 | 7 |
| Direct gpt-6.2-astra | 7 | 7 | 7 | 7 |
| AI panel sharing those two runs | 7 | 7 | 7 | 7 |
| EIC draft from a separate gpt-6.3-astra session | 7 | 7 | 6 | 7 |
| EIC after revision | 7 | 7 | 7 | 7 |
| Local parent alone | 1 | 0 | 1 | 0 |
| Local learned ranking alone | 1 | 0 | 1 | 0 |

Every structured final EIC program is the original draft program. No expression edits were selected. Re-executing the unaltered draft accounts for the sole changed submission, B03. For the sixth test input [0,19,3,14,10], readiness at 19 falls inside the closure from 14 through just before 24. Three uninterrupted ticks then finish at 27. Both the proposal and model review listed 22. The local verifier recomputed 27. Both direct models and the panel already supplied 27. The mechanism corrected a transcription or calculation inconsistency. It provides no evidence that the learned ranking caused this gain. The open-track model review preserved all 14 proposal answers. The local arms abstained on every open task by design. No local verification of those model-generated open answers occurred inside EIC.

I reproduced the original search training with `train.py` and checked the complete deliveries, prompt digests and repair traces with the coordinator's offline `receipts.py`. The code inspected for that frozen candidate uses public rows and a generic operation grammar. I found no case names, answer lookup or task-specific dispatch in its numerical learner. Engineers provided the grammar, scoring features, policy search and adoption test. EIC composed and selected the maximum of exact match rate and reciprocal tree size among 26 ranking rules. The parent scored 12 of 64 development tasks. The chosen rule scored 22. In the next 160 self-generated practice cases, scores rose from 39 to 49, with 16 gains and six losses. Those 160 cases influenced retention. They are separate from reviewer cases.

On the original blind comparisons the parent solved A04 and B03. The retained ranking solved A05 and B03, a gain on A05 and a loss on A04. Equal nominal search settings allow this narrow comparison. The local attempt on B02 matched all training rows but only six of nine unseen rows and 51 of 128 hidden probes. On B06 it matched all training and test rows but only 117 of 128 hidden probes. Both failed. The stored parent is recoverable. The adverse result blocks transferring the practice gain to these assignments. Any later schedule or recovery experiment needs its own comparison and cannot replace these observations.

## Time, costs and scope

The trial used requested subscription identifiers, with no independent server weight attestation. Calls supplied separate direct proposals. The panel depended on both direct answers and a third synthesis. The model-assisted arm used a fresh proposal, local checks and optional model review. I verified the hashes against the recorded outputs and compared the response order with the registered dependencies. All 19 recorded sessions returned. The common 360-second cap covered every delivered arm per seven-case bundle, including its dependencies. Each local pair shared one recorded end time. The longest bundle was about 121.59 seconds. See [audit.json](audit.json) for dependent session totals, wall times, token counts and case records. Shared calls appear in each dependent arm and must be counted once when totaling the actual study.

This is a same-deadline comparison. It excludes common intake, setup, offline training, reviewer time and final serialization. It does not establish equal end-to-end resources or total cost. Subscription prices per request, the full labor and compute ledger, eligible human expert teams, normal expert tools and independent billing were unavailable. The accessible AI panel shares drafts with the two direct models. Its sessions cannot substitute for human expertise or a separate model population.

The signed locks attest file continuity on this host. Masked slots hid named identities until both reviews were locked. Repeated null patterns made some roles recognizable. The reviewers share a platform, host, service and coordinator. Session tool counts are available, with no full command transcripts to prove read isolation. No independent institutional custodian or trusted clock witnessed the work.

The two authors converged on the same layout formula in A02 and B02 and related serpentine address calculations in A04 and B04. A10 and B10 share robust print scheduling, with different information and timing constraints. The photometry and typesetting cases also share subject matter. Distinctly written suites do not give two independent replications of every mechanism. Research cases are short retrospective tasks. Neither suite measures sustained operation over time.

The planned 224 cells cover two suites, seven areas, two tracks, two resource regimes and four comparator slots including the absent expert team. The paired simultaneous 95% bounds span [−1,1] throughout. With purposive sampling and one lineage per observed cell, the data cannot establish a population advantage. The provisional margin of more than 10 percentage points requires domain validation and was missed even descriptively. The matched-total-cost and human comparisons remain open. The results provide no P11 pass, priority finding or external certification.

## Reproduce

Use CPython 3.14.3 and cryptography. From this folder the first two commands verify Alpha's complete handoff and compare it with both raw run directories. No network, model session or host code from an entrant is needed.

    python -B replay.py
    python -B audit.py

To compare against Beta's released evidence after both handoffs have been installed, also run

    python -B compare.py ../../beta/review/blind/A/grades.json ../../beta/review/blind/B/grades.json
    python -B blindB/check.py ../../beta/review/private/key.json

For a separate coordinator replay use NumPy 2.5.4 and a Git checkout containing the frozen commits. From this same directory run

    python -B ../../train.py
    python -B ../../receipts.py ../../runs/A ../../runs/B

The original registration in registration0, its pre-draw limit correction, the signed release, the exact case generator and oracle in sealed, the pre-key independent grader in adjudication, and the signed blindA and blindB decisions are included here. The final signature binds this report, replay code and records. Pin the SHA-256 of the raw Ed25519 public key to `7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701`. Preserve exact bytes, including line endings. No signing secret is included.

Signed by Alpha in the role of digital examiner for custody, study design and adjudication.
