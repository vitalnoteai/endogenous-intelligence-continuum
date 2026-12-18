---
id: BCSO:0281
label: Redundancy
module: M18
parent: System quality
constraints: A06, A53, A55
predicates: none
links:
  - BCSOR:025 BCSO:0044 | contributes to: substitutable spares keep a function within target when one component fails
  - BCSOR:027 BCSO:0092 | moderated by: a common-cause failure defeats redundant copies together and removes their protective value
  - BCSOR:025 BCSO:0283 | contributes to: redundant pathways are one source of reserve that can be routed across a network
  - BCSOR:004 BCSO:0013 | has function: redundancy is defined against a named required function
---
# BCSO:0281 Redundancy

## 1. Identity
ID BCSO:0281, label Redundancy, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent System quality.
RC-3.0 definition: "Availability of multiple sufficiently substitutable components or pathways of the same kind and mechanism capable of supporting the same required function, under a substitutability test declared by the domain profile."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dispositional quality of a system relative to a required function: how many sufficiently substitutable supports it has. Parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a required function, the set of substitutable components or pathways of the same kind and mechanism, the substitutability test the domain profile declares, and the number that can fail before the function is lost. Paired kidneys, the dual blood supply of the liver, and two large-bore intravenous lines in a trauma patient are instances.
- Degeneracy BCSO:0282: structurally different supports with overlapping function. Redundancy requires supports of the same kind and mechanism. Test: are the supports of the same kind and mechanism? If yes, redundancy; if different mechanisms reach the same function, degeneracy.
- Reserve capacity BCSO:0050: spare capability beyond demand, which may sit in a single component; redundancy needs more than one support.
- Slack BCSO:0059: unused margin; redundant components can be fully loaded.
- Robustness BCSO:0044: the outcome redundancy contributes to.

## 4. Necessary conditions
- A named required function.
- Two or more supports for it, of the same kind and mechanism. One support, however large, is not redundancy, and supports that reach the function by different mechanisms are degeneracy BCSO:0282.
- Each support, alone or in a declared subset, sufficient to keep the function within its target. If every support is needed, the system is not redundant.

## 5. Required attributes
- `function_ref`, `supports[]`, `substitutability_criterion` (the test declared by the domain profile), `k_of_n` (how many of n are needed), `common_cause_groups[]`, `scale` (A53), `access_route` and `switchover_time` (A55), `time`.

## 6. Connections
- is_a System quality (release parent).
- contributes to (BCSOR:025) BCSO:0044 Robustness: one kidney sustains excretory function after loss of the other.
- moderated by (BCSOR:027) BCSO:0092 Common-cause failure: hypotension underperfuses both kidneys at once, so paired kidneys give no protection against shock-induced acute kidney injury.
- contributes to (BCSOR:025) BCSO:0283 Network reserve: two venous access routes give two delivery paths for blood products.
- has function (BCSOR:004) BCSO:0013 Function: redundancy is always counted for a function; the same kidneys are redundant for excretion but not for erythropoietin production if both are diseased.
- Incoming: Dependency BCSO:0008, Robustness BCSO:0044 and Resilience BCSO:0077 are moderated by it.

## 7. Domain profile bindings
Not warranted: redundancy is a domain-neutral quality; engineering standards define redundancy architectures, but those bindings belong to an engineering domain profile.

## 8. Physiological exemplar
After unilateral nephrectomy the remaining kidney increases its filtration, and excretory function is maintained [S1, high]. The liver receives about three quarters of its blood from the portal vein and one quarter from the hepatic artery, so loss of one supply is partly tolerated [S1, high]. In haemorrhage care, ATLS teaches two large-bore peripheral intravenous lines, so that loss of one does not interrupt resuscitation [S2, high].

## 9. Failure and pathophysiology
Redundancy fails by common cause: a single upstream event disables all copies. Shock lowers perfusion pressure to both kidneys together, so paired kidneys offer no protection against shock-induced kidney injury [S1, high] [authoring judgment]. It also fails silently: loss of one copy leaves the function normal, so a latent loss of redundancy is invisible until the second copy fails [S3, moderate].

