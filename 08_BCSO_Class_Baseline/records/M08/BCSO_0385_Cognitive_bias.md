---
id: BCSO:0385
label: Cognitive bias
module: M08
parent: BCSO:0108
constraints: A11, A12, A26, A39
predicates: none
links:
  - BCSOR:117 BCSO:0172 | quality of: the reasoning agent whose heuristics or dispositions produce it
  - BCSOR:025 BCSO:0388 | contributes to: diagnostic error, as one contributor among knowledge and system factors
  - BCSOR:111 BCSO:0132 | inhibits: anchoring and premature closure impede revision when new evidence arrives
  - BCSOR:027 BCSO:0062 | moderated by: fatigue, workload and time pressure change how strongly heuristics distort
---
# BCSO:0385 Cognitive bias

## 1. Identity
ID BCSO:0385, label Cognitive bias, module M08 Diagnostic Reasoning, release parent BCSO:0108 Bias (RC-3.0 draft, Tier 2).
Definition: "A bias of a reasoning agent arising from a heuristic or disposition that systematically distorts hypothesis generation, evidence weighting or closure."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality (a disposition-linked systematic deviation) of a reasoning agent, realized in particular inferences. Parent Bias BCSO:0108 fits: bias in inference located in the reasoner rather than in data or sampling. [authoring judgment]

