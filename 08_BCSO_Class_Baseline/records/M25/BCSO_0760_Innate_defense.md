---
id: BCSO:0760
label: Innate defense
module: M25
parent: BCSO:0295
constraints: A05, A09, A12, A58
predicates: none
links:
  - BCSOR:120 BCSO:0768 | binds: pre-encoded detectors bind conserved threat-associated patterns
  - BCSOR:105 BCSO:0759 | triggers: innate recognition starts the inflammatory response
  - BCSOR:044 BCSO:0750 | precedes: innate defense acts first and licenses the adaptive response
  - BCSOR:111 BCSO:0758 | inhibits: barriers and rapid effectors prevent establishment and replication
  - BCSOR:019 BCSO:0756 | perturbed by: capsules, interferon antagonists and leukotoxins defeat it
  - BCSOR:071 BCSO:0227 | has latency: innate defense acts within minutes to hours, setting the response floor
---
# BCSO:0760 Innate defense

## 1. Identity
ID BCSO:0760, label Innate defense, module M25 Defense, Immunity & Repair, parent BCSO:0295 Defense mechanism (RC-3.0 draft addition, Tier 2).
Definition: "Defense mechanism using pre-encoded detectors and effectors that act rapidly on first exposure with broad, fixed specificity."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A mechanism: detectors, effectors and the control relations joining them. Parent Defense mechanism BCSO:0295 fits directly. [authoring judgment]

## 3. Scope and distinctions
Instances: epithelial and mucosal barriers, the complement system, pattern-recognition receptors (Toll-like, NOD-like and RIG-I-like receptors), neutrophils and macrophages, natural killer cells, antimicrobial peptides, the interferon response [S1, high].
- Adaptive defense BCSO:0750: detectors generated and selected during exposure. Test: is detector specificity fixed in the germline or generated somatically?
- Inflammatory response BCSO:0759: the process by which innate effectors are deployed at a site; this class is the standing capability.
- Threat-associated pattern BCSO:0768: what the pre-encoded detectors bind.
- Defense memory BCSO:0757: trained innate immunity gives the innate arm a retained change, which blurs the classical boundary; the record treats it as memory borne by innate cells rather than as adaptive defense [S2, moderate].
- Self-tolerance BCSO:0766: innate self-sparing is largely structural (complement regulatory proteins, MHC class I recognition by natural killer cells), not acquired, so it is not self-tolerance in the acquired sense.

## 4. Necessary conditions
- Detectors and effectors encoded before exposure.
- Action on first exposure, without a prior selection step.
- Broad, fixed specificity: the detector recognizes a class of threats, not one variant.

## 5. Required attributes
- `arm` (barrier, complement, phagocyte, natural killer, interferon), `detectors` with recognized pattern classes, `effectors`, `latency`, `capacity` measure, `time` (A02).

## 6. Connections
- is_a BCSO:0295 Defense mechanism (parent).
- binds (BCSOR:120) BCSO:0768 Threat-associated pattern: the recognition event that starts the mechanism; binding alone asserts no consequence, which is why the triggers link is separate.
- triggers (BCSOR:105) BCSO:0759 Inflammatory response: recognition starts local recruitment.
- precedes (BCSOR:044) BCSO:0750 Adaptive defense: innate antigen presentation and costimulation license the adaptive response days later.
- inhibits (BCSOR:111) BCSO:0758 Infection: barriers and rapid effectors prevent entry, establishment and replication.
- perturbed by (BCSOR:019) BCSO:0756 Defense evasion: capsules conceal patterns, interferon antagonists suppress signalling, leukotoxins destroy effectors.
- has latency (BCSOR:071) BCSO:0227 Latency: minutes to hours, which is the floor on time-to-response for any threat and the reason the adaptive latency matters.

## 7. Domain profile bindings
Clinical profiles bind the components that are measured: complement components and CH50 have LOINC analytes, neutrophil count is standard, and inborn errors of innate immunity are enumerated in the IUIS classification [S3, moderate] [S4, high].

