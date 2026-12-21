# Try a reviewed formula or investigate your own data

Open the [local workspace](http://127.0.0.1:8714/) and choose **Investigate a formula**. Follow the [setup guide](../../CONNECTIONS.md) if the server is stopped. Each run stays in the selected project's memory.

## Inspect the reviewed experiments

Leave measurements blank and run the study. The workspace checks both signed packages, shows all five submissions and explains why hydrology stopped before submission. Expand **Formula and failure conditions** for the exact constants and operations. The single input is called `x`. Each step can refer to earlier values. The last row gives the output.

Enter `1` under **Optional test input** to run all three approved graphs and compare them to numerical references. Out-of-range formulas are skipped. No rejected graph is used for the calculation. The comparison is local and does not contribute to the independent evidence.

| Approved formula | Input | Output | Example at 1 |
| --- | --- | --- | ---: |
| A2 | Sérsic index from 0.1 to 10 | Dimensionless Sérsic coefficient | 1.6783469894 |
| C1 | Activation input from −8 to 8 | GELU value | 0.8413446931 |
| E1 | Dimensionless frequency parameter ω²h/g from 0.0001 to 2π | Wavenumber times depth | 1.1996786719 |

For batch evaluation run Python from `07_Workspace` after installing `requirements-native.txt`. Load the signed expressions once and call them on scalars or arrays. Inputs outside the approved range raise an error. The [results](RESULTS.md) explain the binary64 limit, single-precision regressions and negative-tail behavior.

```python
from bridge.continuum.discovery_skill import kernels

formula = kernels()
print(formula["A2"]([0.5, 1.0, 4.0]))
print(formula["C1"]([-2.0, 0.0, 2.0]))
print(formula["E1"]([0.2, 1.0, 5.0]))
```

## Run a fresh investigation

Leave the optional test input empty. Attach one CSV with headers `x,y` or `x,y,w`. Provide 72 to 512 distinct positive inputs, one numeric output per input and optional positive error weights. Weights default to one. Inputs and weights must be between 10⁻⁹ and 10⁹. Output magnitude must be at most 10⁹.

EIC sorts by input and partitions each block of six by position. The first, third and sixth points screen structures, the second refines parameters, and the fourth ranks the finalists. The fifth point stays hidden from every search and selection step. Each error is the absolute discrepancy times its weight. The predicted ceiling uses 1.02 times the largest ranking error plus 10⁻¹². A single larger withheld error defeats that prediction. A good result on these interleaved samples supports interpolation on this data only.

The local search uses a smaller budget of 14 operations, six constants and two unary calls. It uses the same expression graph, fitting engine, counterexample search and selection procedure. The registered studies used larger budgets and additional structural mutations. A local run never grants a discovery credit. A new scientific claim would need its own prior-art search, strong independent baselines, preregistered tests and replication.

Open **Evidence log** to check the saved graph, measurement source digest, prediction and largest withheld error. Measurements persist in the local project. Reusing a file does not create fresh evidence.
