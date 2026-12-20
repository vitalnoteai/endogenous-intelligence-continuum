# Examination 01 · Fixed before candidate development

Three separate AI examiners work in the same environment as the developer. The transfer and adaptation examiners each archived the [original implementation](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/d70e8e14ab050c483cdae46daaf9c58056285e39), created their own synthetic tasks and committed to the hashes below before reporting development results. The reliability examiner has a separate adversarial testing role. Separation is procedural. This exercise supplies engineering evidence. Independent human replication remains open.

Each input contains a numeric query and an ordered list of symbol, setting and size triples. The candidate receives only the input array. Return one observed symbol per case, in order. The developer can use 1,000 labeled development examples. Keep the 1,200 final examples and keys with the examiners until the candidate is frozen. Each examiner scores the frozen candidate once. Publish failures and successes. Retire the suite to regression testing after revealing the keys.

## Transfer

Two independent sets of 400 cases each, equally divided among four task families. Compare exact accuracy with frozen EIC. Count invalid answers as misses and reject malformed batches. Require a positive paired gain and a two-sided exact McNemar p-value below 0.05. Also report pooled plurality, exact-setting plurality with pooled fallback, and last observation. Break vote ties by recency.

| File | Committed SHA-256 |
| --- | --- |
| commit.json | 18fd76e7e19124a99e379d2ef30fdb1511ab0bd15f07cb4ab924166761583cc9 |
| spec.md | aa39e24c954906b186b4ec5473eb69395ed18e881999c7c699bfe08d4f941da1 |
| generate.py | 98c4e53820efdbe0a9537a583d1e4aedd423df8e73b3bbdb81cf5dab9aec2f6a |
| lineages.json | 0043f8fac9b5095d0ef8db20c6bfc334ca9c6a47077dfbec6e8e1b47a68eb09a |
| final.inputs.json | 5c1b5a5da68568ad300e945b7f06a49f338b4ec763463e4efdcca1bcb720166b |
| final.key.json | 2f95055fa537d9c2e5f1fafe7aa3260f4f95ab4d1249f217155ca5f0701dde42 |
| score.py | dea5d4ce7b83c409709ca3c83060fa16495b946a4723ad2fc5d5c3d33dc0d446 |
| predict.py | bb17d7f9cc61f838c6e7346a31f050db917dd31d0dea3a3eb2d171cdf30f0269 |
| development.json | 9fd6660a3a43c57396cf1e80120ffb0a0db2221b3bacf7d9d9a02eb924f5d663 |

## Adaptation

Five equally weighted families with 120 development cases and 160 final cases each. Require valid outputs throughout, overall accuracy of at least 74%, a gain of at least 7 percentage points over the best fixed reference overall and a one-sided exact McNemar p-value at most 0.01 against frozen EIC. Require at least 90% on the stationary control, at most 4 percentage points behind the strongest reference in any family and a gain of at least 10 points over the best family reference in at least two changing families. Use the same four references and tie rule as transfer.

| Material | Committed SHA-256 |
| --- | --- |
| Final | 083691dbcc58ca8265e4418acfa2794dcf0cd2a598d8a787c0b0232691b3c404 |
| Scorer | 3f29376e624c0a03b40d2415060a765507f1c86d4c04da31760d117da5cbacc6 |
| Generator | 8e63d193f1a01a0f8155e1aa0b4c15cc6ff5519e901eff088d0204ccd85a6a7c |
| Development | 0429fc6c1efb95b16dccbbec4143e7b5c213ec442a0e12032beb3ccfd195f307 |

## Reliability

The frozen test_language_reliability.py has SHA-256 b3b97e5ec32d6033b20af831a93c95457d0b99e26324fd55de5195f270fe4236.

Challenge weak evidence, score ties, malformed predictions and outcomes, bounds on arithmetic, withdrawal and consistency of the released program with sealed results. A malformed control must never turn a tie into a win. Replay both previously published studies after repairs. Report the distribution of improvement across the original profiles separately from the synthetic exams.
