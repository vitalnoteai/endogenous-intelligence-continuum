# P10 · Three compact formulas passed independent AI review

EIC produced three useful numerical approximations in five investigated applications. **Both reviewers accepted the galaxy, neural-network and coastal-wave results** on the specified intervals in binary64 arithmetic. Their [signed prior-art decisions](prior/decisions.json) and [independent numerical replications](replication/README.md) agree. [Try the formulas or run a new experiment](WORKSPACE.md).

The contribution is the particular formula and its accuracy at a limited operation count. Each uses repeated squaring of a fitted ratio of polynomials. This common technique makes the results correlated. A search can miss other work. These tests cannot establish global priority, the fastest implementation, unrestricted superiority, or three independent general reasoning techniques.

## What improved

The numbers are the largest errors observed across each independent replication. The final column divides the rival maximum less 10⁻¹² by the EIC maximum plus 10⁻¹². Both reviewers required a factor of at least two, structural originality, a valid domain and the registered application checks. The best rival can differ between measures.

| Application and measure | EIC maximum | Best eligible rival | Conservative factor |
| --- | ---: | ---: | ---: |
| [Galaxy photometry · relative Sérsic constant](replication/A2-expanded.json) | 3.85121 × 10⁻¹⁰ | 5.25367 × 10⁻⁹, retired A1 | **13.60×** |
| [Galaxy photometry · relative half-light radius](replication/A2-expanded.json) | 3.89943 × 10⁻¹⁰ | 1.79750 × 10⁻⁹, fitted Lyon normalization | **4.60×** |
| [Neural-network inference · absolute GELU output](replication/C1-results.json) | 5.60933 × 10⁻⁸ | 1.45737 × 10⁻⁷, fitted Hastings | **2.60×** |
| [Coastal engineering · relative wavenumber](replication/wave-E1-results.json) | 2.72160 × 10⁻⁸ | 1.52093 × 10⁻⁷, fitted Hunt residual | **5.59×** |

The two galaxy measurements count as **one** finding. These are finite, paired comparisons with the strongest eligible methods located by the reviewers, including independently optimized controls. Direct high-precision special functions and unconstrained iterative solvers can be more accurate. Compiled speed, end-to-end application quality and physical observations were outside the tests.

## What EIC discovered

Here P and Q denote the separately learned polynomials for each expression. Subscripts give degrees. Follow the proposal links for every binary64 coefficient and the exact order of operations. The expressions use one scalar input, no branches, and no lookup tables.

### Galaxy photometry

[Proposal A2](development/A2/proposal.json) estimates the positive solution of the regularized gamma equation P(2n,b) = ½ for Sérsic index n from 0.1 to 10. It uses 26 operations, 12 distinct constants and two divisions.

`b ≈ (n + a) [P₂(a/n) / Q₈(a/n)]⁴`

