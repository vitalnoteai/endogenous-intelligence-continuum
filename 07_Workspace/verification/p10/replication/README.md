# P10 independent numerical replication

Run the commands below from this folder in a Python environment. The original run used CPython 3.14.3 on Windows. The four packages are pinned in [requirements.txt](requirements.txt).

```sh
python -m pip install -r requirements.txt
python reproduce.py --signatures-only
python reproduce.py
```

The last command checks the commitments and reruns each completed trial. Give one or more names after `reproduce.py` to select specific attempts, for example `python reproduce.py A1 A2 D`. All review data are local. The numerical verifier reads expressions as data, with no imports from the discovery program. The replay leaves the evidence unchanged. Seven-pass NumPy timings are recorded only on the original run because machine load and hardware differ. Only cryptography is needed for the signatures-only mode.

## What to inspect

- [PROTOCOL.md](PROTOCOL.md) gives the eligibility, metrics, draw, uncertainty and failure rules. [P10-registration.json](P10-registration.json) commits that text and the nine draw digests. The independent Ed25519 public key is `658bf49752f4dca225f948d8ef63fd05c97c37cf7be6cfcded298f8f2bf4b2ef`. The registration SHA-256 is `d7f4e4fc0fe7e61a8ae3a3a15f4f33bd0ba7d61833431282c33495a1e59bbd67`. The verifier pins both.
- Names begin with A for galaxy photometry, B for polymer mechanics or C for the GELU activation. A number identifies an attempt. A freeze binds the candidate as submitted, the fitted conventional controls, the registration and all five numerical and verification scripts. A decision binds the freeze, results and paired archive and opens that draw. Unused draws stay sealed.
- The [continuation](CONTINUATION.md) binds extra vetoes for A and B after their first attempts. A later attempt faces both original and expanded comparisons on the same draw. Keep the original [verifier](verify.py) and the [continuation verifier](audit.py) byte-identical. The full replay entry point calls both.
- [D](D-PROTOCOL.md) stopped at feasibility before a nomination or held draw. Read the [signed reason](D-feasibility.json) and its [public comparison code](D_feasibility.py).
- [E](E-PROTOCOL.md) is the prospective linear wave comparison. Its files have a prefix such as `wave-E1`. The dense oracle bisects in squared wavenumber. The independent high-precision solver uses the exponential representation and checks the defining hyperbolic equation.
- Each results file lists the error maxima and their inputs for every arm and precision. The `criteria` object identifies the strongest observed rival separately for every endpoint. The independent conventional controls have names starting with `prior_`. [published.py](published.py) transcribes the other challenges from public formulas. The `context64` and `context32` diagnostics describe a practical Sérsic subrange, ordinary and near-full extension, or sign and overshoot counts. They have no vote.
- The gzip CSV files contain the 2,048 unreleased inputs from each attempt, boundary cases, peak refinements and worst witnesses, with high-precision references and paired predictions. A blank binary32 force value means the rounded input equaled the excluded pole. The verifier regenerates the full dense screens, checks the draw and boundary truths, compares public and submitted maxima and repeats the numerical decision. It leaves the expert judgments on originality and scope to readers of the signed decisions.
- Timings in nanoseconds per input include the Python interpreter, allocation and NumPy operations. They measure this evaluator and cannot estimate compiled GPU latency. The measurements concern deterministic arithmetic kernels. They do not establish new astrophysical observations, material behavior or changes to model accuracy. The reviewers share an AI service and host. The signed file history gives a local audit trail without external timestamping.

## Reading the uncertainty

A random sample maximum can miss a narrow error spike. The additional fixed and adaptively refined points help expose such spikes. Under the independent-draw assumption the simultaneous order-statistic coverage is at least 99.7327% of each specified input distribution at 95% confidence across the 12 reserved A–C primary checks. E is a separate family with its own registered coverage. The numerical guard also favors the best rival. Neither the random statement nor the interval shape check is a proof of a global error maximum.
