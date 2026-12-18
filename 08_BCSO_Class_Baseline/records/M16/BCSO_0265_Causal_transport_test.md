---
id: BCSO:0265
label: Causal transport test
module: M16
parent: Planned process
constraints: A29, A30, A40, A50, A59
predicates: none
links:
  - BCSOR:035 BCSO:0113 | the test discriminates between the hypotheses that the claim transports and that it fails to transport
  - BCSOR:075 BCSO:0100 | the test produces an evidence item: agreement or disagreement of transported prediction and target result
  - BCSOR:018 BCSO:0264 | constrained by: the test is designed against a declared transportability assumption, which it evaluates
  - BCSOR:076 BCSO:0244 | the test follows a pre-declared protocol fixing estimand, comparison and decision criterion before results are seen
---
# BCSO:0265 Causal transport test

## 1. Identity
ID BCSO:0265, label Causal transport test, module M16 Causal, Counterfactual & Transport Semantics, RC-3.0 parent Planned process.
RC-3.0 definition: "An empirical or formal test designed to evaluate whether a causal or mechanistic claim transports across a declared source-target boundary."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A planned process: a designed procedure with a protocol, an input claim and assumption, and an output result. Parent Planned process fits.

## 3. Scope and distinctions
Instances: (empirical) comparing the CRASH-2 effect, reweighted to a target population's distribution of time to treatment and severity, with a target-setting trial's estimate for the same estimand; benchmarking an observational target-trial emulation against a randomized trial [S1, high] [S2, moderate]; (formal) checking in a selection diagram whether the target effect is identifiable from source experiments and target observations [S3, high].
- Transportability assumption BCSO:0264: the proposition being tested.
- Diagnostic test BCSO:0119: discriminates among clinical hypotheses about a patient; a transport test discriminates between transport and failure of transport for a claim.
- Validation obligation BCSO:0211: the requirement that a test be passed before a permission level; the transport test is the process that can discharge it.
- External validation of a prediction model: tests predictive performance transport, not causal effect transport.

## 4. Necessary conditions
- A declared claim, source and target.
- A declared transportability assumption under test.
- A prespecified comparison and decision criterion (what agreement counts as passing). Without a criterion, the result cannot refute anything (A30).

## 5. Required attributes
- `claim_ref`, `assumption_ref` (BCSO:0264), `source_profile`, `target_profile`, `test_type` (empirical benchmark, formal identifiability, negative control, sensitivity), `protocol_ref` (BCSO:0244), `estimand`, `decision_criterion` (equivalence margin or overlap requirement), `result`, `date`, `version`.

## 6. Connections
- is_a Planned process (RC-3.0 parent, upper level).
- discriminates among (BCSOR:035) BCSO:0113 Hypothesis: transports versus does not transport.
- has result (BCSOR:075) BCSO:0100 Evidence item: the test's outcome.
- constrained by (BCSOR:018) BCSO:0264 Transportability assumption: the test evaluates that assumption.
- uses procedure (BCSOR:076) BCSO:0244 Measurement procedure: the pre-declared protocol.

## 7. Domain profile bindings
Not warranted: transport tests are study-specific procedures, and no external terminology codes them as a class.

## 8. Physiological exemplar
PATCH-Trauma can be read as an empirical test of whether early tranexamic acid's benefit transports to prehospital use in severe trauma in mature systems: its primary outcome, survival with favourable functional outcome at 6 months, did not improve, while early mortality was lower as a secondary finding [S4, moderate]. The test is informative only for the estimand it shares with the source; CRASH-2's outcome was death within 4 weeks, so the comparison is partial [S5, high] [authoring judgment].

## 9. Failure and pathophysiology
Transport tests fail by comparing different estimands (outcome or horizon mismatch), by being underpowered so that "no significant difference" is read as successful transport, by choosing the criterion after seeing results, and by testing only populations near the source [S1, high] [S6, moderate].

## 10. Observables and measurement
Outputs: transported estimate with uncertainty, target estimate with uncertainty, their difference, and whether it lies within a prespecified margin; covariate overlap metrics between source and target [S1, high] [S7, moderate].

## 11. Temporal behaviour
A transport test is dated; its result applies to the target as it was when tested, and must be repeated when practice or population shift. [authoring judgment]

## 12. Clinical reasoning use
Question: has anyone checked that this evidence holds in settings like ours? Ignoring the class leads to adopting interventions on the strength of foreign evidence without asking whether a transport test exists, or to treating one null target trial as proof the effect never transports. [authoring judgment]

## 13. Intervention and pharmacological evidence
The PATCH-Trauma result for prehospital tranexamic acid illustrates how a target-setting randomized trial can qualify the transport of an in-hospital effect [Evidence: RCT] [S4, moderate].

