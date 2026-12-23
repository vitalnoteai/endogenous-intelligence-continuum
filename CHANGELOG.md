# Changelog

## Unreleased

- EIC is now one continuously operating system (`07_Workspace/bridge/eic/`). Every request enters one persistent state through `eic.request`, over the page, HTTP, MCP or Python. One controller weighs all available work on every pass, learns missing methods from examples, tests them on examples kept aside and with a second interpreter, applies them and returns to the request that needed them. Reported outcomes take methods out of trust, change how much evidence is worth and retrain its judgement.
- The page opens as a conversation. The individual skills remain in the search box.
- A tested method no longer claims more than it was tested on. When a request holds something none of the examples had, such as a third ingredient or a longer list, EIC names it, lowers its confidence and stops calling the answer tested. When the request cannot be read at all, or lacks something the method needs, EIC says which part and shows one it can read. Before this, a request with a third ingredient got the answer for the first two, marked as tested.
- Success with ordinary requests no longer makes EIC surer of a request that states something no example did. How far methods reach beyond their examples is now a record of its own, learned from such requests only. Before this, a hundred right answers to "4 parts of brine with 6 parts of syrup" would have made EIC 97% sure about a request with a third ingredient, of which it knew nothing.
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
- Lists are read the way people write them. In "39 mg, 14 mg, 93 mg" the last unit used to be taken for part of the sentence, which left two texts and a number instead of three numbers. The same happened to a word before the first item ("bed 5: 21; bed 3: 31"). Words that stand beside every separator now belong to the list. "87, 80 and 23" is offered as one list as well as in its parts, "1) … 2) …" counts as numbering inside a line too, and EIC can write answers such as "3, 7 and 12".
- A number with a letter right behind it is read whole. "35.9C" used to become 35 and 9, and "12.50mg" lost its last zero.
- An independent review tried to make EIC say more than it knew, and succeeded in fourteen ways. Each is now closed and has a permanent test (`tests/test_eic_evidence.py`):
  - An answer you call wrong without knowing the right one is kept as evidence and never given again. One such case no longer produces a contrived rule that is then called tested. Rules now compete by total length, counting every known case they get wrong or leave open.
  - Answers whose rule was refuted are shown as in doubt, with lower confidence, until they are worked out again, and each gets its turn. An answer a worker had ready when its rule fell is not delivered. What people report during such a check is not overwritten.
  - The list of requests and each request agree on whether an answer was tested. The same outcome sent ten times counts once. The latest word on an example counts, and a sound rule rejected because of a wrong example returns when the example is corrected.
  - EIC says so when a request turns on a part of a method that no example has used, when its second interpreter disagrees, and when a number is of quite another size than any it was shown.
  - Work that keeps failing in a worker is set aside for growing pauses and the person is told. Opening a project in a second process leaves the deadlines of the first alone. A misspelt `EIC_SEED` is an error instead of a silent blank start.
  - How far evidence is trusted is learned per method. One rule that fails twelve times counts as one finding, not twelve, and the starting guesses give way only after five methods have been judged.