## 8. Physiological exemplar
A breached barrier after trauma is the exemplar: skin and mucosal integrity is the first innate arm, and its loss at a wound or at an intravascular catheter site is the commonest portal of entry in a resuscitated patient. Within minutes complement is activated on the organism's surface, opsonizing it and generating C3a and C5a; neutrophils arrive within hours and phagocytose; antimicrobial peptides act at the surface [S1, high]. Asplenia removes a major innate filter and leaves patients at risk of fulminant encapsulated-organism sepsis, which is why vaccination and antibiotic prophylaxis follow splenectomy, including splenectomy for trauma [S5, high].

## 9. Failure and pathophysiology
Fails by barrier breach (wounds, catheters, mucositis), by component deficiency (terminal complement deficiency and Neisseria infection; chronic granulomatous disease and catalase-positive organisms), by neutropenia, and by evasion [S4, high] [S6, high]. Innate defense is also the main source of defense-induced damage, since neutrophil proteases and oxidants are indiscriminate [S1, high]. The reasoning error is treating a normal neutrophil count as an intact innate arm when the breached element is a barrier or a complement component (A12) [authoring judgment].

## 10. Observables and measurement
Neutrophil count (x 10^9/L) and function (oxidative burst by dihydrorhodamine), complement CH50 and AH50 (functional units) and individual components, interferon-stimulated gene signatures, and barrier integrity by inspection and device review [S4, high] [S3, moderate]. Barrier status is a clinical observation rather than an assay and is the element most often left unrecorded [authoring judgment].

## 11. Temporal behaviour
Barriers act continuously; complement activates within minutes; neutrophil recruitment peaks at about 24 to 48 hours; the interferon response rises within hours [S1, high]. The mechanism has no latency-reducing memory in the classical account, and trained immunity modifies magnitude rather than latency and lasts months [S2, moderate].

## 12. Clinical reasoning use
Question: is the first line intact, and which part of it? It drives catheter and wound review as a defense question rather than a nursing one, predicts organism classes from the deficient component (encapsulated organisms in asplenia and complement deficiency, catalase-positive in chronic granulomatous disease), and sets the expectation that for the first days of a new threat the innate arm is all the patient has [S4, high] [S5, high].

## 13. Intervention and pharmacological evidence
Asplenic patients receive pneumococcal, meningococcal and Haemophilus influenzae type b vaccination and, in defined groups, antibiotic prophylaxis [Evidence: guideline] [S5, high]. Granulocyte colony-stimulating factor shortens neutropenia and reduces febrile neutropenia in high-risk regimens [Evidence: guideline] [S6, high]. Complement inhibition with eculizumab treats complement-mediated disease and raises meningococcal risk, requiring vaccination before treatment, which is a direct demonstration of the arm's protective function [Evidence: guideline] [S7, high]. Barrier care (catheter bundles, early removal) reduces bloodstream infection [Evidence: observational] [S8, high].

## 14. Non-biological realization
Static rules and signature filters: a firewall ruleset, a signature-based antivirus engine, input validation and hard-coded guardrails that act on first encounter with a known pattern and do not learn [authoring judgment] [S9, high]. Mapping kind: functional; TM0. The counterpart carries pre-encoding, speed, fixed breadth and the vulnerability to evasion by pattern change; it does not carry the effector-mediated collateral damage unless the rule's action is destructive, which is the auto-remediation case.

## 15. Mathematical representation
Clearance of an inoculum P by a fixed-capacity effector pool: dP/dt = r·P − (V_max·P)/(K_m + P), a saturable term, so there is a critical inoculum P* above which replication outruns clearance; P* rises with V_max (effector capacity) and falls with r (replicator growth rate). Latency enters as a delay tau before V_max is available at the site: clearance begins at t = tau, and the inoculum at that moment is P_0·exp(r·tau), which is why speed matters more than capacity for fast replicators.

## 16. Parameters and ranges
- latency of the innate response at a site | tau_innate | minutes to hours | hours | [S1, high]
- neutrophil influx peak after an acute insult | t_PMN_peak | about 24 to 48 | hours | [S1, high]
- absolute neutrophil count below which innate cellular defense is severely impaired | ANC_severe | below 0.5 | x 10^9/L | [S6, high]
- critical inoculum above which replication outruns a fixed clearance capacity | P_star | agent-specific | colony-forming units | [authoring judgment]