The learned scale a ≈ 0.1586713917 serves in the prefactor, coordinate and denominator. The shift creates a simple zero of the rational continuation at −a that cannot be absorbed into the unshifted fourth-power family. EIC reduced both coefficient and radius errors after A1 failed. The radius test measures |(b_true / b_fit)ⁿ − 1|. [SAGA VI, Appendix A](https://doi.org/10.3847/1538-4357/ae147d) and [Lyon's median approximations](https://arxiv.org/html/2611.14429v1#S3) provided competing approaches. [The signed decision](replication/A2-decision.json) limits the result to compact numerical evaluation. No improved astronomical inference follows.

### Neural-network inference

[Proposal C1](development/C/proposal.json) estimates [GELU](https://arxiv.org/html/1606.08415v5#S2) on [−8, 8]. It uses 22 operations with nine constants, one square root and one division. Write u = √(x²).

`GELU(x) ≈ (x + (u − u [P₁(u) / Q₅(u)]⁸)) / 2`

The folded term preserves the exact real-arithmetic relation f(x) − f(−x) = x. Its affine numerator vanishes near 8.52654 where the denominator is nonzero. A nonzero reciprocal-polynomial correction such as the [Hastings family](https://personal.math.ubc.ca/~cbm/aands/abramowitz_and_stegun.pdf#page=88) cannot do that. This algebraic distinction uses the continuation outside the operating interval. It does not extend the approved range. [The reviewer](replication/C1-decision.json) observed a slope jump of about 4.39 × 10⁻⁶ at zero and substantial relative tail loss. At −8 the output can round to zero. The approval covers forward absolute error only.

### Coastal engineering

[Proposal E1](development/E/proposal.json) estimates y = kh, the dimensionless wavenumber satisfying y tanh(y) = x for x = ω²h/g from 10⁻⁴ to 2π. It uses 23 operations, ten constants, one division and one square root.

`y ≈ √{x (x + [P₃(x) / Q₆(x)]⁴)}`

The inferred behavior at opposite ends suggested a squared representation. The correction has reduced numerator and denominator degrees 12 and 24. It differs algebraically from a low-order refit or Hunt's reciprocal polynomial. The [61-method catalogue](https://github.com/ricbencar/wave-dispersion-equation) helped define the range and identify eligible comparisons. The strongest matched alternative used 22 operations. At constant depth and frequency, the observed peak phase discrepancy over 1,000 exact wavelengths was 0.00980° versus 0.05475°. [The reviewer](replication/wave-E1-decision.json) checked strict increase and that y exceeds x throughout the interval. No field forecast was tested.

## What failed

| Record | Outcome | What changed |
| --- | --- | --- |
| [A1](replication/A1-decision.json) | The Sérsic error improved only 1.69×. Radius error increased. | The engineer enabled translated and reciprocal variables, with reuse of a learned scale. EIC searched again. A1 stayed in the comparison against A2. |
| [B1](replication/B1-decision.json) | The polymer force approximation improved on the initial controls 9.15×, but it applied a conventional fit to a [known pole-subtracted function](https://arxiv.org/pdf/2005.06538#page=5). The originality veto stands. | The [expanded screen](development/B-screen/) tried 5,709 structures, selecting the same graph. No second submission. |
| [D](replication/D-feasibility.json) | The hydrology comparison stopped during calibration. A [deployed recurrence](https://github.com/CSHS-CWRA/RavenHydroFramework/blob/master/src/CommonFunctions.cpp#L1655-L1666) reached 2.63 × 10⁻¹² on the control screen. At that value the fixed guard precludes a twofold pass even at zero candidate error. | The [development candidate](development/D-base/) also fell short. The test retained the registered guard and opened no draw. |

**Precision matters.** In binary32, A2's relative radius maximum was 5.89 × 10⁻⁶ versus 2.03 × 10⁻⁶ for the best rival. E1's relative maximum was 3.75 × 10⁻⁷ versus 2.70 × 10⁻⁷. Use binary64 for these two findings. C1's binary32 absolute maximum was 3.81 × 10⁻⁷ versus 4.90 × 10⁻⁷. Only the binary64 primary comparisons showed the factors in the table.

## Independence and uncertainty

The builder and AI reviewers selected practical numerical questions and bounds. Engineers wrote the general search operators, developed them using public reference data, and added new options after failed tests. [Development instruments](instruments.py) turn each defining equation into anonymous sorted measurements, weights and arithmetic limits. The [search](../../bridge/continuum/discovery/) sees these values without a task identifier, competing formula, test data or preset coefficients. It infers empirical symmetries, slopes and leading powers, builds expressions, fits coefficients and ranks them by observed error. It challenges the finalists and predicts a new error ceiling before independent scoring. These are autonomous formula searches within an engineered research process. The choice of scientific question, search extensions and prior-art adjudication required outside direction.

The [initial registration](REGISTRATION.md) covered A, B and C. [Hydrology](ADDENDUM.md) and [waves](WAVES.md) were added prospectively after earlier failures. E was selected after control calibration. There were five submissions in four fields, plus one feasibility stop. Seven archived development runs record 81,823 structure evaluations including repeats. The formal ledgers preserve the attempted fits in those runs. Exploratory engineering probes informed the grammar and are outside the official test counts. There is no estimate of the chance of success in a random new field.

Two new AI reviewers worked in separate directories on the same platform and computer. One [studied prior art](prior/PRIOR_ART.md), fitted independent controls, checked algebra and repeated the calculations. The other [searched separately](replication/SEARCH.md), committed fresh draws, independently evaluated the graphs and checked high-precision references. Either could veto. [Commit checks](replay.py) bind all submissions and their development records to Git before the test freezes. Signatures attest to recorded decisions within that setup. They provide no outside institutional endorsement or trusted clock.

Each submission used 2,048 fresh points plus dense meshes, boundary cases and refined local extrema. A2, C1 and E1 were checked at 198,837, 135,277 and 198,766 combined binary64 inputs respectively. Repeated controls on the same inputs count once. Every accepted formula met its predicted ceiling. Under independent sampling, the random maxima cover at least 99.73% of their specified input distributions with simultaneous 95% confidence for the [original measures](replication/PROTOCOL.md), and 99.80% separately for [E](replication/E-PROTOCOL.md). This is a distributional coverage statement. Neither the continuous worst error nor the probability of originality is established. An earlier equivalent formula, stronger eligible rival, failed independent reproduction or reproducible counterexample reopens the affected decision.

## Reproduce

Use a full Git checkout and the pinned Windows CPython 3.14.3 environment for byte-for-byte comparison. The search ledgers depend on the numerical libraries and platform. From the repository root, run

```powershell
python -m pip install -r 07_Workspace/requirements-research.txt
python -IB 07_Workspace/verification/p10/replay.py --quick
python -IB 07_Workspace/verification/verify_learning.py --phases 10
```

The quick run checks the signatures, registration, chronology, every finalist and all negative decisions. The full run additionally regenerates both reviewers' numerical tests and the search ledgers. The [machine-readable result](report.json), [prior-art package](prior/README.md) and [independent replication package](replication/README.md) include the controls, observations and failure conditions. Literature judgment remains reviewable by a reader.
