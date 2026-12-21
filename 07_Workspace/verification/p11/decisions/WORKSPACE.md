# Solve a decision

Open the [local workspace](../../../CONNECTIONS.md) and choose **Solve a decision** or search for `eic.decide`. Run the tool with empty fields to see the P11 decision. Select **Load example** to edit a small project and run it locally. EIC uses only the requirements, the variable domains and the retained search policy. It needs no model session.

## Try it

In **Project or change**, paste a JSON object or attach it as a file.

```json
{
  "context": "A gallery has ten display bays. Choose counts of prints, studies and mosaics.",
  "domains": {
    "prints": [0,1,2,3,4],
    "studies": [0,1,2,3,4],
    "mosaics": [0,1,2,3]
  },
  "goal": "Require prints + studies + 2*mosaics <= 10.\nRequire prints >= 1.\nRequire studies >= 1.\nMaximize 4*prints + 5*studies + 8*mosaics.\nMaximize 2*min(prints, studies)."
}
```

EIC should find 51 feasible choices. One reaches the best total of 52 with four prints, four studies and one mosaic.

Select **Add evidence**. Enter a change without repeating the original data.

```json
{
  "context": "The gallery now needs at least two mosaics.",
  "goal": "Require mosaics >= 2."
}
```

The second result has 19 feasible choices. Three prints, three studies and two mosaics earn 49. **Original decision** opens the earlier record. A change always starts from the original run in the same project and adds to its requirements. To change the options or remove a requirement, start a new project.

## What the tool understands

Put every operative condition in `goal`. Context is descriptive only. Choose names and finite lists in `domains`. Each line must have one sentence ending in a period. `Require` keeps combinations where the expression is true, `Forbid` rules them out. Every `Maximize` or `Minimize` line adds to one total. Use a single direction. The [input contract](CONTRACT.md) lists supported expressions and sizes.

The solution is exact for the stated choices. With zero feasible combinations, the witness and best total are empty. A capacity error means EIC could not finish within its limits. These outcomes are different. Recheck requirements and units in a real application.

## How EIC works

EIC converts each sentence into a calculation over just the variables it mentions. It then considers eliminating one choice at a time. It forecasts the table sizes for two calculation orders and chooses the cheaper valid plan. Each resulting row carries the number of feasible alternatives, the best total and its multiplicity. EIC reconstructs a full witness and checks the original sentences directly.

After a change, EIC reuses a partial result only when the variable schema, direction and full dependency tree still match. A saved run stores the request, counts, chosen steps and result. Reopening a decision rebuilds its original working tables before evaluating a change. **Reused** refers only to work in the changed stage. All figures describe this finite problem, with no inference about unexpressed requirements.

**Adaptive** is the default. If a full table is too large, EIC switches to combining compatible partial choices in batches. The original limits still apply to the first method. The [recovery procedure](CAPACITY.md) has its own limits and can also refuse a project. Select **Dense** to run only the original method. Revisions retain their original method. If the reviewed recovery record is missing or changed, the workspace holds the adaptive run.
