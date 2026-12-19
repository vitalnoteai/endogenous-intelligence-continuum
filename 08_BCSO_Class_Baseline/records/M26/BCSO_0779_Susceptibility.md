---
id: BCSO:0779
label: Susceptibility
module: M26
parent: Disposition
constraints: A37, A50, A53
predicates: none
links:
  - BCSOR:005 BCSO:0081 | susceptibility is realized in a pathological process when the specified exposure occurs
  - BCSOR:098 BCSO:0288 | susceptibility is always specified relative to a named hazard or etiologic factor
  - BCSOR:105 BCSO:0579 | triggered by: realization of the disposition is triggered by exposure to the hazard
  - BCSOR:027 BCSO:0084 | moderated by: predisposing factors raise or lower susceptibility but are not the susceptibility itself
  - BCSOR:025 BCSO:0129 | susceptibility contributes to risk, together with the probability and intensity of exposure
  - BCSOR:094 BCSO:0276 | susceptibility is asserted at a declared scale (cell, individual, population) and not projected across scales without a rule
---
# BCSO:0779 Susceptibility

## 1. Identity
ID BCSO:0779, label Susceptibility, module M26 Population, Prevention & Functioning, RC-3.0 parent Disposition (upper level). Tier 1.
Definition (RC-3.0 additions): "A disposition of a system to develop a specified dysfunction when exposed to a specified hazard or etiologic factor."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A disposition: it exists whether or not the exposure happens, and is realized in a pathological process when it does. Parent Disposition fits. It is hazard-specific and dysfunction-specific: a person is not susceptible in general. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the hazard, the dysfunction, and the degree (often relative to a reference). Examples: a person with G6PD deficiency is susceptible to haemolysis on exposure to oxidant drugs or fava beans [S1, high]; a non-immune person is susceptible to measles infection; an anticoagulated patient is susceptible to major bleeding after minor trauma.
- Predisposing factor BCSO:0084: a factor that raises susceptibility (G6PD variant, age). Test: the factor is the cause of the disposition, the susceptibility is the disposition.
- Risk BCSO:0129: probability of the dysfunction over a horizon; it combines susceptibility with the chance of exposure. Test: a susceptible person never exposed has high susceptibility and low risk.
- Fragility BCSO:0284: a system quality of disproportionate loss under perturbation, not tied to one hazard.
- Robustness BCSO:0044 and Tolerance BCSO:0076: the opposite pole for a given hazard.
- Etiologic factor BCSO:0083: the hazard or cause acting on the susceptible system.

## 4. Necessary conditions
- A specified hazard or etiologic factor.
- A specified dysfunction that would follow exposure.
- A system bearing the disposition. Remove the hazard specification and "susceptible" has no content.

## 5. Required attributes
- `system_ref`, `hazard_ref`, `dysfunction_ref`, `degree` (relative to reference, or binary), `reference_ref`, `predisposing_factors[]`, `basis` (genotype, serology, history), `scale` (A53), `time` (A02).

## 6. Connections
- is_a Disposition (RC-3.0 parent, upper level).
- realized in (BCSOR:005) BCSO:0081 Pathological process: acute haemolysis.
- has hazard (BCSOR:098) BCSO:0288 Hazard: an oxidant drug such as rasburicase or primaquine.
- triggered by (BCSOR:105) BCSO:0579 Exposure: the drug reaching the red cells.
- moderated by (BCSOR:027) BCSO:0084 Predisposing factor: the G6PD variant and its residual enzyme activity.
- contributes to (BCSOR:025) BCSO:0129 Risk: risk of haemolysis depends on susceptibility and on whether the drug is given.
- valid at scale (BCSOR:094) BCSO:0276 Scale: individual susceptibility versus population susceptible fraction.

## 7. Domain profile bindings
Not warranted: susceptibility is coded through its specific basis (a genotype, an immune status, a drug allergy) and no single terminology code captures the general hazard-specific disposition.

## 8. Physiological exemplar
G6PD deficiency, affecting hundreds of millions of people worldwide, leaves red cells unable to regenerate enough NADPH to withstand oxidant stress; exposure to oxidant drugs, infection or fava beans triggers acute haemolysis [S1, high]. In the haemorrhage exemplar, older patients and those on chronic beta-blockers are more susceptible to decompensation for a given blood loss because chronotropic reserve is reduced. [authoring judgment]

## 9. Failure and pathophysiology
Susceptibility is realized when exposure occurs without the protection or avoidance it calls for. Reasoning failures: treating susceptibility as risk and ignoring exposure; treating it as general frailty rather than hazard-specific; transporting a population susceptible fraction to an individual (A37); and missing it because the predisposing factor was never tested [S1, high]. [authoring judgment]

