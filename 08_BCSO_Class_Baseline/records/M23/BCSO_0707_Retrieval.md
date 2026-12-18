---
id: BCSO:0707
label: Retrieval
module: M23
parent: BCSO:0014
constraints: A02, A03, A44
predicates: none
links:
  - BCSOR:019 BCSO:0696 | perturbed by: competing memories impair retrieval (proactive and retroactive interference, retrieval-induced forgetting)
  - BCSOR:111 BCSO:0062 | inhibited by: acute stress and glucocorticoids impair retrieval of established long-term memories
  - BCSOR:025 BCSO:0673 | retrieving a trace strengthens it (testing effect), and can make it labile for reconsolidation
  - BCSOR:003 BCSO:0389 | retrieval of stored illness scripts participates in pattern-recognition diagnostic reasoning
---
# BCSO:0707 Retrieval

## 1. Identity
ID BCSO:0707, label Retrieval, module M23 Cognition & Learning, parent BCSO:0014 Process. Tier 2, RC-3.0 draft addition.
Definition: "A process that reactivates a memory trace, making its stored information available for use, cued by partial or associated input."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process. Parent Process fits. The trace retrieved and the cue are participants; the recalled content is the output. [authoring judgment]

## 3. Scope and distinctions
An instance needs a stored trace, a cue (partial input, associate, context), reactivation, and availability of the content for current use, at a time. A student recalling a drug dose when asked; an emergency physician who sees pallor, tachycardia and a narrow pulse pressure and retrieves the haemorrhagic shock script; a retrieval-augmented model fetching passages for a query [S1, moderate] are instances.
- Encoding BCSO:0684: forms the trace; retrieval uses it. Test for amnesia: does a cue restore recall? If so the trace was stored and retrieval failed [S2, high].
- Replay BCSO:0706: spontaneous, sequence-preserving reactivation during rest, not cued for current use.
- Forgetting BCSO:0691: loss of accessibility or content; retrieval failure is one route.
- Working memory BCSO:0715: holds retrieved content active; it is the destination, not the process.

## 4. Necessary conditions
- A stored trace. Without one, "recall" is confabulation or new inference.
- A cue, internal or external. The definition requires cueing.
- Availability for use: the content must become usable (reportable, guiding action). Reactivation with no availability is replay or priming.

## 5. Required attributes
- `trace_ref` and memory system, `cue` (type, overlap with encoding context), `time` (A02).
- `retrieval_mode` (free recall, cued recall, recognition) and `procedure` (A44).
- `output` (content retrieved), `accuracy` when checked, `confidence`, `latency`.

## 6. Connections
- is_a BCSO:0014 Process.
- perturbed by (BCSOR:019) BCSO:0696 Interference.
- inhibited by (BCSOR:111) BCSO:0062 Stressor: glucocorticoids.
- contributes to (BCSOR:025) BCSO:0673 Memory trace: testing effect and reconsolidation.
- participates in (BCSOR:003) BCSO:0389 Diagnostic reasoning mode: pattern recognition.

## 7. Domain profile bindings
Not warranted: retrieval is assessed by neuropsychological tests, but no domain profile in this release binds those test codes, and the class also covers machine lookup.

## 8. Physiological exemplar
Words that could not be freely recalled were recalled when category cues were given: the information was available (stored) but not accessible without the cue [S2, high]. Recall is best when retrieval cues match the encoding context (encoding specificity); divers recalled word lists better in the environment (land or underwater) in which they learned them [S3, high] [S4, high]. Retrieving a reactivated fear memory made it sensitive to protein-synthesis blockade in the amygdala, showing that retrieval can return a trace to a labile state [S5, high]. Stress-level glucocorticoids given shortly before testing impaired retrieval of spatial memory in rats and of word lists in humans [S6, high] [S7, moderate].

## 9. Failure and pathophysiology
Retrieval failure with intact storage (tip-of-the-tongue state, retrieval deficits in frontal-subcortical disorders, cue-responsive) versus storage failure (Alzheimer disease, where cueing helps little) [S8, moderate] [S9, high]. Retrieval-induced forgetting: retrieving some items impairs later recall of related unretrieved items [S10, high]. Retrieval under stress fails [S7, moderate]. Retrieval of the wrong script with high confidence is a mechanism of premature closure in diagnosis [authoring judgment].

## 10. Observables and measurement
Free recall, cued recall and recognition scores, with the difference between free and cued recall separating retrieval from storage failure, as in the Free and Cued Selective Reminding Test [S8, moderate]; recall latency; confidence ratings. In machines: recall at k, precision of retrieved passages. [authoring judgment]

## 11. Temporal behaviour
Retrieval takes hundreds of milliseconds to seconds. Accessibility declines with time since encoding and with interference [S10, moderate]. Repeated retrieval slows forgetting more than repeated study [S11, high]. After retrieval a trace may be labile for some hours [S5, moderate].

## 12. Clinical reasoning use
Question: is the memory not stored, or stored but not retrieved? Cued recall separates them in assessment of memory complaints. In diagnostic reasoning, retrieval of illness scripts drives fast pattern recognition, and retrieval of the first matching script can crowd out alternatives. Ignoring it misreads a retrieval deficit as dementia, or trusts a retrieved script without checking it. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Repeated testing improved long-term retention of medical teaching content compared with repeated study in a randomized trial among residents [Evidence: RCT] [S12, moderate].
- Cortisone given one hour before testing impaired retrieval of a previously learned word list in healthy humans [Evidence: mechanistic] [S7, moderate].

