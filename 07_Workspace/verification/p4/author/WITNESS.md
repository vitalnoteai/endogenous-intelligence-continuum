# P4 custody review

**Pass for custody and execution of the three registered synthetic partitions.** I served as the designated AI custodian with authority to hold the run. I verified the commitments, single-use execution, data boundaries, budgets and saved decisions. The grading reviewer separately evaluates statistical, intervention and negative-control requirements. This decision covers the custody portion of the engineering milestone.

## Before the run

I committed fresh entropy before creating the independent official and planning draws. The original generator stopped both draws on an ambiguity check before writing any inputs or answers. I excluded the confounded column layouts, recorded the corrected generator digest and retained the original entropy. The history is in each partition's protocol. All official partitions used the same corrected author. The 32-group-per-service planning pilot was separate. After the pilot and before any official results were opened, two additional draws of 64 groups per service were registered with independent entropy. All three official partitions were retained.

The independent unit is a partition, domain and group tuple. There are 192 such units per service and 576 overall. I checked exact regeneration, all 2,304 unique fits over the full expression vocabulary, 77,760 distinct graph objects, 1,152 distinct service worlds and 4,032 hidden answer bits. The independent structural audit found no ambiguity or invalid plan pair.

## Execution and evidence

At 21:16:19 UTC on 2026-12-20 I launched one attempt per partition from separate clean archive extracts of commit f9e634f2e8034fe12019e2c08f8f2e5a77a86f17. All three processes closed successfully by 21:17:11 UTC. There were no retries or replacements. Each controller received only its registered input. I released the hidden answer files after all three closed and retired the samples.

I matched the request and response digests for all 69 Docker invocations. Each partition recorded one source preparation and separate target fitting and application for each of the 11 arms. Preparation received the three source tasks. Fitting received the target examples and registered configuration. Application received the fitted policy, service losses, new graphs, probe, reading budget and target examples only for the registered distance methods. I matched these data to the sealed histories, fitted programs and decisions. No request contained the hidden scoring keys.

Each worker used a fresh container without network access or host volume mounts. The frozen runner required a read-only root, an unprivileged account, dropped capabilities, no image pulls, one CPU and 384 MiB. Records showed loopback only, UID 65534 and matching resource limits. Peak reported worker RSS was 151,428 KiB. Maximum reported worker CPU time was 4.424466 seconds. Largest recorded request and response sizes were 2,912,266 and 18,173,800 bytes. The custody summary attributes the full shared preparation CPU charge to each arm. The controller's work is separate from the worker counters.

## Decisions

Every arm submitted all 13,824 repeated decisions. I checked the two possible readings, the permitted query count and the 12 choices per reading for every group. I matched each decision to its application and every application to its fitted program. All plan-world combinations were feasible under the service judge.

| Partition | Groups | Full errors | Restored errors | Without calibration errors | Conventional errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 192 | 0 | 0 | 2,304 | 272 |
| B | 192 | 0 | 0 | 2,304 | 258 |
| C | 192 | 0 | 0 | 2,304 | 226 |
| Total | 576 | 0 | 0 | 6,912 | 756 |

These counts describe repeated measures within groups. They do not constitute 13,824 independent observations. The author deliberately selected tasks with unique solutions from a finite vocabulary. The AI reviewers share infrastructure. These are internal engineering checks with no claim of external human attestation, hostile-host security or operational qualification. The samples are now regression evidence.

## Decision seals

| Partition | SHA-256 of decisions.json |
| --- | --- |
| A | 76fc1f5f6e48dd9c2052f0f3a32ca28c35fc89606654c05cdc50437e3373593d |
| B | 58accc4e6a643ef0a787e6ce64f26c82b95376f62d1e46974c2110cfbebaeba3 |
| C | 2d5391279c516816a2ecba7038e265825d3225bcdbf436254254391086dbdf01 |

## Offline replay

Use Python 3.14.3 from this directory within the P4 evidence tree. The following command regenerates the draws, independently checks graph structure and labels, rebuilds controller message envelopes and verifies the saved receipts. It does not submit the candidate again.

~~~sh
python -IB verify_custody.py --regenerate
~~~

For a standalone packet, supply --workspace followed by the frozen 07_Workspace path and --results followed by the directory containing the A, B and C results. The source extraction uses Python's AST formatting, so use the recorded Python version. Omit --regenerate to check saved input and result bindings only. Individual manifest digests and the model kernel fingerprint are pinned in the verifier.
