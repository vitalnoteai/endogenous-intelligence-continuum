# Changelog

## Unreleased

- EIC is now one continuously operating system (`07_Workspace/bridge/eic/`). Every request enters one persistent state through `eic.request`, over the page, HTTP, MCP or Python. One controller weighs all available work on every pass, learns missing methods from examples, tests them on examples kept aside and with a second interpreter, applies them and returns to the request that needed them. Reported outcomes take methods out of trust, change how much evidence is worth and retrain its judgement.
- The page opens as a conversation. The individual skills remain in the search box.
- A tested method no longer claims more than it was tested on. When a request holds something none of the examples had, such as a third ingredient or a longer list, EIC names it, lowers its confidence and stops calling the answer tested. When the request cannot be read at all, or lacks something the method needs, EIC says which part and shows one it can read. Before this, a request with a third ingredient got the answer for the first two, marked as tested.
- A request laid out like none of the examples has its whole kind read afresh with it in view. The new structure is used only if nothing the method needs is lost by it, and the search it calls for starts with fresh patience.
- One broken part no longer stops the system. Whatever was in hand when something failed is set aside for a while, the person is told that the fault is EIC's, and everything else goes on. Before this, one text about clock times stopped all answers.
- Reading a request takes time in proportion to its length, whatever it contains. Uneven spacing no longer hides the numbers in it.
- Skills answer requests in plain words. If one fits but lacks its data, EIC asks for the missing fields by name, and takes them in the same conversation. A skill that reaches an outside service needs permission from the person and from whoever opened the connection.
- After a first answer or question you can tell EIC to keep looking, for as long as you choose (`within_seconds`).
- You can stop work on one request (`stop`, or the button), and take it up again later. What it taught is kept.
- Workers get a share of the memory the machine really has. All investigations in one worker share one allowance, which gives way when the process feels real shortage and grows back afterwards. What is dropped is freed at once, and running out costs one attempt instead of the worker and everything it had in hand. One way of building lists no longer writes out every beginning of a long answer (730 MB before, 11 MB now).
- When requests ask for a table to be finished, the rules seen in finished examples are now sorted into laws, which held every time and are very unlikely to be chance, and habits, which held every time but might be. Laws rule answers out. Where they leave more than one answer, habits choose, the person is told that others are possible, and the answer is not called tested. Before this, 7 of 20 such answers were called tested and were wrong. A law that would leave a waiting request without any answer is dropped, and laws that follow from others are no longer repeated.
- An answer is called tested only when EIC is also at least 80% sure of it. Two passed tests used to be enough, and one kind of request then got 7 wrong answers out of 20 that were called tested, at a stated confidence of 67%.
- A method is judged on every example known at the time of its test, including those that arrived after the search that found it. Before this, such an example could contradict a method and the method was still called tested.
- Rows of symbols such as `. # . .` are read as separate cells, whatever the symbols are.
- The evaluation asks its second set of questions both before and after EIC is told what was wrong with the first, so that luck in the first set cannot pass for learning. The runner and its statistics have tests of their own, against stand-ins whose ability is known.
- Remove `07_Workspace/verification/` (1,829 files, 100 MB). Of its 266 scripts, 112 could not start without arguments nobody recorded, 64 failed, and the 90 that finished mostly compared stored results with themselves. They could not notice a fault in the running system, and several forbade any improvement by requiring identical bytes. What the skills had learned there now lives in a few small files under `bridge/continuum/learned/`, with samples under `bridge/continuum/samples/`. Tests that exercised the product were kept and rewritten to check behaviour. Commit `bd7b90e` still holds the folder in full.
- Replace nine browser scripts with one, `tests/browser.js`, which runs the current page.
- Mark the earlier planning documents as history. The system no longer reads or follows them.
- BCSO-UBSRL RC-3.0 is now the canonical ontology release. RC-2.2 was released from frozen
  status by the owner on 2026-12-18 and is archived byte for byte in
  `08_BCSO_Class_Baseline/archive/RC-2.2/`, with its hash test, so the checksums published with
  the manuscript still verify. The canonical tables (880 classes, 126 relations, the corrected
  predicate table, the axioms) are built by `tools/build_release.py` into
  `08_BCSO_Class_Baseline/release/RC-3.0/`, with a change log, a per-item accounting of the
  124-item RC-2.3 proposal and a SHA-256 manifest.
- The RC-2.3 change proposal is applied: 88 changes made, 34 already satisfied by classes or
  relations the release adds, 12 deferred with the reason on the record. 97 records were
  rewritten where a changed definition, parent or predicate binding contradicted them.
- `tools/verify_sources.py` resolves a citation against the journal volume and first page it
  claims, in PubMed and then Crossref. Over the 122 Tier 1 records it placed 423 of 800
  register entries exactly; `reports/SOURCE_AUDIT_TIER1.md` reports the rest.
