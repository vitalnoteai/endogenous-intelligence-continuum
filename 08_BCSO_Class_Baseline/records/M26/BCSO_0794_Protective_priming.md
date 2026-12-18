---
id: BCSO:0794
label: Protective priming
module: M26
parent: BCSO:0793
constraints: A21, A22, A28, A36
predicates: none
links:
  - BCSOR:046 BCSO:0781 | priming is expected to produce acquired protection against the specific hazard, with a declared persistence
  - BCSOR:026 BCSO:0757 | the protection is mediated by defense memory formed during the controlled exposure
  - BCSOR:039 BCSO:0750 | priming targets the adaptive defense, which generates and retains specific detectors
  - BCSOR:123 BCSO:0587 | administered by route: the priming agent enters by a declared route (intramuscular, oral, intranasal)
  - BCSOR:048 BCSO:0149 | priming has adverse effects, usually local and transient, rarely serious
  - BCSOR:025 BCSO:0791 | coverage with priming contributes to population immunity
---
# BCSO:0794 Protective priming

## 1. Identity
ID BCSO:0794, label Protective priming, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0793 Primary prevention. Tier 2.
Definition (RC-3.0 additions): "A primary prevention intervention that exposes a system to a controlled, non-harmful form of a threat to induce acquired protection."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process (an intervention) that works through the system's own adaptive defense: it supplies a controlled exposure, and the system supplies the protection. Parent Primary prevention fits when it is given before natural exposure; post-exposure priming (a tetanus booster after a wound, rabies post-exposure vaccination) strains the parent, see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance names the threat, the priming agent and its form (live attenuated, inactivated, subunit, toxoid, mRNA), the schedule, the route, and the expected protection and persistence. Examples: two-dose measles-mumps-rubella vaccination; tetanus toxoid; adversarial training of a classifier.
- Preconditioning BCSO:0336: a sub-damaging stressor raising resistance to a later, stronger one, usually non-specific and short-lived (ischaemic preconditioning). Test: priming induces protection specific to the threat it mimics and relies on defense memory.
- Hormesis BCSO:0334: a biphasic dose-response, not an intervention aimed at a specific threat.
- Acquired protection BCSO:0781: the result; priming is one route to it, natural infection the other.
- Passive protection (antibody or antitoxin given): transfers protection without exposure to a threat form; not priming.
- Primary prevention BCSO:0793 (parent): other members act on exposure, which priming does not.

## 4. Necessary conditions
- A controlled form of the threat (attenuated, inactivated, fragment, or encoding). Without the threat form the intervention is not priming.
- The form is non-harmful at the dose given in the intended recipients; a live attenuated vaccine is contraindicated where it is not (severe immunodeficiency).
- The recipient's defense system can form memory; without it no acquired protection follows.

## 5. Required attributes
- `threat_ref`, `agent_form`, `schedule` (doses, intervals, boosters), `route`, `recipient_eligibility` (age, immune status, contraindications), `expected_protection` (efficacy or effectiveness with outcome), `persistence` and waning, `correlate_of_protection` if known, `adverse_effect_profile`, `time` (A02).

## 6. Connections
- is_a BCSO:0793 Primary prevention (RC-3.0 parent).
- expected to produce (BCSOR:046) BCSO:0781 Acquired protection: reduced susceptibility to measles after two MMR doses.
- mediated by (BCSOR:026) BCSO:0757 Defense memory: memory B and T cells formed after the controlled exposure.
- targets (BCSOR:039) BCSO:0750 Adaptive defense: the system that varies, selects and retains specific detectors.
- administered by route (BCSOR:123) BCSO:0587 Administration route: MMR subcutaneous or intramuscular, oral poliovirus vaccine oral.
- has adverse effect (BCSOR:048) BCSO:0149 Adverse effect: fever, local reactions, rarely febrile seizure.
- contributes to (BCSOR:025) BCSO:0791 Population immunity: enough primed members protect the unprimed.

## 7. Domain profile bindings
Not warranted: priming is coded through the specific vaccine product or procedure (CVX, SNOMED CT procedure codes), and no single code captures the abstract controlled-exposure intervention across domains.

## 8. Physiological exemplar
Measles vaccine: one dose of MMR is about 93% effective and two doses about 97% effective at preventing measles [S2, high]. In the trauma exemplar, a patient with a contaminated wound and an incomplete or outdated tetanus toxoid history receives a toxoid dose, priming or boosting antitoxin immunity; tetanus immune globulin is added for passive protection in tetanus-prone wounds when vaccination history is incomplete [S2, high]. [authoring judgment]

## 9. Failure and pathophysiology
Failure modes: primary vaccine failure (no response, as with maternal antibody interference in infants), secondary failure (waning), mismatch between the priming form and the circulating threat, and harm from a live agent in an immunocompromised recipient [S1, high]. Reasoning failure: treating receipt of priming as proof of protection without a correlate or outcome evidence [S1, high]. [authoring judgment]

