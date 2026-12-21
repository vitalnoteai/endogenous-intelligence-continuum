# Recovery follow-up

The first learner proposed a new ranking function. It solved 49 of 160 tasks in a new practice batch, up from 39. Six prior successes failed and 16 misses became successes. The failures remain in [the original record](policy.json). This follow-up is an engineering experiment after the [blind candidate](RUN_CARD.md) was frozen. Its results cannot alter those trials. No reviewer questions, grades or comparator drafts are used.

The [learner](../../bridge/continuum/self_repair/fallback.py) retires the entire 160-task batch for development, classifies abstentions separately from misleading fits, and tests complementary orders of its own earlier ranking rules. The engineer provided a language for composing up to three searches. EIC chooses the actual schedule by completed cases, then fewer visited expressions, then fewer stages. Run no later stage after the first complete fit. This protects an earlier fit while potentially retaining spurious agreements on the training rows.

Freeze the [selected procedure](proposal.json) and a [new seed](confirmation.json) before any new outcomes. Use 320 new, task-independent cases. Record all cases, including disagreements and regressions. Retain the recovery schedule locally only if it gains complete solutions with zero losses versus the narrow incumbent. Keep the previous rule for rollback. Also compare against spending a similar ceiling on a wider single pass of the original ranking. No claim of a more efficient search follows from beating a narrower budget.

Every pass uses three expansion rounds. Each narrow pass retains seven candidates per round and the wide control retains 19. For up to 14 leaves, each arm requires at most 23,000 primitive vector expansions per problem. Record actual work, including unsuccessful attempts. A vector operation here acts on all example rows. The work count measures candidates considered and cannot equalize subscription, CPU and human costs.

## Outcome

EIC identified 106 unresolved searches and five misleading agreements among the 160 retired cases. It compared 325 possible schedules and chose three ranking expressions in order. The first combines training matches with program size. If it cannot find a fit, the second combines matches with output spread. The third combines size with absolute closeness. EIC used the retired data to design this schedule. Commit `ba1d8d5` froze it before [confirmation](recovery.json).

| On the same 320 fresh practice cases | Fully correct | Primitive vector expansions |
| --- | ---: | ---: |
| Single narrow search | 79 | 1,795,810 |
| EIC recovery schedule | 96 | 4,628,440 |
| Single wider search | 99 | 5,436,350 |

The schedule recovered 17 additional cases without losing any earlier narrow-search success. It used 2.58 times the work of that narrow run. Against the wider control it gained 12, lost 15 and used about 15% fewer visits. Keep the schedule as a reversible recovery option under the narrow comparison. There is no advantage in accuracy over the wider control. The exercise tests integer program search only. It cannot establish self-repair on unrestricted written work.

Reproduce both stages and the original search from the repository root.

```powershell
python -IB 07_Workspace/verification/p11/train.py
python -IB 07_Workspace/verification/p11/recovery.py propose
python -IB 07_Workspace/verification/p11/recovery.py validate
```
