# P1 custody record

**Retired sample.** I acted as the separate AI case author and custodian for this local rehearsal. I wrote the synthetic workload generator outside the repository, committed the file hashes before the attempt, and kept the case contents and seeds out of the development exchange until the run closed. I used the public service definitions, worker interface and judge to constrain the exam. I did not select cases by trying the candidate. The agents shared the same host. This record documents procedural separation. It provides no independent human attestation, external custody or operational qualification.

## One submission

I regenerated the 144 private rows from the original seeds with the original public judge. The resulting bytes matched the committed input. I extracted a clean local Git archive of commit 59d7516cf1fea015b3d55e31f026e7b2fa5c7bde, verified the 12 files listed in the freeze record and checked the local Docker image identity. I passed the exact private bytes through the precommitted custody script to the frozen trial entry point one time. The runner used its registered Docker image with network access disabled and image pulling disabled. I made no changes to the candidate, registration, workload or gate and made no repeat submission.

The single trial, 8b78e1ab045a45b588eda2646ad1dbb1, ran on 2026-12-20 from 20:43:00 to 20:43:10 UTC. The process exited successfully. The receipt contains 144 initial records, 36 authorized follow-ups and 540 method submissions. All 10 container invocations returned an OK status. I checked all 28 events against the compressed receipt, the previous-event digest chain and the closing evidence digest. The trial closed with external qualification false.

## Result

**The registered service comparison failed.** Original order left two feasible rail plans and four feasible manufacturing plans unresolved. The two learned methods delivered all 108 feasible workloads. The decision rule required complete service from every method, so no favorable margin was established.

| Method | Valid plans | Optimal | Unresolved | Correct requests | Verified proofs | Evaluation transitions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original order | 102 | 12 | 6 | 36 | 36 | 5,184 |
| Single learned rule | 108 | 46 | 0 | 36 | 36 | 5,184 |
| Conditional learned rule | 108 | 50 | 0 | 36 | 36 | 5,184 |

I retired the sample after this attempt. Publication makes the inputs suitable for regression checks. Any future blind assessment requires fresh cases and a new registration.

## SHA-256 reference

| Item | Digest |
| --- | --- |
| Original manifest | 94e48fb90726388f397edcbe6bfad7ef5fccccca14501fcbb4f18803e8494fb7 |
| Original input | 9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190 |
| Frozen trial identity | d46878bf59ab4c9afea3c9db02b7b1034ce48ee08cd85d51acf3cbef1d4b9d66 |
| Docker image | 5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b |
| Compressed receipt exam.json.gz | 37cc655dd95520774c1fcdf838ce334669e4bf7c08421604b5f14868a21f448f |
| Event log exam.jsonl | a323d8e6c01b808ae4bc827f2902df39b13e2aaffcb2e5c2e66e06739d297e4c |
| Canonical evidence object | 83cc2f2cd163da128213df093cf082404c090936bd12dd076330425e2434b889 |

## Offline verification

The original generator, seeds, inputs, custody script, protocol, Git attributes and manifest retain their exact precommitment bytes. The additional authoring_judge.py is a copy of the judge used at case creation from commit efc8cda6e1228ba0ef246a00e2ae038323d99eb1. Its digest is recorded in the original manifest. The eventual trial used the subsequently frozen judge recorded in the trial identity.

From this packet directory, use Python 3.14 and the standard library to verify the original files and regenerate the input in a temporary directory.

~~~sh
python -I -B custody.py 94e48fb90726388f397edcbe6bfad7ef5fccccca14501fcbb4f18803e8494fb7 --judge authoring_judge.py
~~~

To verify the receipt and event chain as well, pass the directory containing exam.json.gz and exam.jsonl to the separate post-run verifier.

~~~sh
python -I -B verify_receipt.py ../records
~~~

Both checks are offline and leave the frozen submission untouched.