## 14. Non-biological realization
Retrieval-augmented generation, which fetches passages by dense-vector similarity to the query and conditions generation on them [S1, moderate]; content-addressable associative memory, where a partial pattern converges to a stored pattern [S13, high]; cache and database reads. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Associative retrieval in a Hopfield network: s_i ← sign(Σ_j w_ij·s_j), w_ij = (1/N)·Σ_μ ξ_i^μ·ξ_j^μ; a partial cue converges to the nearest stored pattern while load stays below about 0.14 to 0.15 N patterns [S13, moderate]. Similarity retrieval: return items i maximizing sim(q, k_i) = q·k_i / (|q|·|k_i|) [S1, moderate]. Storage-versus-retrieval index: cued recall minus free recall [S8, moderate].

## 16. Parameters and ranges
- Hopfield network capacity before retrieval breaks down | α_Hopfield | about 0.14 to 0.15 | patterns per unit | [S13, moderate]
- one-week recall after repeated testing versus repeated study in the original testing-effect study | R_test_1wk | about 61 versus about 40 | % of idea units | [S11, moderate]
- cue benefit for storage versus retrieval failure | ΔR_cue | form: cued recall minus free recall | items | [S8, moderate]

## 17. Computational realization
A `RetrievalEvent`: trace or source reference, cue, mode, output, confidence, latency, time. RT07 (reasoning engine) logs which stored schemas were retrieved for a case so that the differential shows what was and was not considered; RT05 (semantic validator) labels retrieved content as recalled (with source and version), never as a fresh observation (A03); RT06 (event-sourced state store) keeps the retrieved version so later changes to the store can be traced. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. Indirect: P006 EvidenceSufficient requires freshness and provenance; retrieved knowledge used as evidence must carry its source and version.

## 19. Executable check
Given an instance, verify a trace or source reference, a cue, a mode and an output with time. It refuses a retrieval claim with no stored source (confabulation risk), refuses retrieved content entered as an observation of the current state, and refuses a storage-failure conclusion when cued recall was not tested.

## 20. Falsifier
If cueing never recovered items that failed free recall, the availability-accessibility distinction (and so retrieval failure as separate from storage failure) would be wrong [S2, high]; if retrieval did not change later memory (no testing effect, no reconsolidation), the contribution link would be wrong [S11, high] [S5, high].

## 21. Competency questions
- Is this memory failure a storage or a retrieval failure?
- Which stored schemas were retrieved for this case, and which plausible ones were not?
- Was retrieved content labelled with its source and version?

## 22. Axiom bindings
- A02 State-time binding: retrieval occurs at a time and returns a trace laid down earlier.
- A03 Observation-state separation: recalled content is not a current observation.
- A44 Procedure dependence: free recall, cued recall and recognition give different answers about the same trace.

## 23. Source register
- S1: Lewis P et al., 2020, Retrieval-augmented generation for knowledge-intensive NLP tasks, Advances in Neural Information Processing Systems 33.
- S2: Tulving E and Pearlstone Z, 1966, Availability versus accessibility of information in memory for words, Journal of Verbal Learning and Verbal Behavior 5(4):381 to 391.
- S3: Tulving E and Thomson DM, 1973, Encoding specificity and retrieval processes in episodic memory, Psychological Review 80(5):352 to 373.
- S4: Godden DR and Baddeley AD, 1975, Context-dependent memory in two natural environments: on land and underwater, British Journal of Psychology 66(3):325 to 331.
- S5: Nader K, Schafe GE and LeDoux JE, 2000, Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval, Nature 406(6797):722 to 726.
- S6: de Quervain DJ, Roozendaal B and McGaugh JL, 1998, Stress and glucocorticoids impair retrieval of long-term spatial memory, Nature 394(6695):787 to 790.
- S7: de Quervain DJ, Roozendaal B, Nitsch RM, McGaugh JL and Hock C, 2000, Acute cortisone administration impairs retrieval of long-term declarative memory in humans, Nature Neuroscience 3(4):313 to 314.
- S8: Grober E and Buschke H, 1987, Genuine memory deficits in dementia, Developmental Neuropsychology 3(1):13 to 36.
- S9: Brown R and McNeill D, 1966, The "tip of the tongue" phenomenon, Journal of Verbal Learning and Verbal Behavior 5(4):325 to 337.
- S10: Anderson MC, Bjork RA and Bjork EL, 1994, Remembering can cause forgetting: retrieval dynamics in long-term memory, Journal of Experimental Psychology: Learning, Memory, and Cognition 20(5):1063 to 1087.
- S11: Roediger HL and Karpicke JD, 2006, Test-enhanced learning: taking memory tests improves long-term retention, Psychological Science 17(3):249 to 255.
- S12: Larsen DP, Butler AC and Roediger HL, 2009, Repeated testing improves long-term retention relative to repeated study: a randomised controlled trial, Medical Education 43(12):1174 to 1181.
- S13: Hopfield JJ, 1982, Neural networks and physical systems with emergent collective computational abilities, Proceedings of the National Academy of Sciences 79(8):2554 to 2558.

## 24. Known gaps and limitations
- Wanted link (Tier 3): BCSOR:105 triggers BCSO:0720 Reconsolidation, Tier 3, not in scope; the lability after retrieval is carried by the BCSOR:025 link to Memory trace for now.
- Wanted relation: "reactivates / reactivated by" between retrieval and a memory trace; BCSOR:025 contributes to captures only the strengthening effect.
- The Hopfield capacity of about 0.14 N is the standard result usually attributed to Amit, Gutfreund and Sompolinsky 1985; Hopfield 1982 reported about 0.15 N from simulation. The row should cite the analytic source after checking.
- The Roediger and Karpicke percentages are graded moderate; check against the paper before numeric use.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