## 17. Computational realization
An `InnateDefense` capability record `{arm, detectors, effectors, latency, capacity, status}`. RT05 refuses an "innate defense intact" assertion that rests on one arm's measure when another arm is the suspected breach, and refuses to treat barrier status as unknown-equals-normal (A12); RT09 treats an indwelling device as a declared standing breach with a review obligation; RT11 uses the latency floor to keep the first days of a new threat flagged as innate-only. [authoring judgment]

## 18. Predicate roles
No predicate names Innate defense in its source basis. Its capacity is read by P005 ReserveAdequate where a profile declares defense as a reserve, and a documented breach contributes to P007 ActionAdmissible decisions for procedures that cross barriers [authoring judgment].

## 19. Executable check
`validate_innate_defense(d)` refuses an instance whose detectors are described as generated during exposure, refuses a claim of intact innate defense with no barrier assessment, refuses a latency longer than the declared innate floor, and refuses to infer adaptive licensing where innate activation is documented absent.

## 20. Falsifier
If a host with every pre-encoded arm documented intact failed to respond at all to a first encounter with an organism bearing a canonical conserved pattern, the "acts rapidly on first exposure" condition would fail. Conversely, if a response to a first exposure required days and showed detector specificity change, it was adaptive, not innate.

## 21. Competency questions
- Which innate arm is breached, and what organism class does that predict?
- How long until adaptive defense can contribute, and is the innate arm sufficient until then?
- Is the mechanism being evaded rather than failing?

## 22. Axiom bindings
- A05 Action is not success: an active innate response does not mean the threat is contained.
- A09 Many-to-many manifestation: one innate signature follows many triggers.
- A12 Uncertainty explicitness: an unassessed arm, especially a barrier, is unknown rather than normal.
- A58 Adversarial distinction: evasion of fixed detectors is a selected strategy, not noise.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; innate immunity chapters; edition and page to confirm.
- S2: Netea MG et al., 2016, Trained immunity: a program of innate immune memory in health and disease, Science 352(6284):aaf1098.
- S3: Regenstrief Institute, LOINC, complement component and CH50 analytes; code list to confirm.
- S4: Bousfiha A et al., 2022, The 2022 update of the IUIS phenotypical classification of human inborn errors of immunity, Journal of Clinical Immunology 42(7):1508 to 1520.
- S5: Rubin LG et al., 2014, 2013 IDSA clinical practice guideline for vaccination of the immunocompromised host, Clinical Infectious Diseases 58(3):e44 to e100; asplenia section.
- S6: Freifeld AG et al., 2011, Clinical practice guideline for the use of antimicrobial agents in neutropenic patients with cancer: 2010 update by the Infectious Diseases Society of America, Clinical Infectious Diseases 52(4):e56 to e93.
- S7: Soliris (eculizumab) US prescribing information, Alexion Pharmaceuticals, DailyMed; boxed warning on serious meningococcal infection and vaccination requirement; label version and section to confirm.
- S8: Pronovost P et al., 2006, An intervention to decrease catheter-related bloodstream infections in the ICU, New England Journal of Medicine 355(26):2725 to 2732.
- S9: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
Innate defense and Inflammatory response BCSO:0759 are the standing capability and its deployment, and the release gives no relation that says so; acts through, used in BCSO:0759's record, is the nearest available and reads as if two subsystems were connected. Trained innate immunity contradicts "fixed specificity" in magnitude if not in specificity, and the release has no place for it except as Defense memory BCSO:0757 borne by innate cells. Barriers are the arm with the highest clinical yield and the least representation: they are structures, not detectors or effectors, so they fit the definition only loosely. Release finding: the eculizumab label (S7) was not opened in this session; the boxed warning and vaccination requirement are stated from knowledge and graded high for stability. Wanted link (Tier 3): has member BCSO:0772 Detector repertoire for the pre-encoded receptor set.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
