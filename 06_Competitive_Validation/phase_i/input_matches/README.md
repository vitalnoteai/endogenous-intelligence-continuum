# Realized input matches

The paired native fixtures produced 23 input projections across 13 domains, with 117 observed function-return positions in each arm. Twenty streams match in full. Three differ, each at position zero of a one-sample stream. The other 114 positions match. A sample can contain an entire matrix, profile or manifest, so one changed position does not give the number or magnitude of changed elements inside that sample.

| Domain | Streams | Samples in each stream per arm | Difference between reference and probe |
|---|---:|---:|---|
| D06 | 1 | 1 | Historical materials bank matched. |
| D13 | 4 | 1 | Bus demand changed with the load multiplier from 1.00 to 1.05. Supply availability and both outage projections matched. |
| D14 | 4 | 1 | Dry-bulb temperature changed with the 2 °C ambient increment. Server demand, wet-bulb temperature and events matched. |
| D16 | 1 | 1 | Exogenous scenario panel matched. |
| D17 | 3 | 1 | Arrivals, stage durations and intrinsic quality matched. |
| D18 | 1 | 48 | All hourly crew and environment observations matched. |
| D19 | 1 | 1 | Fleet exogenous panel matched. |
| D20 | 2 | 1 | Passenger offer matrix and offered work by mode matched. |
| D21 | 1 | 1 | Offered train manifest changed with the demand multiplier from 1.0 to 1.1. The two runs received different offered work. |
| D24 | 1 | 48 | All hourly influent, quality and conditions observations matched. |
| D27 | 1 | 1 | Exogenous profile matched. |
| D28 | 2 | 1 | Offered tower rates and radio capacities matched. |
| D30 | 1 | 1 | Offered payment instructions matched. |

The [records](records/) identify each observed native function, its registered source digest and its original numerical fixture. The observer enters the native case boundary, collects each selected return or return-time local in call order, and hashes its encoded value with SHA-256. It then hashes the ordered JSON list of sample digests. The saved fields contain both final stream digests, the sample count and the number of differing positions. Raw projections and individual sample digests are absent. The public checker can verify the stored commitments and their consistency; reconstructing them from native values requires a source replay.

Encoding preserves ordered sequences, distinguishes lists from tuples, and canonicalizes unordered mappings and sets. Arrays carry dtype, shape and content. DataFrames use the tight dictionary representation including axis labels and values. It does not separately encode pandas column dtypes. Conditions outside the observed projections, raw byte-level object layout and full machine state remain outside this evidence.

## Verification

From the repository root, run the following using CPython 3.14.3 or another compatible CPython exposing `sys.monitoring`. This check uses the standard library and the repository’s public files.

```powershell
python -B 06_Competitive_Validation/phase_i/input_matches/check.py
```

The checker verifies the domain and stream inventories, both kernel identity references, original fixture paths, exact per-stream sample and difference counts, digest equality and the canonical collection digest. It exercises the actual observer on synthetic equal, single-change and reordered streams with independently calculated hashes. Other controls cover unequal lengths, empty streams, corrupted commitments, unordered inputs, scalar and container type, array dtype and shape, DataFrame axes, unsupported types and non-finite values.

The [capture implementation](observe.py) supports authenticated replay when the owner bundle and native dependencies are available. Set `$bundle` to that ZIP, then run:

```powershell
$d = '06_Competitive_Validation/phase_i/input_matches'
python -B "$d/observe.py" $bundle all "$d/records" --verify
```
