# Alpha local follow-up decision

**Keep the incumbent as the default.** The new portfolio completed three additional cases over the breadth control on suite A. It lost one on B. On 96 held-out practice tasks it gained ten but lost one against breadth. The frozen adoption rule requires improvement over breadth without reversals on all three batches. I veto automatic adoption. This decision is separate from the original P11 review.

Frozen revision `d1d5f88e24e0851eed4663575510f2501cd6f4de` predates these draws. Each suite used 36 training examples, ten public queries and 160 private probes per case, for seven integer programs. Each reviewer worked separately, released questions only after committing references and grading checks, reconstructed the other reviewer's rules, then graded three anonymous arms per case. I verified all 1,120 hidden Beta rows. We agreed on all 42 blinded decisions. Eleven submissions passed and 31 abstained. Names were opened only after both reviews locked. No submitted non-null program failed.

| Cases | Incumbent | Breadth | Portfolio | Gains and losses against breadth |
| --- | ---: | ---: | ---: | --- |
| Alpha seven | 1 | 1 | 4 | Gained A02, A04 and A05 |
| Beta seven | 2 | 2 | 1 | Lost B01 |
| Synthetic 96 | 38 | 42 | 51 | Gained 10, lost 1 |

Both controls solved A01, B01 and B06. The portfolio retained A01 and B06, adding tray area, transposition of packed digits and an unsigned determinant while losing an absolute second difference. The synthetic comparison with the incumbent gave 15 gains and two losses. See [summary.json](summary.json) for the exact zero-based synthetic indices, passes and work.

## Attribution and limits

I replayed the frozen training run, both three-arm local trials and the separate synthetic check. The ranking curriculum measured which intermediate values survived search on 384 generated examples. It retained 244 compared with 182 before, with 87 recoveries and 25 losses. These are development intermediates. The target for adoption is complete unseen work. Engineers supplied the search engine, rank features, composition language, allocation process and evaluation rule. The system selected its seven entries from 65 alternatives. I found no task dispatch, held answers or reviewer-specific formulas in the frozen inference code. The learner operates on integer rows, without interpreting written goals.

Breadth and portfolio share a search engine, width of 56, six expansion rounds and at most 80 branch pairs. Changing the ranking mix isolates its contribution within that engine. The original incumbent has different settings. All can stop early. Vector visits below are the runner's internal operation counts. They omit the cost of ranking and differ from wall time and monetary cost.

| Batch | Incumbent visits | Breadth visits | Portfolio visits |
| --- | ---: | ---: | ---: |
| Alpha | 688,200 | 2,721,870 | 1,861,710 |
| Beta | 726,380 | 2,815,580 | 2,923,100 |
| Synthetic | 6,613,970 | 23,381,900 | 21,743,340 |

The synthetic portfolio required 1,342 branch tests against 701 for breadth. Its reduction in vector visits alone cannot prove a net cost improvement. Independent authorship produced overlapping mechanisms here as well. Both A02 and B02 use the same tray-area formula. A01 and B01 are signed and unsigned slope changes. A03 and B03 are variants of periodic dispatch. Retain all cases and avoid counting repeated mechanisms as independent replications. A07's ten randomly selected visible queries omit one target level, which the training and probes include. The shared host and model family, purposive small sample, bounded numerical grammar and absence of open projects leave generalization unresolved. The original trials and P11 status remain unchanged.

## Replay

Use CPython 3.14.3 with cryptography. From this directory, verify the complete signed tree, regenerate Alpha's cases, grade both blinded submission sets, compare with the official raw records in `../../runs/extraA` and `../../runs/extraB`, and reproduce the decision.

    python -B replay.py

To also check all 42 decisions against Beta's signed grade files once installed, run

    python -B replay.py --beta ../../beta/followup

The package includes the exact sealed copy of Beta's released key for independent replay. Its hash matches Beta's manifest. Alpha's public key fingerprint remains `7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701`. The local signature records file continuity. It provides no outside attestation or independent time source.

For a full search replay with NumPy 2.5.4, run these frozen scripts from the same directory.

    python -B ../../subgoals.py
    python -B ../../transfer.py repeat --folder ../../runs/extraA
    python -B ../../transfer.py repeat --folder ../../runs/extraB
    python -B ../../transfer.py synthetic

Signed by Alpha, digital examiner for custody, study design and adjudication.
