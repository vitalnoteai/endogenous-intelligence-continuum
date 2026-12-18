---
id: BCSO:0765
label: Self-directed defense
module: M25
parent: BCSO:0081
constraints: A14, A21, A30, A32
predicates: none
links:
  - BCSOR:024 BCSO:0746 | effectors acting on the system's own components cause defense-induced damage
  - BCSOR:111 BCSO:0766 | inhibited by: intact self-tolerance prevents it
  - BCSOR:026 BCSO:0749 | mediated by: it proceeds through a discrimination that has misclassified self as nonself
  - BCSOR:028 BCSO:0093 | manifests as: organ-specific or systemic secondary dysfunction
  - BCSOR:019 BCSO:0754 | perturbed by: lifting a defense checkpoint releases self-directed effectors
  - BCSOR:126 BCSO:0524 | counteracted by: immunosuppressive mechanisms of action are chosen to oppose the self-directed effector programme
---
# BCSO:0765 Self-directed defense

## 1. Identity
ID BCSO:0765, label Self-directed defense, module M25 Defense, Immunity & Repair, parent BCSO:0081 Pathological process (RC-3.0 draft addition, Tier 2).
Definition: "Pathological process in which defense effectors target the system's own legitimate components after failure of self-tolerance."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process. Parent Pathological process BCSO:0081 fits: the process produces and maintains dysfunction and damage. [authoring judgment]

## 3. Scope and distinctions
Instances: type 1 diabetes (beta-cell destruction), rheumatoid arthritis, systemic lupus erythematosus, autoimmune haemolytic anaemia, Graves disease, and immune-related adverse events after checkpoint blockade, which are iatrogenic instances of the same process [S1, high] [S2, high].
- Defense-induced damage BCSO:0746: the resulting damage, whatever its cause. Self-directed defense is one route to it, and the only one whose differentia is target misdirection.
- Self-tolerance BCSO:0766: the state whose failure the definition names; its failure is necessary for the process by definition.
- Self-nonself discrimination BCSO:0749: the gating process; self-directed defense is what happens downstream of a false positive.
- Defense hypersensitivity BCSO:0771 (Tier 3): a disproportionate response to a harmless external stimulus; here the target is the system's own components.
- Chronic defense activation BCSO:0751: persistent activation with any target; most self-directed defense is also chronic, because the self-antigen cannot be eliminated.
- Alloimmune processes (transplant rejection, graft-versus-host disease) target components that are legitimate for the system but genetically foreign, which the definition's "own legitimate components" leaves ambiguous (field 24).

## 4. Necessary conditions
- Defense effectors acting on components the system declares as its own and legitimate.
- A failure of self-tolerance upstream, whether spontaneous or induced.
- Resulting damage or dysfunction; autoantibodies without effector consequence are a finding, not this process [S1, high].

## 5. Required attributes
- `target_component`, `effector_type` (autoantibody, cytotoxic T cell, complement, cytokine-mediated), `tolerance_failure_mode` (central, peripheral, induced), `damage_ref`, `organ_distribution`, `time` (A02).

## 6. Connections
- is_a BCSO:0081 Pathological process (parent).
- causes (BCSOR:024) BCSO:0746 Defense-induced damage: under the standard immunopathological model, effectors acting on own components produce the damage.
- inhibited by (BCSOR:111) BCSO:0766 Self-tolerance: intact tolerance is what prevents it, which is the definition's own clause.
- mediated by (BCSOR:026) BCSO:0749 Self-nonself discrimination: the process proceeds through a discrimination that has misclassified self, so the discrimination is the intermediate mechanism.
- manifests as (BCSOR:028) BCSO:0093 Secondary dysfunction: organ dysfunction downstream of the response rather than of any external insult.
- perturbed by (BCSOR:019) BCSO:0754 Defense checkpoint: lifting the checkpoint pharmacologically releases the process, which is why immune-related adverse events are predictable rather than idiosyncratic [S2, high].
- counteracted by (BCSOR:126) BCSO:0524 Mechanism of action: glucocorticoid, antiproliferative, cytokine-blocking and B-cell-depleting mechanisms are chosen to oppose the self-directed effector programme.

