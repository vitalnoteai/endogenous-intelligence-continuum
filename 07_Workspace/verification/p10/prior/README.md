# P10 independent reviewer record

This package records the prior-art and usefulness examiner's evidence, reference calculations and vetoes. The examiner worked separately from development and from the holdout examiner, within the same AI environment on the same host. The examiner used only nominated graphs, public literature and independent computational controls. See [the reasoning and sources](PRIOR_ART.md), [the decisions](decisions.json) and [the query log](search_log.json).

|Trial|Outcome|Why|
|---|---|---|
|A1|Veto|Insufficient improvement on relative Sérsic coefficient and effective-radius displacement|
|B1|Veto|Known two-pole residual with a routine constrained rational fit|
|C1|Approve|Absolute GELU inference error within the stated envelope|
|A2|Approve|Improved binary64 coefficient and radius errors under both rival sets and A1|
|D|Stop before nomination|A published implementation is already below the comparison's resolution floor|
|E1|Approve|Lower relative binary64 dispersion error against direct fitted residuals|

All approvals concern the cost-bounded formula for the specified domain. A and E regress in binary32. C loses relative tail information. All three approvals use repeated powering. They provide three practical approximation results with a shared technique. Timing, downstream application quality, historical priority and independent human validation remain open.

## Replay

Use a clean byte-preserving checkout. The recorded environment was 64-bit Windows, Python 3.14.3, NumPy 2.5.4 and SciPy 1.18.1. Verification needs Python with NumPy and SciPy, plus a signature verifier. In this directory run

```powershell
pwsh -NoProfile -File ./verify_signature.ps1
python -B verify_review.py
```

With GNU coreutils and OpenSSL, the following commands perform the same manifest and signature checks before the numerical replay.

```sh
openssl dgst -sha256 -verify reviewer.pem -signature signature.bin SHA256SUMS.txt
sha256sum --check SHA256SUMS.txt
python -B verify_review.py
```

Use Python with assertions enabled. The signature is RSA-3072 with SHA-256 and PKCS #1 v1.5 over the exact bytes of SHA256SUMS.txt. The previously committed public key file has SHA-256 `5e58ca2d9c068576108af26002aea13c5d8d93e23e38b68d5857a0ff3ca6a06e`. Compare that commitment with the previously published record for trust in the key. The signature binds these artifacts only. It supplies neither independent time attestation nor external accreditation.

## What the checks cover

The [base registration](PROTOCOL.md), [hydrology registration](PROTOCOL_D.md) and [wave registration](PROTOCOL_E.md) describe the scopes and order of decisions. Each trial directory contains the frozen commit identifier, base commitments, cumulative nomination register and byte copies of that trial's graph files. Directory names distinguish the original three nominations, A2 and E1. Graph metadata from the submitter is retained. Only the node list is evaluated.

The [main verifier](verify_review.py) checks committed hashes, recomputes deterministic rival and nomination measurements on independent meshes, refines peaks, validates shape and algebraic distinctions, and checks numerical decisions and signed verdict correspondence. Its D calculation replays the control-based feasibility stop. The last line confirms the replay. Historical and practical judgments still require reading the literature and assessment. Independent hidden trials belong to the other examiner.

* [The original numerical tests](audit_core.py) use separate-rounding operations. [Exact coefficient checks](algebra_checks.py) treat stored floats as rationals. [Independent high-precision arithmetic](witness.py) checks central witnesses. [D and E checks](supplement_checks.py) cover decimal inversion and the E interval shape test.
* [A1, B1, C1](trial_1/screen.json), [A2](trial_2/screen.json) and [E1](trial_E1/wave_check.json) contain the recorded exact nominations' comparison results. [D calibration](D_calibration.json) contains only competitor data. Numeric peaks are empirical. The algebraic and interval shape checks concern exact real expressions, as distinct from finite-precision error maxima.
* Each primary comparison uses an outward allowance of 10⁻¹². The verifier checks primary peak agreement to this absolute tolerance and reruns the decisions. Local optimizer locations can differ on other math libraries. The C binary32 comparison allows one ULP at 8 as registered by the replication examiner. A material replay mismatch warrants investigation.
* The original A–C controls precede graph inspection. The A supplement was locked after the first freeze and before inspecting the submissions. The B follow-up controls document a later diagnostic. D had no nomination. E was selected and registered after screening conventional formulas for feasibility. All prior vetoes stand.

## Optional regeneration of competitors

Only in a separate scratch copy, run the following sequence. These scripts write output files. Optimizer and linear-algebra differences can alter fitted coefficients, so the signed graphs are the authority for the replay above.

```sh
python -B audit_core.py
python -B fit_controls.py
python -B prior_extensions.py
python -B later_controls.py
python -B algebra_checks.py
python -B hydrology.py
python -B coast.py
python -B supplement_checks.py
```

Files ending in attempts.json retain the control configurations and adverse outcomes. Files with valid in the name include the screen survivors, before all structural checks. The smaller controls files provide the actual rival graphs. These conventional fits are deliberately strong stress tests. They do not certify global optimality.
