---
id: BCSO:0808
label: Outbreak
module: M26
parent: Event
constraints: A02, A14, A45, A53
predicates: none
links:
  - BCSOR:105 BCSO:0804 | triggered by: transmission above the replacement level produces case numbers in excess of baseline
  - BCSOR:018 BCSO:0384 | constrained by: which occurrences count is fixed by the case definition
  - BCSOR:102 BCSO:0796 | indicated by: an effective reproduction number above one indicates growth beyond baseline
  - BCSOR:082 BCSO:0247 | the excess is judged against an expected baseline frequency for the population, place and period
  - BCSOR:105 BCSO:0792 | triggers: an outbreak triggers population-level response (isolation, vaccination, source control)
  - BCSOR:074 BCSO:0801 | observed by: surveillance detects the excess and links it to action
  - BCSOR:003 BCSO:0790 | the population at risk participates as the denominator in which the excess is counted
---
# BCSO:0808 Outbreak

## 1. Identity
ID BCSO:0808, label Outbreak, module M26 Population, Prevention & Functioning, parent Event (RC-3.0 draft addition, Tier 3).
Definition: "The occurrence of cases in a population, place and period clearly in excess of the expected baseline frequency."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An event: a bounded occurrence in a population, place and period. The parent upper-level category Event fits. It is partly a declaration: the same case counts are an outbreak only against a declared expected baseline [authoring judgment].

## 3. Scope and distinctions
Instances: a norovirus outbreak on a ward; two cases of measles in a community where the disease is eliminated; a cluster of surgical site infections above the unit's baseline; a cholera epidemic; a correlated fault burst across service instances.
- Incidence BCSO:0787: the rate of new cases; an outbreak is an excess of it in a window.
- Transmission BCSO:0804: the process by which cases arise from cases; an outbreak is the population-level excess it can produce.
- Incident BCSO:0297: a violation of a safety invariant or governed boundary; an outbreak may be an incident in a healthcare organization, but the classes answer different questions.
- Cascade BCSO:0091: propagation of failure within one system; an outbreak propagates across members of a population.
- Common-cause failure BCSO:0092: the counterpart for a point-source outbreak, where many cases share one exposure without transmission between them.

## 4. Necessary conditions
- Cases, classified by a declared case definition.
- A declared population, place and period.
- An expected baseline frequency for that population, place and period, and case numbers clearly in excess of it. For an eliminated disease, baseline is zero and one or two cases suffice.

## 5. Required attributes
- `case_definition_ref` (confirmed, probable, suspected), `population_ref` and denominator, `place`, `period` (A02), `observed_count`, `expected_baseline` with its source (A45), `epidemic_curve`, `suspected_source` and mode of transmission, `scale` (A53).

## 6. Connections
- is a member of the upper-level category Event (release parent).
- triggered by (BCSOR:105) BCSO:0804 Transmission.
- constrained by (BCSOR:018) BCSO:0384 Case definition: the count depends on it.
- indicated by (BCSOR:102) BCSO:0796 Reproduction number: R_e above 1 indicates growth.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: the expected baseline.
- triggers (BCSOR:105) BCSO:0792 Population-level intervention.
- observed by (BCSOR:074) BCSO:0801 Surveillance: the reading is that surveillance observes the excess; Surveillance BCSO:0801 asked for this link.
- participates in (BCSOR:003) BCSO:0790 Population at risk: the denominator.

## 7. Domain profile bindings
Public health profiles bind outbreak reporting to notifiable disease systems and the International Health Regulations event notification criteria; case definitions come from national surveillance case definition catalogues [S1, high] [S4, moderate]. These bind the report, not the class.

## 8. Physiological exemplar
The classic case is John Snow's 1854 Broad Street cholera outbreak: cases clustered in place and time around one pump, far above the expected frequency, and removing the handle is the archetype of outbreak response [S2, high]. Severe cholera links to the shock exemplar: profuse secretory diarrhoea causes hypovolaemic shock, treated by rapid rehydration; WHO guidance uses intravenous Ringer's lactate for severe dehydration, with oral rehydration otherwise [S3, high].

## 9. Failure and pathophysiology
Detection failures: a baseline estimated from a period that already contained transmission; a case definition too narrow (missed cases) or too broad (pseudo-outbreak from increased testing); and clusters that are artefacts of surveillance intensity rather than of incidence [S1, high]. Attribution failures: inferring a common source from temporal clustering alone (A14) [authoring judgment]. Response failures: acting after the epidemic curve has already peaked.

## 10. Observables and measurement
Case counts by onset date (epidemic curve), attack rate (cases divided by population at risk), expected counts from historical data, R_e estimated from the curve, and descriptive epidemiology by person, place and time [S1, high]. Outbreak detection algorithms compare observed with expected counts (for example cumulative sums or historical limits methods) [S1, moderate].

