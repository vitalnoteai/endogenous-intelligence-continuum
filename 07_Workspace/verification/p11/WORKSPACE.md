# Test an autonomous repair

Start the [local workspace](../../CONNECTIONS.md). In search, choose **Test an autonomous repair** or enter `eic.repair`. Leave **New integer observations** empty to see the [comparison](RESULTS.md). Expand a task to inspect the written goal, assisted answer and assessment. **Evidence log** opens the stored record.

## Try a new calculation

Choose **Consensus** in **Local search**, then paste this example or attach a JSON file.

```json
{
  "train": [[-3,10],[-2,5],[-1,2],[0,1],[1,2],[2,5],[3,10]],
  "test": [[4],[5]],
  "draft": {
    "program": ["+",["*","x0","x0"],1],
    "predictions": [16,26]
  }
}
```

The draft's program fits all seven examples. Executing it gives 17 and 26. The evidence shows that the listed predictions were inconsistent, the program stayed unchanged and EIC replaced the first prediction. Remove the entire `draft` field to ask EIC to search from the examples alone.

Use four to 64 training rows with one to five input integers and a final target. Use one to 32 query rows of inputs only. Rows must have consistent widths. All integers must have magnitude at most 100 million. The [interpreter](../../bridge/continuum/self_repair/language.py) accepts only its small integer expression language. Input names start with `x0`. The result includes the expression, predictions and evidence of each attempt. Several programs can agree on every training row. Always check new measurements before relying on a prediction.

## Choose a local search

| Setting | What it does |
| --- | --- |
| Recovery | Default. Tries up to three short searches in the order EIC selected. |
| Single | Uses only the first retained ranking on the narrow search. |
| Original | Uses the earliest absolute closeness ranking on the narrow search. |
| Wide | Retains more possibilities in one pass with the learned ranking. |
| Breadth | Uses the earlier learned ranking with six rounds and a width of 56. |
| Portfolio | Uses EIC's learned mix of priorities under the same limits as Breadth. It improved one reviewer suite and regressed on the other. |
| Consensus | Runs Breadth first. On abstention it runs two other searches. Both must fit all training rows and agree on every prediction to release a retry. This preserves even a wrong initial fit. |

These settings control the local learner. If you supply a draft, a separate verifier can repair or select it even when local search finds nothing. Compare `selected` and `local_agreement` in **Checks and edits**. Omit the draft to evaluate local search alone. The workspace stores each trial in its project. A new table never rewrites the registered studies.

## Repeat the experiments

The [offline replay](RESULTS.md#reproduce-the-evidence) retrains the local policies from their recorded random seeds. It requires the repository's Git history. The workspace itself uses the stored learned state and works without a provider or a live model session.