## 14. Non-biological realization
Before deploying a policy learned in one data centre to another, an operator runs a staged A/B test in the target site, with a prespecified margin on latency and error rate [S8, moderate]. Mapping kind: identity/reuse for the test construct; claims transported between physiology and engineering remain heuristic, TM0, until such a test exists.

## 15. Mathematical representation
Empirical: test H0: |θ_target − θ_transported| ≥ δ against H1: |θ_target − θ_transported| < δ (equivalence within margin δ), with θ_transported = Σ_l θ_source(l) P(L = l | S = 0) [S1, high]. Formal: decide whether P(y | do(a), S = 0) is identifiable from P(v | do(a), S = 1) and P(v | S = 0) under the selection diagram [S3, high].

## 16. Parameters and ranges
- equivalence margin for transport | δ | declared per estimand before the test | units of the estimand | [authoring judgment]
- covariate overlap requirement | min P(S = 1 given L) | greater than 0 for all target strata | probability | [S1, high]

## 17. Computational realization
A `TransportTest` planned-process record with protocol, criterion and result. RT05 refuses a test whose criterion is declared after the result; RT11 opens a validation obligation (BCSO:0211) when a transport assumption is used in a high-consequence profile and closes it only on a passing test result; RT12 replays the test from pinned data and code. A failing result is attached as a counterexample to the transport assumption. [authoring judgment]

## 18. Predicate roles
No release predicate names BCSO:0265. A passing transport test is the kind of target-domain evidence P012 MappingEntitled checks for translated claims, so the test's result is an indirect input to it. [authoring judgment]

## 19. Executable check
`validate_transport_test(t)` refuses a test without a declared assumption, without a prespecified decision criterion, or with mismatched source and target estimands; refuses to record "transports" from a non-significant difference without an equivalence margin.

## 20. Falsifier
If transport decisions made without tests proved as reliable, against later target-setting trials, as decisions made with prespecified transport tests, the claim that the test adds decision value would be refuted.

## 21. Competency questions
- Which transportability assumption does this test evaluate, and with what criterion?
- Do the source and target estimands match?
- Did the claim pass, fail, or remain undetermined?

## 22. Axiom bindings
- A29 Target-domain validation: the test is the validation in the target domain.
- A30 Counterexample obligation: the prespecified criterion names the observations that count against transport.
- A40 Falsifiability: the test is capable of showing failure of transfer.
- A50 Transportability burden: transport is evaluated against declared assumptions, not similarity.
- A59 Maturity-gated use: the permitted consequence level of a transported claim is bounded by test results and known counterexamples.

## 23. Source register
- S1: Dahabreh IJ, Robertson SE, Tchetgen Tchetgen EJ, Stuart EA and Hernán MA, 2019, Generalizing causal inferences from individuals in randomized trials to all trial-eligible individuals, Biometrics 75(2), 685 to 694.
- S2: Hernán MA and Robins JM, 2016, Using big data to emulate a target trial when a randomized trial is not available, American Journal of Epidemiology 183(8), 758 to 764.
- S3: Bareinboim E and Pearl J, 2016, Causal inference and the data-fusion problem, Proceedings of the National Academy of Sciences 113(27), 7345 to 7352.
- S4: PATCH-Trauma Investigators and the ANZICS Clinical Trials Group, 2023, Prehospital tranexamic acid for severe trauma, New England Journal of Medicine 389(2), 127 to 136.
- S5: CRASH-2 trial collaborators (Shakur H, Roberts I et al.), 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734), 23 to 32, doi:10.1016/S0140-6736(10)60835-5. Verified 2026-12-18.
- S6: Degtiar I and Rose S, 2023, A review of generalizability and transportability, Annual Review of Statistics and Its Application 10, 501 to 524.
- S7: Stuart EA, Cole SR, Bradshaw CP and Leaf PJ, 2011, The use of propensity scores to assess the generalizability of results from randomized trials, Journal of the Royal Statistical Society Series A 174(2), 369 to 386.
- S8: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press; chapter/page not verified. Verified 2026-12-18.

## 24. Known gaps and limitations
Release finding: no BCSOR relation means "tests" (from a test to the assumption it evaluates); BCSOR:018 constrained by is used. BCSOR:076 uses procedure targets Measurement procedure BCSO:0244, which is narrower than a test protocol. BCSOR:075 has result is typed for observation acts. RC-3.0 C088 repaired the broken hyphenation "source- target" carried over from RC-2.2 transcription, so field 1 quotes "source-target" and the record no longer reproduces the typo. Reading PATCH-Trauma as a transport test of CRASH-2 is the author's framing, not the trial's stated aim.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
