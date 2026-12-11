# D06 measured-recipe comparison

No different eligible recipe in the 425-row historical table reduced either the cost proxy or the greenhouse-gas emissions proxy while holding the other constant or lower. This held at both requested strength targets, with or without preserving the native recommendation's measured 28-day strength. It also held in the 253-row bank actually available to the default recommender.

| Target | Native source row | Measured strength | Cost proxy, USD/m³ | Emissions proxy, kg CO₂e/m³ | Water, kg/m³ |
|---|---:|---:|---:|---:|---:|
| 35 MPa | 104 | 39.16 MPa | 83.214 | 189.08417 | 179.9 |
| 40 MPa | 91 | 49.25 MPa | 78.550 | 206.93700 | 190.0 |

The original selector requires a 3 MPa measured margin above the requested target. The target-only rows below therefore require 38 or 43 MPa. The retained-strength rows require 39.16 or 49.25 MPa respectively. Every row also had to pass every native physical gate. Each count refers to a source observation with a different ingredient recipe from the incumbent. The [full results](results.json) include distinct-recipe counts, witness IDs and their native screen values.

| Target | Bank size | Strength required | Eligible alternatives | Incumbent dominates | Lower cost, higher GWP | Higher cost, lower GWP | Simultaneous improvements |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 35 | 253 | 38 | 89 | 85 | 3 | 1 | 0 |
| 35 | 253 | 39.16 | 83 | 79 | 3 | 1 | 0 |
| 35 | 425 | 38 | 169 | 157 | 5 | 7 | 0 |
| 35 | 425 | 39.16 | 157 | 146 | 5 | 6 | 0 |
| 40 | 253 | 43 | 62 | 61 | 1 | 0 | 0 |
| 40 | 253 | 49.25 | 38 | 38 | 0 | 0 | 0 |
| 40 | 425 | 43 | 116 | 111 | 2 | 3 | 0 |
| 40 | 425 | 49.25 | 77 | 77 | 0 | 0 | 0 |

Dominance requires no increase in either proxy and a strict reduction in at least one. No eligible alternative tied its incumbent on both proxies. The two banks share observations. The 425-row table contains 416 distinct native recipe keys, with no keys collapsing different full-precision ingredient vectors. The per-row [classification file](row_classification.csv.gz) retains eligibility, individual failed native limits, recipe identity, directions of cost, GWP, strength and water changes, and each of the two incomparable categories.

**Measured strength changes which comparisons remain open.** At the 40 MPa target, source row 3 costs 76.022 proxy USD/m³ and emits 260.4164 proxy kg CO₂e/m³, with measured strength of 45.85 MPa. Row 103 costs 93.2232 and emits 184.03823 in the same respective units, with measured strength of 46.39 MPa. Both clear the target-plus-margin floor. Neither retains row 91's 49.25 MPa. All five incomparable rows in the 425-row target-only case drop out when measured strength must be retained.

The data identify material dependencies for further investigation. Rows 3 and 103 have water-to-binder ratios of 0.600 and 0.411 and supplementary cementitious material shares of 0.300 and 0.612 respectively. Binder composition and water demand vary together across the recorded recipes. Establishing whether one change can improve both resource measures at retained strength requires controlled material comparisons and verified ingredient-specific price and emissions coefficients. A finite-bank null does not establish that simultaneous improvement is physically impossible.

**Qualification remains unknown.** The six inclusive numerical limits constrain water-to-binder ratio (0.27–0.68), supplementary cementitious share (at most 0.75), binder mass (at least 200 kg/m³) and absolute-volume proxy (0.84–1.16 m³ on the model's one-m³ basis). These inputs provide no measured slump, durability or repeated-test uncertainty. The cost and GWP outputs use fixed per-ingredient coefficients. Local procurement cost, product-specific environmental declarations, production quality control and field qualification require their own evidence.

## Reproduce

The [prospective rules](protocol.json) were committed at `3318915277fed391e7423b7e120239a3bdf4172e` before the comparison. The runner reads only three hash-verified archive members: the native kernel, its 253-row default bank and the 425-row historical table. It calls the unchanged native recommender and physical gates. Exact decimal arithmetic on the published measurements and native linear coefficients agreed with the original floating outputs to within 2.85 × 10⁻¹⁴ USD/m³ and 1.14 × 10⁻¹³ kg CO₂e/m³. The enumeration uses each proxy individually.

Run from this directory with the native NumPy and pandas dependencies. The default mode verifies both saved artifacts. Add `--write` to regenerate them.

```powershell
python -B run.py --archive 'PATH/Thirty_System_Source_Archives(2).zip'
```

A second process reproduced all eight comparisons and all 850 row-target classifications byte for byte. The result SHA-256 is `feee23e92fcd9274a88194c2a69fb0a685aaff146e51a9fe4722992940533026`. The uncompressed classification CSV SHA-256 is `76f2a78481f4b1d11100f6d45b34faab201bb9651c17717e43656d9d2e004b17`.

From this directory, run `python -B check.py` to verify the public row counts, signs, eligibility, witness indices and artifact hashes. Reconstructing distinct-recipe counts and the underlying physical measurements requires the original recipe vectors.
