# Language expansion and prospective evaluation

This protocol fixes the comparison before gathering its first fresh results. The task is to predict the direction of a **new** reference–probe difference at each of 101 registered endpoints. Forecasts use earlier observations and the intended contrast. The [native adapters](NATIVE.md) determine which interventions exist. No new control is selected by looking at a replication outcome.

## Primary test

A run starts from a fresh project or the project's last qualified library. The first evaluation uses a new project. It takes 18 development pairs per profile, then **three consecutive blocks**. Each block supplies 12 additional observations per profile as anchors and 12 independent replications of those settings. That makes 2,700 pairs, 5,400 model executions and 3,636 scored predictions across 30 profiles in 28 kernel groups.

- The 18 adjustable profiles use balanced, shuffled strengths of 0.5, 1 and 1.5. The twelve fixed contrasts keep their registered intervention. Draw a different seed for each pair.
- Learn only from the development pairs and earlier blocks' anchors. Within a block, each prediction may additionally see its own anchor. No other anchor from that block enters that prediction. Record the learned operators, programs and every forecast before drawing any replication seeds for the block. Replication outcomes never become training rows, including in later blocks.
- Run the previous EIC [stream search](bridge/continuum/native/methods.py) on the last three development observations plus the anchor, with the preceding four as the previous episode. Keep shared kernels together in its four validation folds. Also predict the anchor's direction unchanged. These are the two primary controls.
- The learned method must strictly exceed **both** controls in **each** block on total correct predictions and mean per-profile accuracy. Abstentions count as misses. A missing result, partial block, tie on a primary measure or failed integrity check prevents qualification. Report all blocks in order. No best-window selection or retry of a finished test.
- Also report average accuracy across 28 kernel groups, pooled plurality, plurality at the requested setting, the same induction procedure starting from its base language and the initial learned program held fixed. Break plurality ties by the most recent matching observation. Report each profile separately, including losses and ties.

A pass establishes a repeated advantage under this particular protocol. It does not imply improvement on each individual domain, superiority to all controls, a rising score at every step or transfer to field conditions. Several profiles have deterministic endpoints. Endpoints and trials sharing inputs are correlated. The comparison with a fresh base language tests how much the retained vocabulary contributed beyond the additional history available to both methods.

## Decision and audit

Only a fully qualified run may publish a library in project memory. On later runs the saved program must also be beaten in aggregate before replacement. The saved library carries definitions and a program. It carries no measured response table. Withdrawal invalidates dependent uses. Project history retains the original records, measurements, controls, seed assignments and evidence of forecast order.
