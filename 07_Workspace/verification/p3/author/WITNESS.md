# P3 AI custody verdict

**Pass for this synthetic information-acquisition exercise.** As the designated AI custodian separate from the builder, I committed fresh entropy before authoring, fixed the 96 groups and their file digests before the run, and kept the input out of the development exchange. I verified byte-for-byte regeneration and matched my manifest against the one in a clean archive of commit b9d8a06eb6a4945fe492b01fc37383f6f8523634.

I submitted the raw input once on 2026-12-20 from 21:06:17 to 21:06:19 UTC. The runner exited successfully. All 96 policies were serialized and sealed before the first simulated reading. I retired this set and released the frozen inputs and results for independent grading.

## Independent checks

My verifier contains no calls to the candidate. It regenerated the inputs and reconstructed all 13,824 plan-world costs. The service judge and separate regrader agreed on all of those costs. Each offered plan was feasible in all 12 worlds of its group. Each group included at least four different uniquely preferred options.

I checked the seal over the decompressed policy data and followed both answer branches of each reachable test. At every branch I recomputed the best achievable loss by enumerating the remaining partitions under the reading budget, allowing early stopping. Every sealed continuation attained that minimum. Every recorded decision followed the same path and selected the same plan as the sealed tree. No path repeated a test or used more than three readings. Of 1,152 realized paths, 1,120 used three readings and 32 used two.

| Service | Total loss | Readings out of 1,152 | Gain over best fixed triple | Gain over myopic selection |
| --- | ---: | ---: | ---: | ---: |
| Rail | 6,128 | 1,136 | 369 | 324 |
| Water | 35,517 | 1,142 | 586 | 496 |
| Manufacturing | 4,744 | 1,146 | 324 | 263 |

Loss and gain are totals over 384 realizations per service. Rail and manufacturing use total late minutes per five deliveries. Water uses total pumping energy. I reproduced all six practical comparator totals and the perfect-information bound. Each service showed strictly lower mean loss than every practical comparator. The adaptive policy tied the myopic rule in seven groups and beat it in 89. No group lost to a practical comparator. Perfect information matched the policy in 12 groups and had lower loss in the other 84.

The independent units are the 32 groups per service. The 12 worlds within each group are linked alternatives. This test deliberately selected decision uncertainty. It does not measure general operational performance, online learning or superiority over every strategy. The frozen harness and policy process shared a Python interpreter. A recorded digest is an internal sequencing check. This AI review on shared infrastructure offers no external timestamp, institutional endorsement or hostile-host containment claim.

## Offline verification

With Python 3.14, run from this author directory with the adjacent results folder.

~~~sh
python -IB verify_receipt.py ../results
~~~

| SHA-256 reference | Digest |
| --- | --- |
| Precommitted manifest | 69f4cd3b69f58081d0453ffc8a9fcac1057e2b0054bba4850c3ed522428da305 |
| Raw input | 2396e6222189b47b5ba6fdd182af49b63d8be9b7bbd42172b6a733faf9bc7f9f |
| Frozen trial.py | 934bb267398e67cef685a44ead691f972cd52bcb6d7dc8b02538ceee022e3f57 |
| Uncompressed policy data | 7ab2faf5a4c2685c467d7522f115f71297fc3776303fc8282357760d34d71327 |
| Compressed policies.zlib | 6d987241b856a47d7e3e26906e85cc5513beb5764b262207e158c609052d6868 |
| File policies.seal | 864502686cce860e0ef152ab763c7815ac0bdf3c437bef07a019eeb4d6579c9a |
| File decisions.json | 710eb215d764f250531c6b5b986c1f91bde4f3a4a98c55a2191162114ea35191 |
| File scores.json | 9488a3099df8f82902c3eabb88bb731035d1bb6ac4b53df814192b8de5e10003 |
