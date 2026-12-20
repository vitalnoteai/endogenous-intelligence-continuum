# Five additional native input witnesses

Two fresh replays reproduced all five paired receipts byte for byte after the initial capture. Both arms matched the 63 registered numeric endpoints per arm across these five cases. The 10 observed series contain 1,317 indexed samples per arm. There are 978 matching positions and 339 changes, including the deliberate intervention parameters. Each position represents one observation of a scalar, array or other projected object. The counts therefore have different units across streams.

| Case | Input observations per arm | Matched and changed inputs |
|---|---:|---|
| [D01](records/D01.json) | 1 | The offline arithmetic request changed from `calculate 6*7` to `calculate 6*8`. Both expected answers were present in the original endpoint checks. |
| [D15](records/D15.json) | 193 | The protected reserve fraction changed from 0 to 0.10. All 96 quarter-hour discharge requests and all 96 planned charging-window flags matched. The observer reads each window before the state-of-charge check can suppress charging. |
| [D23](records/D23.json) | 19 | The requested overload multiplier rose from 1.0 to 1.2. **All 18 daily demand matrices matched.** The original model fixes the effective scale during its first 50 days. This fixture ends before the overload treatment can affect demand. |
| [D26](records/D26.json) | 96 | The one-day normal replay produced 96 matching wind samples. This repeated-input control covers the selected weather series. |
| [D29](records/D29.json) | 1,008 | Ordinary offered service changed in all 336 hours. The 336 administrative background draws and 336 hardware status rows matched. The observer checks normal operation with zero incident and outage inputs at entry. The original binding also verifies zero incident attempts and outcomes. |

The observer uses CPython monitoring callbacks on the registered kernel. D01 and D29 use function-entry values. D15 and D23 capture both entry parameters and the scheduled or generated work before dispatch or allocation. D26 captures ordinary wind after the native scale is applied. The original fixture runs unchanged. A source replay authenticates each archive and kernel and compares the paired scalar outputs with their original numerical records. Every published receipt binds its source fixture digest, seed, kernel and archive.

Each sample commitment is SHA-256 of the parent observer’s canonical typed encoding of `[zero_based_position, value]`. The stream commitment is SHA-256 of the ordered compact JSON list of these hashes. The public check recomputes stream digests and all changed positions, verifies source links and independently reconstructs the elementary D01, D15 and D23 commitments. Array contents and weather values require native replay. Seven corruption controls exercise order, missing samples, invented differences, digest replacement, a changed sample with a recomputed digest, kernel substitution and reversed arithmetic arms.

## Verification

From the repository root, run the public check with the Python standard library.

```powershell
python -B 06_Competitive_Validation/phase_i/input_matches/remaining/check.py
```

For source replay, set `$bundle` to the authorized owner ZIP and use the native fixture dependencies. The verified runtime used CPython 3.14.3 with the existing native panel packages available on the Python path.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$d = '06_Competitive_Validation/phase_i/input_matches/remaining'
python -B "$d/capture.py" $bundle all "$d/records" --verify
```
