# P4 induction and transfer draw

The custodian prepared two independent synthetic draws with the same author. The planning pilot has 32 groups per service. The one-use assessment has 64 groups per service. Each has a separate precommitted entropy record. Pilot results are reserved for planning variability and have no effect on the assessment. The author uses the public service laws and no learner code.

Each group includes rail, water or manufacturing tasks with two possible worlds and two legal five-action plans. The job IDs agree across worlds. Plan i costs at least one raw unit less in world i than the alternate. Separate random streams determine the latent expression, the worlds, the four training tasks and the held-out graphs.

A graph supplies three integer columns and two directed successor arrays. For a given array, apply it one to four times to the index of each node. Compare a column of the original node with a column of its resulting successor using absolute difference, multiplication, signed subtraction, strict less-than or equality. Reduce all node terms by sum, minimum or maximum. The label is the index of the higher-scoring array. True labels never use ties.

One reducer, operation and hop count are shared within each group. The three earlier tasks and the later target use four distinct ordered column pairs. Both coordinates vary across the source tasks. The author samples the 10 supported reducer-operation combinations uniformly and the hop count uniformly. The sum of signed differences loses the source column entirely. Extremes of binary predicates, and column layouts that make aggregation almost constant or confounded, are excluded from generation. The full 540-rule grammar remains in the uniqueness check.

Each task has 32 shuffled examples with balanced labels. Two independent pairs preserve all node values and reverse the link arrays and answer. The author rejects any training set for which another expression could match, including under either fixed tie convention. The independent structural audit re-evaluates all examples against the full grammar with strict labels. It also verifies all graph formats, task relationships, service margins and held-out answers.

Training graphs have 7 to 10 nodes. Later graphs have 11 to 14 nodes and a different mixture of longer connections and return edges. Rail graphs favor local progression, water graphs favor hubs and manufacturing graphs favor within-cluster links. The probe and six test objects are new. The separate key contains only the domain, group index and seven hidden bits. The test set has both labels within every group. Normal and reversed calibration regimes and presentation controls are repeated observations of the same group.

## Authoring history

The initial author digest was 8489f010418b5639db38cdccb556452195d05b4cd6433d6f12fdd5ba772b41f0. Its uniqueness guard stopped both draws before it wrote any inputs or keys. A separate synthetic check identified a near-equivalence between maximum signed and maximum absolute differences when a wide-valued column is compared with the ternary successor column. The corrected author excludes those layouts for both operations. The corrected digest was committed before regeneration with the same two entropy records. No candidate was consulted and neither draw was selected on the basis of a strategy's outcomes.

## Reproducibility after retirement

The author uses Python 3.14 and the standard library. For the official draw, run the following from this directory with a new output directory. The pilot uses its own entropy file and --groups 32.

~~~sh
python -IB author.py --entropy entropy.hex --groups 64 --out regenerated
python -IB validate.py regenerated --groups 64
~~~

The regeneration command writes an input and a separate key file. Reproduction after release provides a regression check. It cannot preserve blindness for future use.