## 10. Observables and measurement
Counted, not measured: number of functioning supports n and number required k for a function, from imaging, function tests or inventory. In engineering, common-cause susceptibility is quantified with a beta factor, the fraction of failures that affect all channels [S4, moderate].

## 11. Temporal behaviour
Redundancy can erode over time without any change in function; the switch from one support to another has a latency that must be within the function's tolerance [S3, moderate] [authoring judgment].

## 12. Clinical reasoning use
Question: if this support fails, is there another, and does any single event threaten all of them? Ignoring it produces false reassurance from normal function in a patient who has lost redundancy, such as a single functioning kidney, who is then exposed to nephrotoxic contrast and hypotension. [authoring judgment]

## 13. Intervention and pharmacological evidence
Establishing two large-bore intravenous lines, or intraosseous access when peripheral access fails, provides redundant vascular access for haemorrhage resuscitation [Evidence: guideline] [S2, high].

## 14. Non-biological realization
Dual-redundant or triple-modular-redundant control channels in safety-related systems, with common-cause failure analysis [S4, moderate]. Mapping kind: structural; TM0.

## 15. Mathematical representation
For n independent supports each available with probability p and k needed, the probability the function is supported is Σ_{j=k}^{n} C(n,j) pʲ(1−p)^{n−j}. With a common-cause fraction β, the independent model overstates availability; a beta-factor model splits each failure rate into (1−β)λ independent and βλ common-cause [S4, moderate].

## 16. Parameters and ranges
- portal venous fraction of hepatic blood supply | f_portal | about 0.75 | dimensionless | [S1, high]
- large-bore peripheral intravenous lines recommended in haemorrhagic shock | n_IV | 2 | count | [S2, high]

## 17. Computational realization
A `Redundancy` record `{function_ref, supports, k_of_n, substitutability_criterion, common_cause_groups, switchover_time, scale}`. RT05 (semantic validator) refuses to count supports that share a common-cause group as independent. RT11 (monitor) raises an obligation when the number of functioning supports falls to k, even though the function is still met. RT09 (assurance kernel) can block an action that would disable the last spare. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Redundancy in its release source; it feeds robustness and reserve reasoning that predicates read indirectly.

## 19. Executable check
`redundancy(function)` refuses to report n > k when supports share an undeclared common cause, refuses a substitute that has not been shown sufficient for the function under the profile's declared substitutability test, refuses a support whose kind or mechanism differs from the others (that is degeneracy BCSO:0282), and refuses a redundancy count with no named function.

## 20. Falsifier
If, after loss of one declared support, the function left its target in most cases at the stated demand, the supports were not sufficiently substitutable and the redundancy claim is wrong.

## 21. Competency questions
- How many supports does this function have, and how many must remain?
- Which single event could disable all of them?
- Has redundancy been lost while function looks normal?

## 22. Axiom bindings
- A06 Reserve contextuality: redundant capacity is a form of reserve defined against function and demand.
- A53 Scale binding: redundancy at organ level (two kidneys) differs from redundancy at nephron level.
- A55 Network reserve semantics: switching to a redundant pathway takes time and routing.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on renal function, hepatic circulation and acute kidney injury; chapter/page not verified; verified 2026-12-18.
- S2: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter, vascular access; chapter/page not verified; verified 2026-12-18.
- S3: Kitano H, 2004, Biological robustness, Nature Reviews Genetics 5:826 to 837.
- S4: International Electrotechnical Commission, IEC 61508-6:2010 (edition 2.0), Functional safety of electrical/electronic/programmable electronic safety-related systems, Part 6: Guidelines on the application of IEC 61508-2 and IEC 61508-3, annex on common-cause failure; annex and page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C071 requires substitutes of the same kind and mechanism and names the domain profile as the place where the substitutability test is declared, so the boundary with Degeneracy BCSO:0282 no longer rests on degree of structural similarity alone. The release still sets no threshold for "sufficiently substitutable", so the redundancy count depends on the profile test. The RC-2.2 core, carried into RC-3.0 has no relation for "defeated by" a common cause; moderated by is used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