- A second independent review looked for wrong answers behind right rules, and for requests that stop or mislead the work for others. It confirmed eighteen faults. Each is closed and has a permanent test (`tests/test_eic_numbers.py`, `tests/test_eic_kinds.py`, `tests/test_eic_evidence.py`, `tests/test_evaluation.py` and the tests of the parts concerned):
  - Prices were often a cent off or came with four decimals, although the rule was right. EIC rounded halves to the even neighbour, gave up on the style of all examples if one did not follow it, and compared numbers instead of the text a person gets to see. In simulated kinds of request (tax, tips, averages) 9% to 55% of new answers were wrong in print. Halves are now rounded the way people do it, the style is the one most examples follow, and an answer counts as right only if its text says the same.
  - "12,5" was read as 125 and "1.234,50" as 1.2345, and the answers were called tested. A comma that does not leave groups of three digits now marks decimals.
  - A rule that forgot a small amount passed its tests, because 33.6 counted as a rounded way of saying 33.634. Only the stated number may be the rounded one.
  - 16^0.5 gave 1, and adding up the numbers in "3 and 4.5 and 2" gave 5, with both interpreters agreeing. Powers may now have decimals, and a method that needs whole numbers says so instead of passing over the others. "1,200" is one number and "−5" is negative.
  - A question about capitals was filed with sums because both began "What is", and drew a proven method into doubt. Requests now join a kind only if their wording says something in common with it. Where one kind turns out to hold two, and the examples that speak against the method share a word no other has, they get a kind of their own.
  - When a kind of request was read afresh, rules that had been refuted came back as rivals of the proven one. They are now carried over with it and judged on the same cases.
  - EIC never came to an end while examples kept arriving, because each one started its search over. A search now runs on as long as what it rests on still holds and covers most of what is known, and what it finds is tested on everything. An example every two seconds used to mean no answer within a minute. Now it takes about as long as without them.
  - One person's stop ended the search another person was waiting for, and a test cut off by it counted as failed, so a sound method could be lost. Stopping now ends only that person's work.
  - Asked about "medium" after seeing only "small" and "large", EIC answered at 86% confidence and was right in 2 of 36 cases. It now notices a word in a place where the rule depends on the words it was shown, and asks.
  - The worker kept free for answers was given requests that hold a search of their own, and proven answers waited five seconds. Such requests now go to the other workers.
  - Forty people waiting for their answers blocked the server for everybody, and eight did over MCP. 400 can wait now while others are served.
  - An answer whose rule had been replaced by a shorter one said that its rule had been refuted. It now says what happened, and is worked out again if the new rule gives something else.
  - An exception that showed only behind the twelfth example kept aside was never learned from, and the same refuted rule was found again and again.
  - A request with a data field called "settle" was taken for the wish to settle, and stopped all work for that project.
  - EIC said that it would have guessed 7 of 12 cases right with the commonest answer, which includes the cases that made it the commonest. It now leaves out each case before it guesses it.
  - After a state had once been locked by another process, a change that failed midway was kept by half.
  - A few thousand brackets in one request raised an error that stopped all reading. Anything nested deeper than sixty levels is now taken for text.
  - The evaluation was kinder to EIC than it should be. With no wrong answer among those called tested it reported 100% to 100%, be it from one kind of request or from fifty. The bound now depends on the number of kinds, and seventeen without a wrong answer are needed to pass. Sessions that broke off were missing from three of the eight answers, and now count as the worst that could have happened. A gain in four kinds of request could pass for proof that experience helps. The assurance report believed a file of results. It now works out all answers from the runs themselves, and counts them only if they used the settings of the protocol, came after it was fixed, and measured the code that is there now.
- Two gaps the review had not seen came to light while these were closed. EIC could not find simple endings such as "add an s", and does so now within a second. Requests that were waiting when a method for their kind was found stayed where they were if they had been filed elsewhere, and are now taken up again.
- Projects now share the workers fairly. They went to whoever asked first, and a project that was searching asked again the moment a worker was free. With three projects at once, one kept two of three workers for as long as it liked, another got next to nothing, and a kind of request that takes six seconds alone was not solved in thirty. The next free worker now goes to whoever has had least. A search also goes back to the worker that remembers it. Before, 79 of 178 passes went to one that did not, and began again from nothing or from an older state; repeated work is now 2% to 4% of all searching. Answers that someone waits for may still go ahead, by up to 30 seconds of work, and pause a search in any project for that.
- A first try on twelve kinds of request from emergency care, written for this purpose and answered over HTTP, got 8 completely right and showed four things EIC could not do at all. It has general means for each now (`bridge/eic/scales.py`, `tests/test_eic_scales.py`), and none of them knows a clinical rule:
  - Answers with several parts, where a later part rests on an earlier one ("12, moderate"), are worked out one part after the other.
  - Results that depend on how large something is. EIC looks for an amount that puts the examples in an order in which every result has a stretch of its own, and sets the limits between them.
  - Amounts that multiply and divide with a constant that no request mentions, such as drops per minute from volume, hours and drop factor, however the result is rounded.
  - Constants are written in the simplest way the examples allow. A temperature is now converted by `(F - 32) / 1.8` where EIC used to say `0.56 F - 18.23`, which is wrong for some temperatures. Numbers that every request mentions ("above 0.9") are tried before others.
