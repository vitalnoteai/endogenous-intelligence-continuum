# EIC workspace · 01 Vector Cut

**[Translate the continuum](translator/README.md)** opens a shared service model across all 28 modules. Try a different measurement, inspect any RC-3.0 record, or check the archived 30-domain budgets. See the [derivation](translator/DERIVATION.md) and [baseline](translator/BASELINE.md).

**[Solve a decision](verification/p11/decisions/WORKSPACE.md)** finds the best assignment from written constraints and finite options. Count all feasible and optimal choices, inspect one checked answer, then revise it with new evidence. The calculation runs locally.

**[Test an autonomous repair](verification/p11/WORKSPACE.md)** shows the [P11 comparison](verification/p11/RESULTS.md) with both AI reviewers' decisions, including regressions. Supply a table of examples to run local program search or check a proposed calculation. The skill runs offline.

**[Investigate a formula](verification/p10/WORKSPACE.md)** opens the signed [P10 studies](verification/p10/RESULTS.md). Enter 1 to compare all three accepted formulas with reference calculations, or attach new measurements to search for a formula and try to falsify its prediction.

**[Solve a written project](verification/p9/WORKSPACE.md)** takes a short English brief and a set of named files. Attach CSV data, supporting text, arrow diagrams or numeric specifications. Download the checked CSV, review the interpretation or revise a saved project. The [input guide](verification/p9/INPUT.md) describes what EIC can read. [Five examples](verification/p9/RESULTS.md#what-eic-delivered) show real submissions from the offline exam.

**[Test a service plan](verification/p8/WORKSPACE.md)** reopens a reviewed job in any of the 30 offline domains. Inspect the six decisions, see which controls EIC learned to measure, generate a fresh job or teach it a new installation. [Compare all three campaigns](verification/p8/MATRIX.md) and [see where preparation costs outweigh the savings](verification/p8/RESULTS.md).

**[Test a learning rule](verification/p7/RESULTS.md)** replays an attempt to change how observations are shared between cases. Inspect the parent and candidate rules, switch attempts, or provide [six new histories](verification/p7/WORKSPACE.md). The recorded charts show how much each rule learned at the same budget.

**[Diagnose a failure](verification/p6/README.md)** compares recorded steps with their inputs. [Try an incident](verification/p6/example.json) or enable **Missing method** to [reopen a mapping](verification/p6/retrieval.json). The result is a proposed correction. Only an independent check can approve it.

**[Combine learned methods](verification/p5/README.md)** tests whether two of the earlier methods can work together on an unfamiliar service. Run the [example](verification/p5/example.json), inspect which observations ruled out each alternative, and check which bank was read. **Review withdrawal** fills in a mapping ID. Running that request invalidates its dependent choices while retaining the historical record.

**[Build a reasoning method](verification/p4/README.md)** learns from three histories and generates a new decision program. Select it in the sidebar and run the example to see the inputs the old method missed. Change the calibration reading or withhold it to see how the plan changes. To run your own evidence, use the [example JSON format](verification/p4/example.json). Each test contains readings only. A prediction stays unverified until independently scored.

**[Check service evidence](verification/p2/README.md)** revises a plan after a changed observation. **[Choose measurements](verification/p3/README.md)** chooses the next reading using the cost of a wrong decision. All three tools save their evidence in project memory.

**[Evolve learning rules](verification/pilots/SUCCESSORS.md)** runs three fresh comparisons against the original learner and the preceding attempt. Start from a completed service rehearsal. Use **Check learning rules** on a finished experiment to find cost reversals and test a revised selection.

**[Test service plans](verification/pilots/README.md)** lets EIC develop one search procedure for simulated freight, water and manufacturing workloads. Inspect individual actions, costs, missing observations and infeasibility decisions.

**[Learn how to search](RESEARCH_LOOP.md)** develops a procedure, tests a change to the learning rule and checks the result after a memory reset. Try the new method on your own history or inspect a repair against competing methods.

**Test procedure transfer** on a qualified language study runs 720 fresh simulator executions across all 30 profiles. [Examiner results and transfer evidence](verification/examiners/README.md)

**[Open the working workspace](http://127.0.0.1:8714/)** · [Start the server, connect a client and inspect verification results](CONNECTIONS.md)

The local server exposes 51 skills. **Autonomous research** opens by default. Use it to [run all 30 original models on fresh inputs](NATIVE.md), compare predictions with independent replications and inspect decisions in **Project memory**. Select **Expand language** to let EIC [discover new operations and test them over three blocks](EVOLUTION.md). Select **Test frozen program** on an active study for a separate follow-up. These studies require the registered local ZIP and scientific dependencies.

**Discover** also offers [stream procedure discovery](STREAMS.md) and [reasoning over recorded evidence](REASONING.md). Use **Invent → Autonomous practice** to [learn numeric procedures in the dispatch simulator](LEARNING.md). These options work without the ZIP.

**Approved visual and interaction reference** · [Original handoff](reference/EIC-Reference.html) · [Interactive preview](preview/index.html) · [Verification](verification/README.md) · [Integration review](INTEGRATION.md)

Open either HTML file locally in a browser. The original is self-contained. Keep the preview beside the [brand directory](brand/) so its relative asset paths resolve. Both run offline without a build or credentials. Use a fresh browser profile to compare first visits. With the sample prompt, select **Working** to follow the demonstration, pause and resume, or select **Result** to inspect the editable model immediately.

**Use Vector Cut as the starting point.** Any part of the design or interaction can move or change as the product develops. Adapt the layout, controls, styling and flows when the work calls for it. Use comparisons to understand the impact. Bring consequential conflicts involving the architecture, scientific mechanisms or intended experience to the owner before deciding them.

The preview separates the [layout](preview/index.html), [styles](preview/workspace.css), [icons](preview/icons.js) and [example](preview/demo/) for reversible interface work. The live application uses the [112-page design register](verification/continuum/traceability.csv) and the [engineering kit runtime](bridge/kit/engine.py) for local experiments. Production commissioning remains open.

## Initial reference measurements

| Area | As supplied |
| --- | --- |
| Identity | The [outlined signature](brand/eic-vector-cut.svg) renders at 3:1 and the [symbol](brand/vector.svg) serves as the favicon. The mark and custom lettering each span the full gradient, from (0%, 90%) to (100%, 10%) through `#2675FF`, `#43EFE3`, `#BCFF74` at 0%, 50%, 100%. |
| Type and color | Space Grotesk display, Inter body. The [tokens](brand/tokens.json) specify background `#050F21`, surface `#0C1D33`, text `#ECF6FF`, action `#53EDDC`, secondary `#338CFF`, highlight `#B6FF78` and 10 px base radius. The stylesheet derives focus, hover, warning and selected states. |
| Signatures and icons | Header height for the signature is 38 px or 33 px at heights up to 820 px. Widths up to 800, 420 and 374 px override it with 30, 27 and 24 px. Replies use 27 px. Research, Discover, Invent and Validate use custom paths, with Lucide for the remaining actions. |
| Layout | At typical desktop widths the sidebar is 218 px and the conversation takes 40% with a 380 px minimum. At 1680 px the sidebar grows to 250 px. At 1230 px and below it becomes 190 px and the conversation minimum is 355 px. The header, capability strip and run controls stay available as the conversation and output scroll independently. |
| Compact navigation | At 1100 px and below the sidebar becomes a 236 px drawer. At 960 px search collapses to an icon. At 800 px conversation and output share one pane with tabs. The ribbon scrolls horizontally. Spacing tightens on narrow phones. |
| Work and feedback | Prompt, Working, paused work and Result share a request, context, sources, output, edits, evidence, exports and history. The workspace supports keyboard and pointer controls, manual view selection and automatic following. |
| Motion | Button colors 160 ms, drawer transform 180 ms, progress width 280 ms, spinner 1.4 s per rotation, toast opacity 200 ms. Reduced motion disables CSS animation and transitions. The demo turntable starts on explicit interaction. |

## Boundaries of the preview

The [station renderer](preview/demo/station.js) and [demo handlers](preview/demo/workspace.js) reproduce one local simulation. The prompt filter, settings, 30-second playback, sample projects, filenames, battery arithmetic and eight saved results belong only to that example. They must never determine the available tasks, execution steps, learned knowledge or answers of EIC.

The preview deliberately differs in two implementation details. Its file and suggestion handlers call `byId` because inline event handlers resolve `id` to the button's own property in Chromium. Its browser storage keys are separate so a preview session cannot replace the handoff's saved example. The original remains unmodified.

## Provenance

The owner supplied `EIC-Vector-Cut-Handoff.zip`. The HTML and all ten brand files were extracted byte for byte. The preview's three font files and site image were decoded from the HTML. The original carries the same signature, symbol and four custom paths. Preserve the [Inter](brand/OFL.txt), [Space Grotesk](brand/SpaceGrotesk-OFL.txt) and [Lucide](brand/lucide-LICENSE.txt) notices.

| Source | SHA-256 |
| --- | --- |
| Supplied ZIP | `9f4d106c6b67a9668d5b8a88125b7a62696e3e939ef2199b6ea6eb12ca2ddab9` |
| Approved HTML | `67745235fcea7dcc69eb8fad207ab1b320f5c65bc3e3901ca2cd6630bd82e95a` |

The HTML checksum identifies the original comparison source. The default visual test reports differences for review. Its optional `--exact` mode checks whether a build reproduces this particular handoff.