## 10. Observables and measurement
Correlates of protection (for example antibody titre above a threshold) where established; vaccine efficacy in trials and effectiveness in observational studies, VE = 1 − RR; coverage in the population [S1, high].

## 11. Temporal behaviour
Protection develops over days to weeks after a dose, rises with boosters and may wane over years; persistence differs by agent form (live attenuated vaccines often give long-lasting protection) [S1, moderate].

## 12. Clinical reasoning use
Question: is this system protected against the threat, and by what route was protection acquired? Ignoring the class confuses receipt of a vaccine with protection and misses waning; in the ED it leads to missed tetanus prophylaxis in a wound patient with unknown status [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Two-dose MMR vaccination prevents about 97% of measles cases in vaccinated people [Evidence: observational] [S2, high]. Most vaccine-induced protection is mediated by antibodies, with T cells contributing; correlates of protection exist for some vaccines and not others [Evidence: mechanistic] [S1, high]. In machine learning, adversarial training with projected gradient descent attacks raises robustness to that attack class [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
Adversarial training, red-team inoculation and chaos engineering: a model is trained on controlled adversarial examples so it resists that attack class later; a service is exposed to injected faults so its failover paths are exercised [S3, moderate]. Mapping kind: functional; TM0. Robustness acquired this way is specific to the threat model, as in biology. [authoring judgment]

## 15. Mathematical representation
Sus_after(s, h) = Sus_before(s, h) × (1 − VE(t − t_dose)), with VE(τ) the protection at time τ since the last dose, typically rising to a peak then waning, for example VE(τ) = VE_max × exp(−λ τ) after the peak. Population: protected fraction p = coverage × VE; population immunity when p > 1 − 1/R0 [S4, moderate].

## 16. Parameters and ranges
- vaccine efficacy or effectiveness | VE | 1 − RR (vaccinated versus unvaccinated attack rate) | proportion | [S1, high]
- measles vaccine effectiveness, one MMR dose | VE_MMR1 | about 93 | percent | [S2, high]
- measles vaccine effectiveness, two MMR doses | VE_MMR2 | about 97 | percent | [S2, high]

## 17. Computational realization
A `ProtectivePriming` intervention with threat, agent form, schedule and expected protection curve. RT08 (planner) schedules primary series and boosters; RT05 (semantic validator) refuses a live agent for a recipient flagged as severely immunocompromised; RT09 (assurance kernel) records protection status as UNKNOWN, not protected, when history is absent (A12 spirit). [authoring judgment]

## 18. Predicate roles
No predicate names Protective priming. It is an action evaluated by P007 ActionAdmissible (eligibility and contraindications such as live vaccine in immunodeficiency) [S5, high]. [authoring judgment]

## 19. Executable check
`validate_priming(x)` refuses an instance with no named threat or agent form, refuses a live attenuated agent where the recipient is recorded as severely immunocompromised, and refuses an inference "protected" from receipt alone when the schedule is incomplete.

## 20. Falsifier
If primed systems became infected or failed on later exposure to the matched threat as often as unprimed systems, the expected acquired protection would not exist.

## 21. Competency questions
- Against which threat does this priming protect, and is the recipient eligible for this form?
- Is protection expected now, given doses received and time since the last dose?
- What coverage is needed for population immunity?

## 22. Axiom bindings
- A21 Adverse response monitoring: benefit and adverse reactions are monitored together.
- A22 Recovery persistence: protection is stated with a persistence horizon and waning.
- A28 Typed mapping: adversarial training is a functional analogue of vaccination, not a causal equivalent.
- A36 Reversibility awareness: a live agent cannot be withdrawn once given, which raises the evidence threshold in vulnerable recipients.

## 23. Source register
- S1: Plotkin SA, 2010, Correlates of protection induced by vaccination, Clinical and Vaccine Immunology 17(7):1055 to 1065.
- S2: Centers for Disease Control and Prevention, Epidemiology and Prevention of Vaccine-Preventable Diseases (the Pink Book), 14th edition, 2021, chapters on measles and tetanus (pages to confirm).
- S3: Madry A, Makelov A, Schmidt L, Tsipras D and Vladu A, 2018, Towards deep learning models resistant to adversarial attacks, International Conference on Learning Representations (ICLR).
- S4: Fine P, Eames K and Heymann DL, 2011, "Herd immunity": a rough guide, Clinical Infectious Diseases 52(7):911 to 916.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007.

## 24. Known gaps and limitations
Release finding: under parent Primary prevention (before onset), post-exposure priming (rabies post-exposure vaccination, tetanus toxoid after a wound) sits on the boundary: exposure has happened but the condition has not begun. The record treats onset of the condition, not exposure, as the boundary, which keeps it primary; the definition should say so. The definition's "non-harmful" is too strong: priming has known adverse effects; "attenuated, with acceptable harm" would be accurate. Targets Adaptive defense (BCSOR:039) is used because no relation says "induces" (intervention to a disposition it creates); a wished relation is "induces / induced by". The route link applies BCSOR:123, declared for administration events, to the intervention as a whole.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