- EIC knows what its examples leave open about such constants. The ends of the range they allow stand beside the rule as rivals, and an answer that would be different at either end is not called tested. The same holds for an amount further out than any example, where another result may begin, and for equals in a ranking that no example has put in order. The less a rule saves over listing the results, the longer EIC looks for others that fit as well.
- Comparing the repaired version with the one before it on 52 kinds of request caught two faults the repairs had brought in, before any measurement rested on them. One "-0.0" among 24 sorted lists, or one number with an exponent, made EIC take all numbers in the answers for text, and two kinds it used to solve at once were lost. And turning a number into base 2 and reading it as a whole number again, over and over, made it grow without end and hung a search. Both have permanent tests.
- The reworked parts could stop dead: whoever waited for an answer held the bell while looking at the state, and whoever brought examples held the state while ringing the bell. A run over 52 kinds of request found it within a minute. The order is now fixed and tested.
- Searching goes by the clock of the person who waits. Passes are kept short enough to test what they find and tell it before that person leaves. New examples end the passes that rest on the old ones at once, and those no longer count as searching with the new ones, which used to make EIC ask for more examples before it had looked at the last. Stopping a request, asking for the best answer so far, or arriving while EIC studies takes effect at once, because workers now listen while they work.
- The controller no longer runs any method itself. One step of it learned a rule afresh for each of 24 cases before it could go on, and everybody waited, up to 29 seconds. Workers do this now. The state shows the controller's slowest steps, and any above half a second is recorded.
- Running a program leaves no circular references behind. Each of the tens of thousands of evaluations a second left about ten objects that only the garbage collector could clear, which took a quarter of every search and grew as a worker aged: the same search took 6, then 10, then 16 seconds in one worker. The new evaluator gives the same results and messages on 305,616 random programs, and gets through 3% to 45% more of them in a fixed time.
- When a rule turns out wrong, the next search starts from it as well as from nothing. The cases that speak against it are put in view, so the faulty part can be found. The independent search never sees it.
- A rule that came close is carried over when its kind of request is read afresh, by matching the quantities of the old reading with those of the new one. Corrections used to teach nothing in such cases, because the old rule spoke of quantities that no longer existed.
- Rules are trimmed before they are judged: every part that can be left out without changing a single known case is left out. One rule had grown a factor that was always 1, and got new requests wrong because of it.
- A rule with exceptions no longer loses its place because a few bad reports come in a row. It stays until something explains all known cases in fewer words, and that includes always giving the commonest answer. Before this, 20 corrections could leave EIC with nothing to offer where it had been right 15 times out of 20. When nothing better than the commonest answer is known, EIC says so, and gives it only as a guess and only when asked. A weak rule leaves only when it is right in fewer than one case in ten. It used to enter and leave at the same mark, one in five, so ordinary bad luck threw it out and left people without an answer.
- A way of searching is given up only if it had time and stopped by itself. The last turn in every slice of time is often cut to nothing, and four turns followed by such a sliver used to retire it for good. A rule that is now found in 0.7 seconds in every run was often not found in 40, and one kind of request was solved in one run out of four and is now solved in all of them.
- Rules that differ from request to request are now learned inside each one. A request such as "this gauge turns 2 into 7, 5 into 16 and 9 into 28, what will it make of 20?" carries its own examples, and EIC had a method for that which never worked: the worker kept free for answers had not loaded any way of searching, so the method failed every test there. No earlier full run had put it into service once. Its answers now also get a real second opinion. Before, the second interpreter repeated what the first had stored. How long EIC looks for the rule inside a request depends on how long the person can wait, from 1.5 to 5 seconds.
- Requests without a single word, such as "3, 5, 7, ?", are recognised by their layout. Each used to count as a new kind of request, so nothing learned from earlier ones was used.
- EIC names steps it does not understand only where it has understood at least one step in several cases. It used to take any list of words for a list of steps, and asked people to explain words that were no steps at all.
- What EIC learned in practice misled it about real requests. It took from its own exercises not only what each operation is good for but also which approach to try first, and the mix of approaches in made-up problems is an accident: on kinds of request it had not seen, the approach that worked got less effort than equal shares would have given it. The choice of approach is now learned from solved requests only, every kind counts the same however long it took, and the choice is used only once it has foreseen what solved kinds it was not shown. The same test drops an inherited judgement that points the wrong way.
- EIC stops practising once more practice adds nothing (8,000 lessons with the parts it has), so an idle machine rests, and a request solved meanwhile is still learned from.
- An answer that can be worked out at once no longer waits for a search to end. If every worker is busy, the longest search pauses for it and goes on afterwards where it was. Methods that take long to test are tested away from the worker kept for answers, and one slow method cannot use up the time of the others.
- The evaluation gives every kind of request a project of its own in the blank and the misled condition. In one project EIC goes on learning during the test, so it was blank for the first kind only, and the comparison hid most of what it asks about: whether experience with other kinds helps.
- The evaluation was reviewed too, and several of its marks were too easy to pass. It now compares with the commonest answer as well as with copying, lets no kind weigh more than another, judges three levels of confidence apart, leaves EIC alone once before correcting it to see what time alone does, counts sessions that break off, and holds reuse against every method EIC offered. It reports right answers as well as wrong ones. It is saved after every session, never repeats a kind, and records which experience EIC started from. The misled condition now differs from the blank one in judgement only. The runner and its statistics are tested against stand-ins whose ability is known, including four that look able and are not.
- The evaluation asks all new requests even if the very first one stayed unanswered. It used to count the other twenty as wrong without asking them, which was unfair to methods that learn afresh inside each request and fail on some.
- A trial run of the whole evaluation caught two faults that would have flattered EIC. Every project of the blank condition was refused because its name contained a space, and those sessions would have counted as failures of the blank start. The run now stops at once if a project is refused. EIC also gets the same time to think before the first of the two repeated question sets, so work still under way no longer counts as what time alone does.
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
