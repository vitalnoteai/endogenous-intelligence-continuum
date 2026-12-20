# Historical source inventory

The supplied 183,539,316-byte ZIP matches SHA-256 `74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3`. Every one of the 30 domain registrations matched its inner archive digest and its exact registered kernel member digest. There are 28 distinct inner archives and 28 distinct kernels. D02, D03 and D04 share one kernel, with separate native profiles expressed in requests, MWh and cubic metres. The supplied bundle includes the original registered D24 archive. The earlier five-archive handoff included a packaged variant with the same kernel.

[inventory.json](inventory.json) records 140 selected procedures, 253 quantity-role entries and 80 direct-call entries across 30 domains. Counts are per domain, so they include shared implementations. The rows also report the number of named top-level functions and immediate class methods available for selection. [profiles.py](profiles.py) defines the published scope, units and remaining evidence gap for each row. D29 covers passive service availability, ordinary demand, capacity, queues, cost and energy.

The extractor reads nested ZIP entries in memory and parses the Python syntax tree. For each published identifier it records a source-line witness for each occurrence type. A string label or variable occurrence can support inventorying a spelling without establishing the variable's runtime type, behavior or physical units. Unit annotations follow the identifier or the shared profile's unit where stated. A null unit means the inventory lacks a basis for assigning one. Resource and state roles are analyst classifications. Static calls are lexical references to other selected names inside a procedure and can be conditional. Visible imports are module names. Installed versions, transitive dependencies, actual call frequency, time series and runtime resource use require execution evidence.

The reference vocabulary was read from the independently pinned RC 2.2 canonical semantic payload. Its labels support the interpretation of scope and evidentiary questions. Establishing an executed ontology predicate, causally verified engineering mechanism, transferable behavior or competitive advantage requires further evidence.

## Reproduce

Run from this directory with Python 3.11 or newer, using the standard library. The public check reconciles the receipt to the committed registry, crosswalk and atlas.

```powershell
python -B extract.py --check-public
```

Supply the owner ZIP to repeat all nested hash validations and source inspections. The extractor checks the resulting 30 domain records against the saved receipt.

```powershell
python -B extract.py --bundle 'PATH/Thirty_System_Source_Archives(2).zip'
```

To repeat the canonical ontology and earlier handoff checks as well, supply their original files. This command verifies the entire reproduced receipt. Add `--write` to regenerate it.

```powershell
python -B extract.py --bundle 'PATH/Thirty_System_Source_Archives(2).zip' --ontology 'PATH/frozen_rc22.zip' --handoff 'PATH/SHA256_FILE_MANIFEST.json' --audit 'PATH/BCSO_UBSRL_Master_Evidence_Audit_30Systems.json'
```

Full replay, owner-bundle replay and the public check all passed. Negative controls rejected an incorrect outer digest, an incorrect registered kernel digest, a missing exact member and an altered published unit. The resulting inventory has SHA-256 `d961c57d2c1f99537437cc7a1caac183162f3f6def573f8746c52c7c8395b46` with LF line endings.