## 10. Observables and measurement
Susceptibility is inferred from its basis: enzyme activity or genotype (G6PD), serology (immune status), history of prior reactions; directly, by the dose of a hazard needed to produce the dysfunction. Population susceptibility is the susceptible fraction of a population [S3, moderate].

## 11. Temporal behaviour
Can be lifelong (genotype), acquired and waning (immunity), or transient (an anticoagulant's effect lasting while the drug is present). [authoring judgment]

## 12. Clinical reasoning use
Question: is this system specially vulnerable to this hazard, and is the hazard about to be applied? Ignoring it gives a standard drug or dose to a susceptible patient [S2, high], or reads standard shock thresholds in a patient whose compensation cannot follow them. [authoring judgment]

## 13. Intervention and pharmacological evidence
Rasburicase can cause severe haemolysis in patients with G6PD deficiency and is contraindicated in them; patients at higher risk should be screened before use [Evidence: guideline] [S2, high]. Immunization reduces individual susceptibility, and once the immune fraction exceeds 1 − 1/R0 transmission declines in the population [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
Vulnerability of a model or agent to a specified class of inputs or attacks, for example a classifier susceptible to a specific adversarial perturbation, or a service susceptible to a known exploit; patching reduces it without any exposure having occurred. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Sus(s, h, d) = P(d occurs in s | exposure to h at reference intensity) relative to a reference system, or a dose-response threshold D_50(s, h) lower than reference. Risk over horizon H: Risk(s, d, H) = Σ_exposures P(exposure) × Sus(s, h, d). Population: susceptible fraction S/N; with basic reproduction number R0, transmission declines when S/N < 1/R0 [S3, moderate].

## 16. Parameters and ranges
- herd immunity threshold formula for basic reproduction number R0 | HIT | 1 − 1/R0 | proportion | [S3, moderate]
- measles herd immunity threshold, R0 about 12 to 18 | HIT_measles | about 92 to 94 | percent | [S3, moderate]

## 17. Computational realization
A `Susceptibility` disposition attached to a system, hazard and dysfunction. RT09 (assurance kernel) treats a known susceptibility as a hard or soft contraindication for actions that expose the system to the named hazard; RT05 (semantic validator) refuses a susceptibility with no named hazard; RT08 (planner) chooses alternatives or protection. [authoring judgment]

## 18. Predicate roles
No predicate names Susceptibility. A recorded susceptibility to the hazard of an action enters HardContraindication in P007 ActionAdmissible, and an unknown susceptibility status for a high-consequence exposure can trigger P016 SafeAbstentionRequired [S4, high]. [authoring judgment]

## 19. Executable check
`validate_susceptibility(s)` refuses one with no named hazard or dysfunction, refuses applying a population susceptible fraction to an individual as that individual's susceptibility, and returns UNKNOWN, not "not susceptible", when the basis was never tested (A12 spirit).

## 20. Falsifier
If systems recorded as susceptible to a hazard developed the dysfunction on exposure no more often than systems recorded as not susceptible, the disposition as recorded would not be real.

## 21. Competency questions
- To which hazards is this patient specially susceptible, and on what basis?
- Is the planned action an exposure to one of those hazards?
- What fraction of this population is susceptible, and is it above the transmission threshold?

## 22. Axiom bindings
- A37 Multi-scale consistency: individual susceptibility and population susceptible fraction are not interchanged without a rule.
- A50 Transportability burden: susceptibility estimated in one population is transported to another only with declared assumptions (variant frequencies differ).
- A53 Scale binding: a susceptibility claim names its scale.

## 23. Source register
- S1: Cappellini MD and Fiorelli G, 2008, Glucose-6-phosphate dehydrogenase deficiency, Lancet 371(9606):64 to 74.
- S2: US Food and Drug Administration, Elitek (rasburicase) prescribing information, boxed warning on haemolysis in G6PD deficiency (DailyMed; current revision to confirm).
- S3: Fine P, Eames K and Heymann DL, 2011, "Herd immunity": a rough guide, Clinical Infectious Diseases 52(7):911 to 916.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P016.

## 24. Known gaps and limitations
The link to Hazard uses has hazard (BCSOR:098), which the release declares for systems, interventions or processes; it is stretched here to a disposition. A relation "susceptible to" (disposition to hazard) would be cleaner. Wanted links: BCSOR:027 BCSO:0796 Reproduction number, Tier 2 (the population threshold depends on it). Tier 2 classes that will link in: Acquired protection BCSO:0781 (subclass), Population at risk BCSO:0790 (members defined by susceptibility), Primary prevention BCSO:0793 (targets susceptibility; wanted link from that side: BCSOR:039 BCSO:0779). Unknown susceptibility is a frequent real case; the class has no attribute for "not tested" beyond UNKNOWN.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