## 11. Temporal behaviour
A point-source outbreak gives a single curve with a width of about one incubation period; propagated outbreaks give successive waves separated by the serial interval. Duration ranges from days (foodborne) to years (epidemics) [S1, high].

## 12. Clinical reasoning use
Questions: is this cluster above the expected baseline, and what source or chain explains it? For the clinician it changes pretest probability (a case definition in an outbreak raises the prior for the circulating agent) and triggers notification duties. Ignoring it treats cases one at a time and misses the shared source. [authoring judgment]

## 13. Intervention and pharmacological evidence
Outbreak response acts on the source and the chain: removing the source, isolation and infection control, and reactive vaccination. Reactive oral cholera vaccination is recommended by WHO alongside water, sanitation and treatment [Evidence: guideline] [S3, high]. Rapid rehydration is the life-saving treatment of severe cholera [Evidence: guideline] [S3, high]. Post-exposure prophylaxis (for example measles immunoglobulin or vaccine within defined windows) limits propagated spread [Evidence: guideline] [S4, moderate].

## 14. Non-biological realization
A correlated fault burst across service instances above the normal error baseline: the same bad deployment or dependency produces many instance-level failures in a window, and the response is source identification, isolation and rollback. The mode distinction holds too: a shared dependency is a point source, a cascading failure between instances is propagated. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Observed count O in a window against expected E from a baseline model (Poisson with mean E): an outbreak is declared when P(X ≥ O | X ~ Poisson(E)) < alpha, or when a standardized excess (O − E)/√E exceeds a threshold. Propagated growth follows new cases C_{k+1} = R_e · C_k per generation of length equal to the serial interval; the outbreak grows while R_e > 1 and dies out below 1. Attack rate = cases / population at risk. [authoring judgment]

## 16. Parameters and ranges
- threshold reproduction number for sustained growth | R_e_crit | 1 | dimensionless | [S1, high]
- width of a point-source epidemic curve | w_point | about one incubation period | time | [S1, high]
- measles basic reproduction number, classical estimates | R0_measles | about 12 to 18 | dimensionless | [S5, low]

## 17. Computational realization
An `Outbreak` event record `{case_definition_ref, population, place, period, observed, expected, baseline_source, curve, suspected_source, R_e}`. RT11 (monitor) runs the observed-versus-expected detection and raises the event; RT08 (planner) opens the response plan; RT05 (semantic validator) refuses an outbreak declaration with no expected baseline or case definition, and refuses a common-source attribution supported only by temporal clustering (A14); RT12 (provenance and replay) keeps the case definition version so counts remain comparable. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Outbreak; it is a population-level event, while the predicates evaluate one system's state.

## 19. Executable check
`validate_outbreak(x)` refuses a declaration with no expected baseline, refuses one whose case definition is not versioned, refuses an excess computed from a baseline period that overlaps the outbreak, and refuses a source attribution with no evidence beyond temporal clustering.

## 20. Falsifier
If the observed excess disappeared once case ascertainment (testing rate, case definition change) was accounted for, the outbreak declaration was wrong: a pseudo-outbreak from surveillance artefact rather than a real excess of cases.

## 21. Competency questions
- Is this count clearly in excess of the expected baseline for this population, place and period?
- Is the pattern point-source or propagated?
- Which response acts on the source or the chain, and is it still in time?

## 22. Axiom bindings
- A02 State-time binding: the period and the epidemic curve are time indexed.
- A14 Causal-claim burden: source attribution names its evidence, not only the clustering.
- A45 Reference contextuality: the expected baseline names its population and period.
- A53 Scale binding: the class is at population scale; individual cases are at system scale.

## 23. Source register
- S1: Centers for Disease Control and Prevention, 2012, Principles of Epidemiology in Public Health Practice, 3rd edition, Lesson 6: Investigating an Outbreak; https://www.cdc.gov/csels/dsepd/ss1978/index.html.
- S2: Snow J, 1855, On the Mode of Communication of Cholera, 2nd edition, John Churchill, London.
- S3: World Health Organization, cholera fact sheet and treatment guidance (rehydration and oral cholera vaccine); https://www.who.int/news-room/fact-sheets/detail/cholera; version date to confirm.
- S4: World Health Organization, 2005, International Health Regulations (2005), 3rd edition, WHO, Geneva.
- S5: Anderson RM and May RM, 1991, Infectious Diseases of Humans: Dynamics and Control, Oxford University Press; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition says "clearly in excess", which is a judgment with no declared threshold; the record carries a statistical criterion as authoring judgment, and the release should say that the baseline and threshold are declared. The class covers both propagated outbreaks (transmission) and point-source outbreaks (shared exposure, no transmission between cases), and the triggered-by link to Transmission BCSO:0804 holds only for the first; a point-source outbreak is nearer Common-cause failure BCSO:0092 at population scale. Outbreak sits under the upper-level Event with no population-event sibling, so the graph has no path from it to Population BCSO:0777 except through the participation link used here. Wished relation: "excess over" (observed to expected) and "has denominator".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