## 7. Domain profile bindings
Clinical profiles bind this densely: SNOMED CT and ICD-10 code the autoimmune diseases, LOINC codes the autoantibody analytes (anti-nuclear antibody, anti-citrullinated peptide, anti-glutamic acid decarboxylase), and immune-related adverse events are graded by CTCAE and managed by published guideline [S2, high] [S3, moderate].

## 8. Physiological exemplar
Autoimmune haemolytic anaemia joins this module to the haemorrhage case: autoantibody binds the patient's own erythrocytes, complement and splenic macrophages destroy them, and the patient presents with anaemia whose cause is not blood loss and whose treatment is immunosuppression rather than haemostasis; the direct antiglobulin test is the discriminating observation [S4, high]. Checkpoint-inhibitor colitis gives the iatrogenic instance: in a patient whose tumour is responding, the same released effector programme attacks colonic epithelium, and management is corticosteroids escalating to infliximab [S2, high].

## 9. Failure and pathophysiology
The process arises from failure of central tolerance (defective deletion, as in AIRE deficiency), of peripheral tolerance (regulatory T-cell failure, CTLA-4 haploinsufficiency), from molecular mimicry by a pathogen, from exposure of sequestered antigen after injury, and from deliberate checkpoint removal [S1, high] [S2, high]. Its own failure modes as a reasoning object are two: treating the autoantibody as the disease, when titre and damage dissociate, and treating organ damage in a patient with known autoimmunity as necessarily autoimmune, when infection under immunosuppression is the competing explanation and the more urgent one (A32) [S1, high] [authoring judgment].

## 10. Observables and measurement
Autoantibody presence and titre, complement consumption (low C3 and C4 in active lupus), direct antiglobulin test, organ-specific damage markers (creatinine, transaminases, glucose and C-peptide), histology showing lymphocytic infiltration of the target, and imaging of the affected organ [S1, high] [S4, high]. Autoantibodies can precede disease by years and can be present without disease, so a positive test is an indicator, not the process (A03) [S1, high].

## 11. Temporal behaviour
Preclinical autoimmunity for months to years before manifest disease (islet autoantibodies before type 1 diabetes, anti-citrullinated peptide antibodies before rheumatoid arthritis), then a relapsing-remitting or progressive course over years [S1, high]. Immune-related adverse events after checkpoint blockade cluster in the first weeks to months and can appear after the drug is stopped, because the released response outlasts the drug [S2, high].

## 12. Clinical reasoning use
Question: is this damage being done by the patient's own defense against their own tissue, and on what evidence? It separates the three explanations of organ dysfunction in an immunosuppressed or immunotherapy-treated patient, namely autoimmunity, infection and drug toxicity, whose treatments are mutually hazardous: steroids for the first are harmful in the second [S2, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Corticosteroids are first-line for most immune-related adverse events, escalating to infliximab or mycophenolate for steroid-refractory cases [Evidence: guideline] [S2, high]. In rheumatoid arthritis, methotrexate and biologic disease-modifying agents reduce disease activity and structural progression [Evidence: guideline] [S5, high]. Rituximab, which depletes CD20-positive B cells, treats autoimmune haemolytic anaemia refractory to steroids [Evidence: observational] [S4, moderate]. Every effective therapy here re-imposes a constraint that defense needs elsewhere, so infection risk rises with each step [Evidence: guideline] [S6, high].

## 14. Non-biological realization
A security or moderation system persistently blocking the system's own valid outputs or users: a mail filter that quarantines the organization's own notifications, or an anomaly detector retrained on an unrepresentative window so that normal internal traffic now scores as hostile [authoring judgment] [S7, high]. Mapping kind: functional; TM0. The counterpart carries the misdirection, the role of a corrupted or stale definition of self, and the trade-off in which relaxing the detector restores legitimate function and lets real threats through; it has no counterpart to the slow preclinical phase.

## 15. Mathematical representation
Let the discrimination produce a false-positive rate f_p on self-patterns and let effector magnitude be E. Self-damage accrues as dD_self/dt = f_p·E·A_self, with A_self the abundance of the targeted self-component, while threat clearance stays proportional to (1 − f_n)·E. Therapy acts on E (immunosuppression, which lowers both terms) or on f_p (antigen-specific tolerance induction, which lowers only self-damage); the existence of the second route and the absence of effective agents for it is the central gap in the field, and the equation makes that explicit.

