---
id: BCSO:0755
label: Defense deficiency
module: M25
parent: BCSO:0078
constraints: A06, A08, A12, A41
predicates: none
links:
  - BCSOR:113 BCSO:0768 | defined against: defense capacity is insufficient only relative to the threats the system meets
  - BCSOR:024 BCSO:0758 | insufficient defense capacity causes infection by organisms a competent system clears
  - BCSOR:111 BCSO:0750 | inhibits: deficiency impairs the generation of specific detectors
  - BCSOR:111 BCSO:0760 | inhibits: deficiency impairs pre-encoded first-line defense
  - BCSOR:028 BCSO:0095 | manifests as: recurrent, severe, unusual or opportunistic infection
  - BCSOR:117 BCSO:0779 | has quality: deficiency is the bearer of a raised susceptibility to specified hazards
---
# BCSO:0755 Defense deficiency

## 1. Identity
ID BCSO:0755, label Defense deficiency, module M25 Defense, Immunity & Repair, parent BCSO:0078 Dysfunction (RC-3.0 draft addition, Tier 2).
Definition: "Dysfunction in which defense capacity is insufficient for the threats the system is exposed to, from intrinsic or acquired causes."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A system state (a dysfunction), relational by construction: insufficiency is defined against an exposure. Parent Dysfunction BCSO:0078 fits, since BCSO:0078 is itself defined relative to a declared reference. [authoring judgment]

## 3. Scope and distinctions
Instances: inborn errors of immunity (severe combined immunodeficiency, chronic granulomatous disease, complement component deficiency), acquired deficiency (advanced HIV infection, haematological malignancy, asplenia), and iatrogenic deficiency (cytotoxic chemotherapy, high-dose glucocorticoids, anti-CD20, anti-TNF, checkpoint-reimposing immunosuppression) [S1, high] [S2, high].
- Dysfunction BCSO:0078 (parent): any impairment relative to a reference; here the impaired function is defense.
- Defense checkpoint BCSO:0754: restrained defense is not deficient defense; the test is whether capacity exists and is being held back.
- Defense evasion BCSO:0756: the threat changes, not the host; both produce failed clearance.
- Reserve capacity BCSO:0050 and Recovery reserve BCSO:0051: a system can have adequate baseline defense and no reserve for a second hit, which is the usual post-trauma state.
- Sepsis-induced immunosuppression is an acquired instance arising from the response to a previous threat, so one episode produces both chronic activation and deficiency [S3, high].

## 4. Necessary conditions
- A measurable or inferable shortfall in a defense component or function.
- A declared exposure class against which the shortfall is insufficient (A06). A low count with no relevant exposure is a laboratory finding, not yet this class.
- Causal attribution of threat failure to the shortfall rather than to threat properties (A14 logic).

## 5. Required attributes
- `deficient_component` (neutrophil, antibody, complement, cell-mediated, barrier), `measure` with unit, `cause` (intrinsic, acquired, iatrogenic), `exposure_class` it is insufficient for, `reversibility`, `time` (A02).

## 6. Connections
- is_a BCSO:0078 Dysfunction (parent).
- defined against (BCSOR:113) BCSO:0768 Threat-associated pattern: capacity is judged against the patterns the system must recognize, which is the demand side of A06; the record states the exposure class rather than a universal threshold.
- causes (BCSOR:024) BCSO:0758 Infection: under a declared model, insufficient capacity permits establishment and replication a competent system would prevent.
- inhibits (BCSOR:111) BCSO:0750 Adaptive defense: lymphocyte deficiency or depletion impairs specific detector generation.
- inhibits (BCSOR:111) BCSO:0760 Innate defense: neutropenia, complement deficiency and barrier loss impair the first line.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: recurrent, severe, unusual, or opportunistic infection is the clinical signature.
- has quality (BCSOR:117) BCSO:0779 Susceptibility: the deficiency bears a raised susceptibility to specified hazards.

## 7. Domain profile bindings
Clinical profiles bind this well: SNOMED CT and ICD-10 have immunodeficiency concepts (D80 to D84 for primary immunodeficiencies, D84.9 unspecified), the IUIS classification enumerates inborn errors of immunity, and neutropenia grading is standardized (absolute neutrophil count thresholds) [S1, high] [S4, moderate].

