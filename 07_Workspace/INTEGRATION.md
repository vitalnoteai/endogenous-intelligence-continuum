# Integration review for the global rendering

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

**Status** · The questions below preserve the first review of `6efab3f`. The 20 December package supplied the architecture. See the [current local implementation and evidence](LEARNING.md) for what now runs and which production questions remain open.

## Questions for the architecture review

The [local skills and connection layer](CONNECTIONS.md) can already perform bounded operations through the browser, HTTP and MCP. Reconcile these interfaces with the final rendering. Dreamproof is a future downstream product of EIC. The observations below concern the original demonstration.

| Observation in the supplied workspace | Consequence to resolve against the rendering |
| --- | --- |
| Selecting Result or Show result can finish a run immediately. Saving an unfinished configuration can also invoke Result. | Decide what these controls expose while execution, verification or authorization is pending. A view switch cannot supply evidence of finished work. |
| Stop pauses the example. Reload reopens interrupted work paused. Replay restarts a timer, and completion can override Manual focus. | Establish what actually pauses, resumes, cancels or replays, which side effects can recur and when a user's chosen view changes. |
| Sliders and CSV import update the current state without adding the same history entry as a composer edit. The source tab can still say Loads.csv after an import. | Decide how source identity, revision history, invalidated evidence, recalculation and export follow a change. A result must never inherit evidence from a different revision. |
| An energy calculation can pass while ignoring power, weather, degradation and other constraints. The sample has no general failure, uncertainty or permission workflow. | Determine when a claim is supportable, partial, infeasible, rejected or awaiting authority, and how those distinctions appear throughout the interface. |
| Reported research results, distinct program lineages and development operators coexist in this tree. | Identify the exact implementation and version behind each responsibility in the rendering. The [release scope](../README.md#scope-and-limitations) excludes the complete proprietary simulator. Establish what is available for execution before choosing to reuse or reconstruct anything. |

Handle routine design improvements directly. Bring consequential conflicts to the owner before resolving them, with the relevant sources, effects and options.

## Capabilities to trace through the finished product

Follow one real request from its inputs and permissions through actual work, observations, errors, revisions, evidence and history. The groupings below describe today's demo. A capability may touch several scientific functions, change location or take another form.

| Surface | Current example | Evidence to seek in the integrated product |
| --- | --- | --- |
| Prompt, attachments, context and composer | A keyword filter and a 24-row CSV | The submitted request, authorized sources, assumptions, parameters and later corrections reach the same work in progress. |
| Chat, Research, Discover, Invent | Conversation, input list, pack comparison, exploded model | Show the actual request, sources, alternatives, generated artifacts and their provenance. Demonstrate work beyond the example vocabulary. |
| Validate, Analyze, Code | Hourly arithmetic, input chart, displayed formula | Trace measured inputs, executed computation, test scope, failure conditions, uncertainty and supporting evidence to the result revision. |
| Write, Images, Video, Audio, Slides | Markdown, site photo, turntable, speech and expanded view | Verify what each requested operation produces against the rendering. Check content, output format, accessibility, failures and export of the selected revision. |
| Build, editable output, source and test tabs | Parametric station with two sliders | Show the actual artifact and its dependencies. Exercise edits, re-evaluation, undo or revision handling where defined, and revisiting an earlier result. |
| Automate, Agents, Activity and run controls | Scenario settings, task list and timer | Trace runtime events, checkpoints, interruptions, denied operations, failures, retries and completion. Verify any external effects against authorization. |
| Home, conversations, projects, library, search, memory, connected apps, account and settings | Sample names, local actions and browser snapshots | Verify identity, scope, persistence, retrieval, isolation, access and deletion rules. Distinguish a saved conversation from a validated learned change. |

## Scientific checks

- The [manuscript](../01_Manuscript/Endogenous_Intelligence_Continuum_Corrected_2026.pdf), Figure 1 and §§3.3–3.5, describes one evolving state. Preserve typed dependencies, functional state, validated knowledge, learning, accessible resources, burden, evidence, uncertainty, provenance, context and external authority. Evaluate service access, burden stability and recovery together. Keep domain-specific units, constraints and deadlines explicit.
- [Supplement S1](../02_Supplement/Supplement_S1.pdf), pp. 2–6, describes the studied transition. Check forecast against no intervention and include cost. Distinguish predicted, prescribed and delivered actions. Sequential delivery and learning precede simultaneous updates from a shared snapshot. Reassess discrepancies. Check validation, retained function and authority before promotion. The supplement leaves action transforms, effect updates and promotion details to versioned executable source.
- The reported 17 functions, 28 initial dependencies and 19 lifecycle fields characterize the studied build. Reconcile them with the rendering. The [atlas](../03_Data/Thirty_Domain_Atlas.csv) and solar fixture are examples. Keep their labels, expected outcomes, scripts, timing and domain constants out of production reasoning.
- The [mechanism registry](../06_Competitive_Validation/phase_i/mechanisms/README.md) is development evidence. D01, OCRIR and Physenic have distinct identities. Preserve scope, units, resource costs, failure conditions and provenance for any reused mechanism. The [research recalculations](../04_Reproduction/README.md) reproduce stored statistics only.

## End-to-end acceptance after integration

1. Map each rendering responsibility to versioned executable code, observable events, affected views and a test. Identify missing interfaces, conflicting requirements and unverifiable claims before implementing those decisions.
2. Repeat the visual matrix with matched inputs and equivalent actual states. Include loading, interruption, rejection, uncertainty, failure and recovery where defined. Exercise keyboard, touch, desktop and phone flows through the real runtime.
3. Freeze the build and starting state before exposing independently prepared tasks and verifiers. Keep final cases separate from development, fitting and promotion. Include unfamiliar problem families, changed assumptions, insufficient evidence and infeasible requests. Do not put evaluator answers, scenario branches or task-specific solution templates in the runtime.
4. Run through the user interface, inspect actual outputs with independent checks, reopen the work, change an input and verify that evidence and exports track the right revision. Record failures and resource costs alongside successes. Distinguish an end-to-end functional pass from a transfer or comparative claim. For the latter, consult the [transfer protocol](../06_Competitive_Validation/phase_i/protocols/transfer/README.md) on independent custody, matched budgets, resets, ablations and task-native measures.

No production run or unseen-task evaluation is claimed at this stage.