## 16. Parameters and ranges
- interval by which islet autoantibodies precede clinical type 1 diabetes | t_preclinical_T1D | months to years | years | [S1, moderate]
- any-grade immune-related adverse events with combination checkpoint blockade | f_irAE_combo | above 0.50 | fraction of patients | [S2, moderate]
- false-positive rate on self-patterns driving the self-damage term | f_p | agent-specific | dimensionless | [authoring judgment]

## 17. Computational realization
A `SelfDirectedDefense` process record `{target_component, effector_type, tolerance_failure_mode, damage_ref, evidence, interval}`. RT05 refuses the assertion from an autoantibody result alone with no damage to the named target, and refuses it where infection under immunosuppression has not been considered; RT09 gates immunosuppressive escalation on that differential having been recorded (A32); RT11 monitors the self-damage and the threat-control sides together once immunosuppression is active (A21); RT06 keeps the checkpoint-blockade exposure history, since the process can begin after the drug has stopped. [authoring judgment]

## 18. Predicate roles
No predicate names Self-directed defense in its source basis. It is a declared pathological process of the kind P018 MechanismMatched must match a therapy to, and the competing-explanation structure it creates is what A11 requires P006 EvidenceSufficient to be read against [authoring judgment].

## 19. Executable check
`validate_self_directed_defense(x)` refuses an instance with no named target component, refuses one supported by autoantibody positivity without target damage, refuses an immunosuppressive escalation plan that does not record the infection differential, and refuses to classify alloimmune rejection as self-directed without stating the boundary used for "own".

## 20. Falsifier
If depleting or blocking the named effector arm, while the putative self-antigen remained present, left the target damage unchanged, the effectors are not the agent of that damage and the attribution is wrong (A30). Clinically this test is run routinely: response to B-cell depletion in autoantibody-mediated disease is evidence for the attribution, and non-response prompts a search for another mechanism [S4, moderate].

## 21. Competency questions
- Which own component is being attacked, by which effectors, and on what evidence?
- Is this organ dysfunction autoimmunity, infection under immunosuppression, or drug toxicity?
- What does suppressing the response cost in defense against real threats?

## 22. Axiom bindings
- A14 Causal-claim burden: attributing damage to the system's own effectors against its own tissue names the model and evidence.
- A21 Adverse response monitoring: suppression's benefit and its infection cost are monitored together.
- A30 Counterexample obligation: the record states what would show the attribution wrong.
- A32 Safety priority: the infection differential is a safety gate on immunosuppressive escalation.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; autoimmunity and transplantation chapters; edition and page to confirm.
- S2: Brahmer JR et al., 2021, Society for Immunotherapy of Cancer clinical practice guideline on immune checkpoint inhibitor-related adverse events, Journal for ImmunoTherapy of Cancer 9(6):e002435.
- S3: Regenstrief Institute, LOINC, autoantibody analytes; and SNOMED International, SNOMED CT, autoimmune disease concepts; code lists to confirm.
- S4: Jager U et al., 2020, Diagnosis and treatment of autoimmune hemolytic anemia in adults: recommendations from the First International Consensus Meeting, Blood Reviews 41:100648.
- S5: Smolen JS et al., 2023, EULAR recommendations for the management of rheumatoid arthritis with synthetic and biological disease-modifying antirheumatic drugs: 2022 update, Annals of the Rheumatic Diseases 82(1):3 to 18.
- S6: Rubin LG et al., 2014, 2013 IDSA clinical practice guideline for vaccination of the immunocompromised host, Clinical Infectious Diseases 58(3):e44 to e100.
- S7: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
"The system's own legitimate components" does not settle the alloimmune cases: a transplanted organ is a legitimate component of the patient's care and a genetically foreign one, and rejection is neither clearly self-directed defense nor clearly defense against an invasive replicator; the same holds for pregnancy and for the microbiome. The definition requires failure of self-tolerance upstream, which makes checkpoint-inhibitor adverse events instances only if pharmacological checkpoint removal counts as tolerance failure, and the release does not say whether an induced failure counts. Release finding: BCSOR:019 perturbed by is the only available way to say that lifting a checkpoint releases this process, and it reads as the process being disturbed rather than enabled. Wanted relation: a "released by" or "disinhibited by" relation; and a relation stating that two candidate mechanisms for one manifestation are mutually hazardous to treat, which is the real content of field 12 here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