## 8. Physiological exemplar
Neutropenia gives the clearest quantitative instance: infection risk rises as the absolute neutrophil count falls below 1.0 x 10^9/L and is high below 0.5 x 10^9/L, with profound risk below 0.1 x 10^9/L, and febrile neutropenia is treated as an emergency with empiric broad-spectrum antibiotics within one hour [S5, high]. In the running haemorrhage case the relevant instance is post-trauma and post-transfusion immune suppression: lymphocyte function is depressed for days to weeks, and late infection is a leading cause of death in patients who survive the bleeding [S6, moderate] [S3, high].

## 9. Failure and pathophysiology
The deficiency is itself the failure; its pattern points to the component. Recurrent pyogenic infection suggests antibody or complement, recurrent Neisseria infection suggests terminal complement, opportunistic and fungal infection suggests cell-mediated or neutrophil defects [S1, high]. The reasoning errors are, first, treating a normal total white cell count as evidence of competent defense when the deficient component is antibody, complement or function rather than number (A12); and second, missing that the infection pattern, not the infection itself, is the diagnostic information [authoring judgment].

## 10. Observables and measurement
Absolute neutrophil count (x 10^9/L), immunoglobulin levels (g/L) with specific antibody responses to test antigens, CD4 count (cells per microlitre), complement CH50 and AH50 (functional, in units), neutrophil oxidative burst (dihydrorhodamine assay), lymphocyte subsets [S1, high] [S4, moderate]. Counts and function dissociate, which is why functional tests are needed; the observation is separate from the state it measures (A03, A41).

## 11. Temporal behaviour
Intrinsic deficiency is lifelong, usually presenting in infancy or childhood. Chemotherapy-induced neutropenia nadirs about 7 to 14 days after a cycle and recovers over days. Glucocorticoid and biologic effects persist while treatment continues and for weeks after stopping; B-cell depletion with anti-CD20 lasts six to twelve months or longer [S2, high] [S5, high]. Post-trauma suppression lasts days to weeks [S6, moderate].

## 12. Clinical reasoning use
Question: is this patient's defense adequate for what they are exposed to, and if not, which component is short? The answers change thresholds across the whole encounter: fever in neutropenia means antibiotics within the hour rather than observation, live vaccines are contraindicated, an unusual organism becomes plausible rather than contamination, and the absence of inflammatory signs does not exclude infection because the signs require the missing effectors [S5, high] [S1, high].

