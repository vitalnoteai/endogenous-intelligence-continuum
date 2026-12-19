---
id: BCSO:0759
label: Inflammatory response
module: M25
parent: BCSO:0295
constraints: A08, A09, A21, A32
predicates: none
links:
  - BCSOR:105 BCSO:0753 | triggered by: damage-associated signals start the response in sterile injury
  - BCSOR:044 BCSO:0747 | precedes: the response initiates repair, which continues after it
  - BCSOR:111 BCSO:0748 | inhibited by: resolution terminates the response
  - BCSOR:024 BCSO:0746 | the response's effectors cause damage to the host's own components
  - BCSOR:028 BCSO:0353 | manifests as: a dysregulated systemic response manifests as multiple subsystem dysfunction
  - BCSOR:013 BCSO:0760 | acts through: the response deploys pre-encoded innate effectors at the site
---
# BCSO:0759 Inflammatory response

## 1. Identity
ID BCSO:0759, label Inflammatory response, module M25 Defense, Immunity & Repair, parent BCSO:0295 Defense mechanism (RC-3.0 draft addition, Tier 2).
Definition: "Defense process that recruits effectors, mediators and resources to a site of injury or threat to contain and eliminate the cause and initiate repair."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, despite the parent being Defense mechanism BCSO:0295, which the release registry defines as "a causal process or control structure", so a process reading is available under it. [authoring judgment]

## 3. Scope and distinctions
An instance is the recruitment of effectors, mediators and resources to a site: vasodilation, increased vascular permeability, neutrophil margination and extravasation, cytokine and eicosanoid release, with the classical signs of redness, heat, swelling, pain and loss of function [S1, high]. The trigger may be an infection or a sterile injury.
- Innate defense BCSO:0760: the standing mechanism of pre-encoded detectors and effectors; the inflammatory response is how it is deployed at a site, which is why this record links to it by acts through rather than by identity.
- Chronic defense activation BCSO:0751 (child): the response persisting past its trigger.
- Resolution BCSO:0748: its programmed termination.
- Stress response BCSO:0063: the systemic neuroendocrine response to a stressor, which accompanies but is not the same as local inflammation.
- Sepsis is not this class: sepsis is life-threatening organ dysfunction caused by a dysregulated host response to infection, so it is the pathological realization of an inflammatory response plus its consequences [S2, high].

## 4. Necessary conditions
- A site with injury or a recognized threat.
- Recruitment of effectors, mediators or resources to that site, beyond baseline.
- An aim of containment and elimination, with repair initiated; recruitment with no containment function is a different process (for example, allocation of flow to exercising muscle).

## 5. Required attributes
- `site`, `trigger_ref` (infection or damage signal), `extent` (local, regional, systemic), `mediators`, `effectors_recruited`, `phase` (initiation, amplification, resolution), `time` (A02).

## 6. Connections
- is_a BCSO:0295 Defense mechanism (parent).
- triggered by (BCSOR:105) BCSO:0753 Damage-associated signal: in sterile injury the response is started by signals from the host's own damaged components.
- precedes (BCSOR:044) BCSO:0747 Repair: the definition makes initiating repair part of the response, and repair continues after the response ends.
- inhibited by (BCSOR:111) BCSO:0748 Resolution: the active off-switch bounds its magnitude and duration.
- causes (BCSOR:024) BCSO:0746 Defense-induced damage: protease and oxidant release, oedema and thrombosis injure the host's own tissue; the model is declared with the claim.
- manifests as (BCSOR:028) BCSO:0353 Multiple subsystem dysfunction: the systemic, dysregulated form appears as concurrent dysfunction of coupled subsystems.
- acts through (BCSOR:013) BCSO:0760 Innate defense: the pre-encoded detectors and effectors are the interface through which the response acts.

## 7. Domain profile bindings
Clinical profiles bind the manifestations and the operational scores: SNOMED CT codes inflammation findings, LOINC codes C-reactive protein and procalcitonin, and Sepsis-3 with SOFA provides the operational definition for the dysregulated systemic case; the deprecated SIRS criteria remain in older records and should be mapped with their limitations stated [S2, high] [S3, moderate].