- Add `08_BCSO_Class_Baseline/`: a 25-field record for each of the 300 classes in frozen BCSO-UBSRL RC-2.2. It includes a typed graph built only from the 100 BCSOR relations, a module checker with reject tests, and a baroreflex haemorrhage case test whose strict mode reads all 300 records. RC-2.2 is copied byte for byte and is not edited.
- Add a source-verification pass over the BCSO records (`reports/SOURCE_VERIFICATION_2026-12-18.md`). Corrected values and narrowed claims are logged in each record's field 24, and 23 entries remain flagged. Add a draft RC-2.3 change proposal of 124 evidence-backed changes (`reports/RC-2.3_CHANGE_PROPOSAL.md`). It is a proposal only, and RC-2.2 stays frozen.
- Add the BCSO-UBSRL RC-3.0 draft release layer (`08_BCSO_Class_Baseline/release_rc3/`): 580 added classes (BCSO:0301-0880) in nine new modules plus the existing nineteen, 26 added relations (BCSOR:101-126, including the modulation chain and `counteracts`), the RC-2.3 predicate corrections, and a tiered scope gate. Every added class has a full 25-field record, so all 880 classes in scope are written and all 28 modules pass the checker. RC-2.2 stays frozen byte for byte and `tests/test_frozen_core.py` fails if it changes.
- Add a pharmacology gate test (`tests/case_pressor_betablocker_shock.py`): a noradrenaline titration to a mean arterial pressure target in a beta-blocked patient, computed from the records' own kinetic constants and titration rule. It found that nothing joined a drug's mechanism of action to the diagnosed mechanism, which is what predicate P018 reads; relation BCSOR:126 counteracts and the link from BCSO:0524 to BCSO:0114 were added in response. 12 of 12 structural steps and 9 of 9 expectations pass.
- Add `reports/RC3_RUNTIME_IMPACT.md`: which runtime components and predicates can take the new classes, what reasoning becomes possible, and what remains vocabulary until runtime code reads it. All 580 new records are CM0 (draft) and their numeric parameters have not yet had a source-verification pass.
- Add `08_External_Replication/`, a registered replication protocol for the core EIC results: five evidence tiers, ten hash-pinned inputs, fixed pass criteria, a decision-rule audit of all promotion receipts, new-seed endpoints including a pre-registered test of a relative promotion gate, and standard-library scoring tools. Existing data and scripts are unchanged; analysis inputs are pinned to the 1.2.0 commit `70ef560`.

## 1.2.0 — 2026-12-18

### Series II replication record

- Add `06_Future_State_of_Computation/Reproduction/`: separate implementations of the 30 Series II studies, the catalog, spectral and optimizer comparisons, and the archived x86 and ARM measurements in `measurements.b64`.
- `python3 verify.py --extract` reruns the 30 fixed-input studies and replays the 12 fresh observation sets from each external runner against the archived GitHub records. It needs no packages or network access.
- The agreement is across hardware within this project. No outside group has tested these programs, and the failed binary-only ARM installation remains on record.
- Add `.github/workflows/computation-comparisons.yml`, now triggered by pushes to `main` that touch the reproduction programs.

### Architecture development program (merged 2026-12-17)

- Add `07_Development_Program/`, a standard-library workflow over the archived synthetic structural-identification record that reports `support` or `abstain` for each pass. `test_workflow.py` checks it against this deposit.
- It is not a new scientific result and it uses no patient records.

### Competitive validation (merged 2026-12-10)

- Add further constructed D02/D03/D04/D14 resource and dispatch revisions, independently converted battery strings, and a complete localized-irrigation/MPC construction with frozen evaluations.
- Add exhaustive batched construction with unchanged finite-model selections and 99.37% lower search CPU, plus source hashes and recorded negative utility findings.
- Add 3,335 independent arithmetic checks for the new outputs; preserve all failures and commercial-comparison limitations.
- Add an explicit rainfall-coverage correction to the earlier FAO experiment without replacing its raw records or selection.

- Add a sourced comparison register covering all thirty atlas domains and 38 public reference records, with original endpoints, qualifiers and comparison limits preserved.
- Add separately dated grid, microgrid, agricultural and battery engineering evaluations, including unsuccessful revisions and unfavorable cases.
- Define sustained useful capacity, preserve source and protocol hashes, and distinguish actual operating evidence from unmatched public product figures.
- Add portable arithmetic and peak-evidence checks without redistributing proprietary domain simulators or restricted commercial benchmark results.
- Preserve the original manuscript, supplement, atlas and archived experimental records byte for byte.

### Records

- Add `.github/workflows/release-integrity.yml`, which runs `verify_release.py` on every push and pull request.
- Regenerate `FILE_MANIFEST.json` and `SHA256SUMS.txt` for the merged tree and stamp future inventory writes as 1.2.0.
- Align the README citation and `CITATION.cff` on version 1.2.0.

## 1.1.1 — 2026-12-17

- Designate the inventory now on main as version 1.1.1. `FILE_MANIFEST.json` and `SHA256SUMS.txt` cover the Series II reports and the later README.
- Stamp future inventory writes from `verify_release.py --write` as 1.1.1.

This is a records release. It does not add scientific results. Original PDFs, datasets, and study reports are unchanged. Historical deposit manifests under `05_Deposit_Metadata/legacy/` are unchanged.

## 1.1.0 — 2026-11-13

- Organize manuscripts, data, reproduction tools, and metadata into dedicated directories.
- Add a standard GitHub README with reading paths, evidence summaries, and study limitations.
- Make the confidence-interval script read the canonical dataset without manual copying.
- Replace stale public inventories with a current manifest and checksum verification tool.
- Preserve prior deposit metadata separately for provenance.
- Document citation, rights, contribution practices, and the boundary of public reproducibility.

Original PDFs, datasets, and archived numerical outputs are unchanged. This is a repository and reproducibility maintenance release, not a new experimental study.