## 13. Intervention and pharmacological evidence
Immunoglobulin replacement reduces serious infection in primary antibody deficiency and is standard therapy [Evidence: guideline] [S1, high]. Granulocyte colony-stimulating factor shortens the duration of chemotherapy-induced neutropenia and reduces febrile neutropenia when used as primary prophylaxis in regimens with high risk [Evidence: guideline] [S5, high]. Antimicrobial prophylaxis is targeted to the deficient component, for example Pneumocystis prophylaxis at CD4 counts below 200 cells per microlitre [Evidence: guideline] [S4, high]. Minimizing iatrogenic deficiency (steroid-sparing strategies, vaccination before immunosuppression) is standard practice [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Disabled or under-resourced monitoring and guardrails: logging switched off during an incident, a signature database months out of date, an intrusion-detection system whose sensor coverage leaves a segment unwatched, or a rate limiter removed "temporarily" and not restored [authoring judgment] [S7, high]. Mapping kind: functional; TM0. The counterpart carries the relational core faithfully, since the same configuration is adequate in one threat environment and deficient in another, and it carries the iatrogenic case (a control disabled for convenience) that dominates clinical practice too.

## 15. Mathematical representation
With defense capacity K and exposure demand L drawn from the threat environment, deficiency is the state K < L_q, where L_q is the q-quantile of demand the profile declares must be covered: the class is a relation between a capacity distribution and a demand distribution, not a threshold on K. Clearance probability for a given inoculum is p_clear = K^n/(K^n + L^n), so the risk gradient is steepest near K = L, which is why counts near a threshold have more prognostic weight than counts far below it.

## 16. Parameters and ranges
- absolute neutrophil count defining severe neutropenia | ANC_severe | below 0.5 | x 10^9/L | [S5, high]
- absolute neutrophil count defining profound neutropenia | ANC_profound | below 0.1 | x 10^9/L | [S5, high]
- time to empiric antibiotics in febrile neutropenia | t_abx_FN | within 1 | hour | [S5, high]
- CD4 count threshold for Pneumocystis prophylaxis | CD4_PCP | below 200 | cells per microlitre | [S4, high]
- chemotherapy-induced neutrophil nadir | t_nadir | about 7 to 14 | days after cycle | [S5, moderate]

## 17. Computational realization
A `DefenseDeficiency` state record `{component, measure, unit, cause, exposure_class, reversibility, time}`. RT05 refuses the assertion without a declared exposure class (A06) and refuses "defense intact" inferred from one normal count when the suspected component was not tested; RT09 raises thresholds on actions that deepen deficiency and gates live-vaccine and elective-immunosuppression orders; RT11 lowers the fever and deterioration thresholds for escalation while the state holds; RT08 schedules the known nadir so prophylaxis and monitoring are placed before it. [authoring judgment]

## 18. Predicate roles
No predicate names Defense deficiency in its source basis. It is a declared dysfunction of the kind P002 Compensated and P005 ReserveAdequate read, and it is a standing reason P016 SafeAbstentionRequired may hold for an action that further suppresses defense [authoring judgment].

## 19. Executable check
`validate_defense_deficiency(d)` refuses an instance with no named deficient component, refuses one with no declared exposure class, refuses a global "immunocompromised" label with no measure or cause, and refuses an inference of competent defense from a measure that does not test the suspected component.

## 20. Falsifier
If a system meeting the declared shortfall showed no excess of infection relative to a matched competent system across the declared exposure and horizon, the shortfall would not constitute deficiency for that exposure class, and the capacity threshold used would be wrong. The neutrophil count gradient is the standing positive evidence [S5, high].

## 21. Competency questions
- Which defense component is short, and by what measure?
- Insufficient for which exposures, over what horizon?
- Which thresholds in this patient's care change because of it?

## 22. Axiom bindings
- A06 Reserve contextuality: capacity is defined relative to demand class, accessibility and horizon, which is exactly this class's structure.
- A08 Health beyond output: a patient with no current infection and no defense capacity is not healthy.
- A12 Uncertainty explicitness: an untested component is unknown, not normal.
- A41 Observation act/result separation: counts and functional assays are records, not the defense state itself.

## 23. Source register
- S1: Bousfiha A et al., 2022, The 2022 update of IUPHAR-independent IUIS phenotypical classification of human inborn errors of immunity, Journal of Clinical Immunology 42(7):1508 to 1520; with the IUIS classification tables.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; immunosuppressants and adrenocortical steroids chapters; edition and page to confirm.
- S3: Hotchkiss RS, Monneret G and Payen D, 2013, Sepsis-induced immunosuppression: from cellular dysfunctions to immunotherapy, Nature Reviews Immunology 13(12):862 to 874.
- S4: Panel on Opportunistic Infections in Adults and Adolescents with HIV, Guidelines for the prevention and treatment of opportunistic infections in adults and adolescents with HIV, US Department of Health and Human Services, https://clinicalinfo.hiv.gov; Pneumocystis section; version and page to confirm.
- S5: Freifeld AG et al., 2011, Clinical practice guideline for the use of antimicrobial agents in neutropenic patients with cancer: 2010 update by the Infectious Diseases Society of America, Clinical Infectious Diseases 52(4):e56 to e93.
- S6: Lord JM et al., 2014, The systemic immune response to trauma: an overview of pathophysiology and treatment, Lancet 384(9952):1455 to 1465.
- S7: Denning DE, 1987, An intrusion-detection model, IEEE Transactions on Software Engineering SE-13(2):222 to 232.

## 24. Known gaps and limitations
The definition is relational ("insufficient for the threats the system is exposed to") but the release gives no attribute or relation for the exposure class, so BCSOR:113 defined against had to be pointed at Threat-associated pattern BCSO:0768, which is the recognition basis rather than the exposure itself; a link to an exposure or threat-environment class would be the honest target. Release finding: deficiency and chronic activation coexist in the post-sepsis and post-trauma state, and no relation expresses that two states are two faces of one dysregulation. Release finding: S4's guideline page was not opened in this session; the CD4 threshold of 200 cells per microlitre is a long-standing figure stated from knowledge and graded high for stability, with the citation marked for confirmation. Wanted link (Tier 3): inhibits BCSO:0772 Detector repertoire, which is where repertoire-level deficiency (immunosenescence) belongs.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