## 8. Physiological exemplar
Trauma with haemorrhage gives the sterile instance. Tissue injury and reperfusion release mitochondrial DNA and formyl peptides, neutrophils are activated and marginate, and within one to three days a proportion of patients develop acute respiratory distress syndrome, oxygenation index at or below 300 mmHg with bilateral infiltrates [S4, high] [S5, high]. The infectious instance is septic shock from intra-abdominal perforation: the same effector programme becomes systemic, vascular tone falls, and noradrenaline is titrated to a mean arterial pressure of 65 mmHg while the source is controlled [S2, high] [S6, high]. The two look alike because they share the effector programme, which is the clinical consequence of this class.

## 9. Failure and pathophysiology
Four failure modes: insufficient response (defense deficiency, blunted signs in neutropenia or steroid use), excessive or systemic response (septic shock, multiple subsystem dysfunction), failure to resolve (chronic activation), and misdirection at self (self-directed defense) [S1, high] [S2, high]. The reasoning error specific to this class is treating the response as the enemy: suppressing it while the threat is uncontained is the more dangerous mistake, and anti-inflammatory therapy in sepsis has repeatedly failed (A32) [S7, moderate] [authoring judgment].

## 10. Observables and measurement
Local: the classical signs, with temperature and swelling measurable. Systemic: white cell count and differential (x 10^9/L), C-reactive protein (mg/L), procalcitonin (ng/mL), lactate (mmol/L) as a perfusion rather than inflammation measure, and SOFA as the organ-dysfunction score [S2, high] [S3, moderate]. All systemic markers are nonspecific as to cause, so they measure the response, not the trigger (A09) [authoring judgment].

## 11. Temporal behaviour
Vascular changes within minutes, neutrophil influx over hours peaking at about 24 to 48 hours, monocyte and macrophage dominance by 48 to 72 hours, resolution over days where it succeeds; post-traumatic acute respiratory distress syndrome appears one to three days after the insult [S1, high] [S5, high]. Persistence past the declared acute horizon is Chronic defense activation BCSO:0751.

## 12. Clinical reasoning use
Question: is there an inflammatory response, where, how extensive, and what triggered it? It answers whether a deteriorating patient has a new source, whether a post-operative fever is expected sterile inflammation or infection, and whether a patient with blunted signs may still be severely infected. The commonest error is inferring infection from the response alone, which drives antimicrobial overuse; the mirror error is dismissing infection when the response is absent because the effectors are missing [S2, high] [S6, high].

## 13. Intervention and pharmacological evidence
In septic shock the guideline sequence is antimicrobials within one hour, fluid resuscitation, source control, and noradrenaline titrated to a mean arterial pressure of 65 mmHg; corticosteroids (hydrocortisone) are suggested for shock requiring ongoing vasopressors [Evidence: guideline] [S6, high]. Noradrenaline acts through alpha-1 adrenoceptor agonism with beta-1 inotropy, so it opposes the vasodilation the inflammatory mediators produce [Evidence: mechanistic] [S8, moderate]. Lung-protective ventilation at about 6 mL/kg predicted body weight reduces mortality where the response has injured the lung [Evidence: RCT] [S5, high]. Broad anti-inflammatory therapy in sepsis has not shown survival benefit across repeated trials [Evidence: RCT] [S7, moderate].

## 14. Non-biological realization
Localized incident response: on detecting a failing or compromised component, the platform isolates it, redirects traffic, scales out replacements and concentrates monitoring and engineers on the site, at the cost of degraded service elsewhere [authoring judgment] [S9, high]. Mapping kind: functional, with a control element; TM0. The counterpart carries recruitment, local cost, the containment aim and the overreaction failure mode; it does not carry the mediator chemistry, and the "initiate repair" clause maps only loosely onto post-incident remediation.

## 15. Mathematical representation
Mediator concentration M and effector influx E at a site, with trigger T: dM/dt = a·T + b·E − k_M·M (the amplification term b makes the response self-sustaining above a threshold), dE/dt = c·M − k_E·E. Containment is dT/dt = −gamma·E·T. The system has a resolving regime and a runaway regime separated by b·c versus k_M·k_E: when amplification exceeds decay the response continues after T reaches zero, which is the formal boundary between this class and Chronic defense activation BCSO:0751.

