# Domain source recovery and incumbent execution

The research branch registered 30 native kernel paths in 28 distinct archives. D02, D03 and D04 share `systems_experiment.py` and select three different profiles. The older atlas crosswalk cites the master synthesis PDF for these entries. The source map preserves both records. [Execution registry](../../provenance/domain_smoke/execution_registry.csv) · [Source map](source_map.json)

On this host, six complete archives and their kernels matched the registered SHA-256 digests, covering D06, D07, D25, D28, D29 and D30. D24's primary engine matched the exact kernel digest inside an independently identified municipal wastewater repack. The runner also pins that repack and its archived design table. The other 23 domain entries retain their historical smoke invocations and digests. Re-execution of those exact packages requires additional source bytes. [Source map](source_map.json)

## Search coverage

On December 10, 2026, the public owner API listed one repository. The advertised branch heads were `main` at `9c0fbe0` and `research/public-benchmark-validation-20261210` at `3033cff`. Pull request 1 advertised that same research head. Release `1` had zero uploaded assets. The sole uploaded asset on `v1.1.0`, `eic-v1.1.0.zip`, matched the local archive digest beginning `7bf6b01a`. The connected Space listing returned zero entries. Exact-name web searches for the missing D01, D02–04 and D08 packages yielded no downloadable matches. [Owner repositories](https://api.github.com/users/vitalnoteai/repos) · [Tags and release assets](https://api.github.com/repos/vitalnoteai/endogenous-intelligence-continuum/releases)

The referenced Zenodo Sandbox record lists 18 manuscript, metadata, recalculation and results files, including the domain crosswalk. It offers zero domain source archives. Exact-title queries against production Zenodo and DataCite returned zero records. [Sandbox file listing](https://sandbox.zenodo.org/api/records/642586) · [Recorded sizes and checksums](public_deposit.json)

A separate read-only basename search covered the sole mounted Windows disk, C, including hidden directories and OneDrive's local filename inventory. It enumerated 321,404 directories and 1,829,775 non-directory entries, including 203,567 OneDrive entries. Zero files bore the 21 unresolved archive names. Eleven loose files bore a registered kernel basename and all eleven had different SHA-256 digests. The search skipped 2,353 junctions or symlinks and encountered 581 access-denied errors in protected system locations. No matching cloud placeholder required hydration. Reproduce on Windows with Python 3.12 or later using `python search_drives.py --root C:/ --output fresh-drive-search.json`. [Drive search receipt](drive_search.json)

The recursive archive search covered 96 named research packages across eight local roots. It examined 92 distinct archive-like byte sequences, including embedded ZIP/TAR files, with a 160 MiB member limit and eight nested levels. It hashed 28 Python members whose basenames occurred in the execution registry and two additional OCRIR entries. Searches for `run_fao_case.py` and `run_fao_case_v3.py` returned zero matches. The single unreadable entry was a zero-byte nested ZIP placeholder in the DEV0032 mathematical research package. Both historical `*-intelligence-continuum-1.tar.gz` deposits, the DOI and manuscript packages, the scientific research and prospective hospital packages, the source handoff, and all five original system releases were included. The JSON records every selected outer filename and digest, skips, and the first location for each unique matched package. Coverage applies to the named locations and filename filters. [Archive search receipt](archive_search.json)

The search used these local roots. The numbered folders are children of `Documents/ChatGPT/OSRIR/research/original` in the owner's OneDrive.

| Label | Directory |
|---|---|
| downloads | Downloads |
| early_research | Documents/RESEARCH AND BREAKTHROUGHS |
| public_deposit | Documents/EIC DOI PUBLIC |
| agent | 00_ACTIVE_RUNTIME |
| ontology | 01_CANONICAL_ONTOLOGY |
| foundation | 02_RESEARCH_FOUNDATION |
| evaluation | 03_EVALUATION |
| originals | 04_ORIGINAL_SYSTEM_RELEASES |

The local `OCRIR_Frontier_Evaluation_Ready_v1.2.zip` has SHA-256 `6bc8bfab63d7d9bddb2dbed78f93962ea8f3a66700efc6fa141558e359b913c3`. Its `OCRIR.py` member hashes to `554901b8119d39440abb46d42b122b7b43d96742883ebc79491f9bb20f8026b5`. It contains an OCRIR scientific-tool wrapper and overlapping telecom and wastewater kernel material. The original public deposit names Physenic EIC v0.3 as its research-software lineage. We recovered no source-provenance link establishing this OCRIR wrapper as that executable, the registered D01 agent, or the recursive optimizer measured in the research branch.

## Three fresh native panels

| Domain | Matched observation | Deficiency |
|---|---|---|
| D06 materials | Both robust policy labels met the strength threshold on 100 of 120 decision episodes. They chose the same row in all 120. Mean estimated cost was $104.06/m³. | Both call the same objective on the same eligible recipe set. Pool draws overlap within one historical test split. |
| D07 hospital operations | All 12 seed–scenario pairs gave equal outcomes for the two policies assigned the same capabilities. Both averaged 125.42 modeled overtime hours and $1,474,324.96 modeled net contribution per scenario. | The source explicitly assigns its selected design to both policy labels. Four synthetic scenarios share each of three seeds. |
| D24 wastewater | In the compound scenario, the G3 design averaged 65.377% compliant hours across three seeds. Conventional BNR averaged 29.365% and BNR-MBR 32.937%. | G3 cost $0.6439/m³ and used 0.0956 net kWh/m³ in the model. BNR cost $0.5532/m³ and used 0.0868 net kWh/m³. Capital and energy differ across designs. |

D06 uses 425 historical 28-day observations derived from I-Cheng Yeh's Concrete Compressive Strength dataset, grouped by recipe for the split. The source models price and emissions with illustrative coefficients. [UCI dataset and attribution](https://doi.org/10.24432/C5PK67) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

D07 and D24 produce simulated outcomes. The raw CSVs retain all four materials policies, all four hospital policies, and all seven wastewater designs across each tested scenario. A second execution reproduced all three raw CSVs byte-for-byte. All three panels use native author-provided controls. Market-superiority and peak-capacity acceptance remain open. [Recalculated summary](runs/summary.json)

## External D24 reference

BSM2-Python 0.0.16 supplied executable BSM1 closed-loop and open-loop controls, the plant, dry-weather influent, and sensor trace. The initializer-specific run used one-minute steps for 14 days per arm, with the first seven days excluded from its summary. The closed-loop control averaged 6,145.80 kg pollution units/day on the effluent quality index. Open loop averaged 6,311.39. The respective energy intensities for pumping, mixing and aeration were 0.20534 and 0.21978 kWh/m³ of effluent. These values describe the BSM1 plant and its single trace. Its quality index, plant boundaries and electrical loads differ from D24's composite compliance and net plant energy. [Upstream release](https://pypi.org/project/bsm2-python/0.0.16/) · [Run receipt](runs/D24_bsm1.json)

The IWA technical report prescribes 100 days of constant-load stabilization before dry-weather conditioning and the weather test file. The initializer-specific run quantifies the public implementation in its shorter starting condition. Nominal BSM1 influent is 18,446 m³/day. The D24 primary simulator specifies 50,000 m³/day. The IWA report gives independent historical target values, including an effluent quality index of 6,123.0182 for its dry-weather MATLAB feedback example. [IWA technical report, sections 3–6 and appendix 3](https://iwa-mia.org/wp-content/uploads/2018/01/BSM_TG_Tech_Report_no_1_BSM1_General_Description.pdf)

The stabilized panel used the published constant loads, zero sensor noise for 100 days, 14 days of dry-weather conditioning, then 14 days of dry-weather testing. Each arm carried its complete plant and controller state across these periods. The reported window spans the final seven days, using 15-minute rectangular samples. Default feedback and open loop respectively produced EQI 6,500.23 and 6,720.50 kg pollution units/day, and exceeded 4 g ammonia-N/m³ for 4,215 and 6,330 minutes. Their pumping, aeration and mixing energy intensities were 0.20700 and 0.21978 kWh/m³ effluent. By days 98–99 on constant inputs, day-average EQI changed by less than 0.002 kg pollution units/day in either arm. [Stabilized run](runs/D24_bsm1_stabilized.json) · [Daily observations](runs/D24_bsm1_stabilized_daily.csv)

The upstream feedback implementation sets reactor 3 and 4 oxygen-transfer coefficients to 201.3016/day. The IWA default is 240/day. The upstream controller also reuses one noise channel for both sensors, while IWA specifies distinct channels. Its sensor and actuator models stay enabled during constant-load stabilization. IWA's MATLAB appendix uses ideal devices during a 150-day stabilization. All 67 Python source files in the installed upstream package matched the published wheel. [Source verification](runs/D24_bsm1_source.json)

Running the same 128-day feedback experiment with the fixed reactor coefficients set to 240/day reduced EQI to 6,196.76 kg pollution units/day and the duration of ammonia exceedance to 2,025 minutes. Energy intensity rose to 0.22932 kWh/m³ effluent. The EQI is 1.20% above IWA's MATLAB example. This comparison uses one repeated dry-weather trace and the upstream sensor implementation. A D24-versus-BSM1 test still requires common plant dynamics, influent, constraints and resource accounting. [IWA-setpoint run](runs/D24_bsm1_stabilized_iwa_aeration.json) · [Daily observations](runs/D24_bsm1_stabilized_iwa_aeration_daily.csv)

## Replay

Use Python 3.10 or later. Per-domain execution receipts record the library versions, source member hashes, and raw result digests. Use a new output directory to preserve archived results.

```sh
python audit_sources.py /path/to/originals /path/to/materials.zip /path/to/hospital_package.zip --output fresh-source-map.json
python search_archives.py --root downloads=/path/to/downloads --root originals=/path/to/originals --output fresh-archive-search.json
python run_incumbent.py D06 /path/to/BCSO_UBSRL_Materials_Design_v7_Executed.zip fresh
python run_incumbent.py D07 /path/to/BCSO_UBSRL_Hospital_Nervous_System_v1_1_CDI_Executed.zip fresh
python run_incumbent.py D24 /path/to/BCSO_UBSRL_Municipal_Wastewater_Executed_v1.zip fresh
python summarize_runs.py --runs fresh
python summarize_runs.py --check
python -m pip install bsm2-python==0.0.16
python run_bsm1_reference.py fresh
python run_bsm1_reference.py fresh --stabilized
python run_bsm1_reference.py fresh --iwa-aeration
python summarize_runs.py --check-bsm1
```

The D07 runner also accepts the original named prospective hospital envelope. The inventory script checks arbitrary supplied archive files by digest, scans directories for the registered filenames, and recognizes that named hospital wrapper. To reproduce the full search scope, pass one `--root LABEL=FOLDER` per row in the search table. The three archived panels can be checked using only the Python standard library.