## 3. Scope and distinctions
Instances: anchoring (insufficient adjustment from an initial impression); premature closure (accepting a diagnosis before it is verified); confirmation bias (seeking or weighting evidence that supports the leading hypothesis); availability (overrating hypotheses that come easily to mind); diagnostic momentum (a label passed on becomes fixed); in language-model agents, sycophancy (shifting to the user's stated view).
- Bias BCSO:0108: the parent; selection bias and measurement bias are in the data, not the reasoner.
- Error BCSO:0513 and Diagnostic error BCSO:0388: outcomes; a bias is a tendency that may or may not produce an error in a given case.
- Knowledge deficit: not knowing a condition's presentation is not a bias, and in case reviews it is hard to separate from one.
- Noise BCSO:0107: random variability between or within judges; bias is systematic.

## 4. Necessary conditions
- A reasoning agent.
- A heuristic or disposition operating in its inference.
- A systematic direction of distortion in hypothesis generation, evidence weighting or closure, relative to a normative standard (for example Bayesian updating). Random error is not a cognitive bias.

## 5. Required attributes
- `bias_type` (from a declared taxonomy), `agent_ref`, `stage_affected` (generation, weighting, closure), `normative_standard`, `context` (workload, fatigue, interruptions), `evidence_of_operation` (how it was inferred), `assessed_at` (A02), `assessor` and whether blinded to outcome.

## 6. Connections
- is_a BCSO:0108 Bias (release parent).
- quality of (BCSOR:117) BCSO:0172 Agent.
- contributes to (BCSOR:025) BCSO:0388 Diagnostic error.
- inhibits (BCSOR:111) BCSO:0132 Diagnostic revision.
- moderated by (BCSOR:027) BCSO:0062 Stressor: fatigue and time pressure.
- Incoming: Independent reassessment BCSO:0391 is the main structural check against it.

## 7. Domain profile bindings
Not warranted: cognitive biases have no clinical terminology codes; taxonomies (Croskerry and others) are lists in the literature rather than coded vocabularies.

## 8. Physiological exemplar
Occult haemorrhage missed through anchoring. A 30-year-old man is brought in after a night-time assault, intoxicated and agitated, heart rate 124 beats/min, systolic pressure 112 mmHg. The triage note reads "intoxicated, aggressive"; the tachycardia is attributed to alcohol and agitation (anchoring), the low-normal pressure is read as reassuring, and the left lower rib tenderness is not linked to the spleen (confirmation bias and premature closure). Two hours later he is hypotensive with a splenic laceration [authoring judgment]. The physiology the anchor ignores is compensation: young adults keep systolic pressure until large losses, so tachycardia with a narrowed pulse pressure is the warning sign [S1, high].

## 9. Failure and pathophysiology
Cognitive factors were found in 74 percent of 100 internal-medicine diagnostic errors, often with system factors; premature closure was the commonest [S2, moderate]. A systematic review found cognitive biases associated with diagnostic inaccuracy and management errors, though studies were heterogeneous [S3, moderate]. The attribution is itself fragile: reviewers who know the outcome identify more bias in the same workup (hindsight), so case-review prevalence figures are uncertain [S4, moderate]. Biases are disputed as the main cause of error compared with knowledge deficits [S5, moderate].

## 10. Observables and measurement
Not directly observable. Inferred from vignette experiments (manipulating an anchor and measuring diagnostic shift), from case review (with outcome-blinded reviewers where possible) or from think-aloud protocols [S3, moderate] [S4, moderate]. For language-model agents, measured by the change in answer when a misleading initial hypothesis or user opinion is supplied. [authoring judgment]

## 11. Temporal behaviour
Operates at the moment of inference, in seconds to minutes; anchoring and diagnostic momentum persist across handoffs for hours to days as a label travels. Fatigue late in a shift is thought to increase reliance on heuristics. [authoring judgment]

## 12. Clinical reasoning use
Question: is my reasoning about this case being distorted, and where? Naming the bias identifies the stage at fault (generation, weighting or closure) and the matching check (a can't-miss list, a forced consideration of alternatives, an independent reassessment) [S6, moderate]. The error from ignoring it is to treat the first plausible story as verified.

## 13. Intervention and pharmacological evidence
Debiasing by education alone has weak evidence; checklists, forced consideration of alternatives and second opinions have mixed and modest evidence of reducing diagnostic error [Evidence: observational] [S7, moderate]. Reflective reasoning reduced the effect of an induced availability bias in residents in one controlled experiment [Evidence: RCT] [S8, moderate]. No drug acts on cognitive bias as such; sedating or intoxicating drugs in the clinician are a separate safety issue.

## 14. Non-biological realization
Anchoring on the first hypothesis, confirmation bias in tool-call selection, or sycophancy in a language-model agent: the agent's prior output or the user's framing distorts subsequent evidence weighting. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Relative to a normative posterior P*(h | E), a biased agent reports P̃(h | E) with E[P̃ − P*] ≠ 0 in a direction fixed by the bias. Anchoring: P̃_t = P̃_(t−1) + κ(P*_t − P̃_(t−1)) with κ < 1 (under-adjustment); confirmation: likelihood ratios for evidence favouring the leading hypothesis inflated by a factor γ > 1; premature closure: stop when P̃(h_1) > θ with θ below the normative stopping threshold. [authoring judgment]

## 16. Parameters and ranges
- proportion of internal-medicine diagnostic errors with a cognitive contributor | p_cog | about 0.74 | proportion of reviewed errors | [S2, moderate]
- anchoring adjustment rate | kappa_anchor | agent-specific, below 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `CognitiveBiasRisk` annotation on reasoning traces in RT07 (reasoning engine). RT11 (monitor) flags patterns (no alternative hypotheses recorded, evidence against the leading hypothesis not addressed, label inherited from a handoff); RT09 (assurance kernel) can require an independent reassessment before closure of high-stakes diagnoses; RT12 (provenance and replay) keeps the flag for later learning. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0385 in its source basis; bias is a property of the reasoner, while predicates take states and evidence as arguments.

## 19. Executable check
`check_bias_markers(trace)` reports anchoring and closure markers. It refuses closure of a high-consequence diagnosis when the trace records no alternative hypothesis and unaddressed evidence against the leading one, and refuses a bias attribution in case review when the reviewer was not blinded to outcome unless that is declared.

## 20. Falsifier
If manipulating an initial impression (anchor) in controlled vignettes produced no systematic shift in final diagnoses relative to a no-anchor control, anchoring would not operate as a cognitive bias in that population.

## 21. Competency questions
- Which bias markers are present in this reasoning trace, and at what stage?
- What check counters the bias identified?
- Was the bias attribution made blind to outcome?

## 22. Axiom bindings
- A11 Differential preservation: premature closure removes hypotheses before exclusion.
- A12 Uncertainty explicitness: anchoring collapses uncertainty into the first story.
- A26 Audit reconstructability: the reasoning trace must exist to detect bias.
- A39 Model-error allowance: the agent's own inference is a possible error source.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock chapter; edition and page to confirm.
- S2: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S3: Saposnik G, Redelmeier D, Ruff CC and Tobler PN, 2016, Cognitive biases associated with medical decisions: a systematic review, BMC Medical Informatics and Decision Making 16:138.
- S4: Zwaan L et al., 2017, Is bias in the eye of the beholder? A vignette study to assess recognition of cognitive biases in clinical case workups, BMJ Quality and Safety 26(2):104 to 110; details to confirm.
- S5: Norman GR, Monteiro SD, Sherbino J, Ilgen JS, Schmidt HG and Mamede S, 2017, The causes of errors in clinical reasoning: cognitive biases, knowledge deficits, and dual process thinking, Academic Medicine 92(1):23 to 30.
- S6: Croskerry P, 2003, The importance of cognitive errors in diagnosis and strategies to minimize them, Academic Medicine 78(8):775 to 780.
- S7: Graber ML et al., 2012, Cognitive interventions to reduce diagnostic error: a narrative review, BMJ Quality and Safety 21(7):535 to 557.
- S8: Mamede S et al., 2010, Effect of availability bias and reflective reasoning on diagnostic accuracy among internal medicine residents, JAMA 304(11):1198 to 1203.

## 24. Known gaps and limitations
Release finding: the parent Bias BCSO:0108 is defined over "observation, sampling, model, or inference", so cognitive bias fits as inference bias; but the definition says "arising from a heuristic or disposition", and heuristics are often accurate, so the class should be read as the systematic deviation, not the heuristic. No relation lets a check mitigate a quality of an agent (mitigated by BCSOR:099 takes a hazard, counteracts BCSOR:126 takes a mechanism), so Independent reassessment BCSO:0391 cannot be linked as the countermeasure; relation wished: "mitigates / mitigated by" for epistemic risks. Moderated by BCSO:0062 Stressor reads fatigue and time pressure as stressors on the agent; the evidence for that moderation is mostly observational. The exemplar case is constructed, not a published case.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