## 16. Parameters and ranges
- neutrophil influx peak after an acute insult | t_PMN_peak | about 24 to 48 | hours | [S1, high]
- oxygenation threshold defining acute respiratory distress syndrome | P/F | at or below 300 | mmHg | [S5, high]
- mean arterial pressure target in septic shock | MAP_target | 65 | mmHg | [S6, high]
- lactate threshold in the septic shock definition | Lac_shock | above 2 | mmol/L | [S2, high]
- noradrenaline infusion range used in shock, weight-based | R_NE | 0.01 to 1 | microgram/kg/min | [authoring judgment]

## 17. Computational realization
An `InflammatoryResponse` process record `{site, trigger_ref, extent, mediators, effectors, phase, interval}`. RT05 refuses to infer infection from the response and refuses "no inflammation" where the effectors needed to produce the signs are documented absent; RT09 blocks an action that suppresses the response while the threat is recorded as uncontained (A32); RT11 monitors containment and self-damage concurrently (A21); RT06 keeps the marker series so persistence past the acute horizon is visible. [authoring judgment]

## 18. Predicate roles
No predicate names Inflammatory response in its source basis. A dysregulated systemic response is one way the UncontainedCriticalFailure conjunct of P001 Viable becomes true, and the benefit-and-harm pair this class generates is what A21 requires P002 and P003 to be read against [authoring judgment].

## 19. Executable check
`validate_inflammatory_response(r)` refuses an instance with no site, refuses an inference from systemic markers to an infectious trigger, refuses a suppressive action plan while the trigger is recorded as uncontained, and refuses to classify a response persisting past the declared acute horizon as acute.

## 20. Falsifier
If a site with a verified live threat showed no recruitment of effectors, mediators or resources above baseline in a host with documented intact effectors, the class's necessary condition would fail for that case. Clinically, the useful near-falsifier is the opposite direction: eliminating the trigger should, in a resolving response, be followed by decay of the markers; a response that does not decay refutes the acute reading.

## 21. Competency questions
- Where is the response, how extensive is it, and what triggered it?
- Is the response containing the threat, or now the main injurer?
- Has it begun to resolve within the declared acute horizon?

## 22. Axiom bindings
- A08 Health beyond output: a patient whose numbers are held by an active systemic response is not stable in the sense health requires.
- A09 Many-to-many manifestation: the same response arises from infection, trauma, ischaemia and toxin.
- A21 Adverse response monitoring: containment and self-damage are monitored concurrently.
- A32 Safety priority: suppression is gated on the threat being contained.

## 23. Source register
- S1: Medzhitov R, 2008, Origin and physiological roles of inflammation, Nature 454(7203):428 to 435.
- S2: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S3: SNOMED International, SNOMED CT, inflammation findings; and Regenstrief Institute, LOINC, C-reactive protein and procalcitonin analytes; code lists to confirm.
- S4: Zhang Q et al., 2010, Circulating mitochondrial DAMPs cause inflammatory responses to injury, Nature 464(7285):104 to 107.
- S5: The Acute Respiratory Distress Syndrome Network, 2000, Ventilation with lower tidal volumes as compared with traditional tidal volumes for acute lung injury and the acute respiratory distress syndrome, New England Journal of Medicine 342(18):1301 to 1308; and ARDS Definition Task Force, 2012, Acute respiratory distress syndrome: the Berlin definition, JAMA 307(23):2526 to 2533.
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: Marshall JC, 2014, Why have clinical trials in sepsis failed?, Trends in Molecular Medicine 20(4):195 to 203.
- S8: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists chapter; edition and page to confirm.
- S9: Beyer B, Jones C, Petoff J and Murphy NR (eds), 2016, Site Reliability Engineering, O'Reilly; incident response chapters; page to confirm.

## 24. Known gaps and limitations
The definition packs four jobs into one class (recruit, contain, eliminate, initiate repair), and they dissociate: a response can recruit and fail to contain, or contain and fail to initiate repair, and no attribute in the release separates them. The relation set has no way to say that this class and Innate defense BCSO:0760 are the deployment and the standing capability of one system, so the record uses acts through, which reads as if they were distinct subsystems. Release finding: the weight-based noradrenaline range in field 16 is marked as authoring judgment, because the US label doses in microgram per minute (8 to 12 initially, then 2 to 4) rather than per kilogram per minute, and no source was opened in this session that states the weight-based range. Wanted link (Tier 3): triggers BCSO:0770 Debris clearance, and manifests as BCSO:0771 Defense hypersensitivity for the miscalibrated case.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
