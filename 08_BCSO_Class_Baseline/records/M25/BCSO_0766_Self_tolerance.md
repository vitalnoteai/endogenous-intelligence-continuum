---
id: BCSO:0766
label: Self-tolerance
module: M25
parent: System quality
constraints: A02, A12, A30, A32
predicates: none
links:
  - BCSOR:111 BCSO:0765 | inhibits: intact self-tolerance prevents defense from turning on own components
  - BCSOR:026 BCSO:0754 | mediated by: peripheral tolerance is maintained in part by inhibitory checkpoints
  - BCSOR:115 BCSO:0750 | gates: tolerance gates which detectors the adaptive arm may generate and keep
  - BCSOR:117 BCSO:0375 | has quality: tolerance is the specificity side of the discrimination's operating point
  - BCSOR:019 BCSO:0756 | perturbed by: a threat that mimics self exploits tolerance rather than defeating discrimination
  - BCSOR:044 BCSO:0752 | precedes: negative selection acts before and alongside the positive selection of matching clones
---
# BCSO:0766 Self-tolerance

## 1. Identity
ID BCSO:0766, label Self-tolerance, module M25 Defense, Immunity & Repair, parent System quality (RC-3.0 draft addition, Tier 2).
Definition: "Acquired, specific non-responsiveness of a defense system to particular patterns, especially self, maintained by deletion, suppression or inactivation of reactive detectors."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A system quality that is actively maintained: the definition names the maintaining mechanisms, so instances are not static properties but equilibria. Parent System quality fits, and the maintenance clause is what distinguishes it from a mere absence of reactivity. [authoring judgment]

## 3. Scope and distinctions
Instances: central tolerance by thymic negative selection against self-peptides presented under AIRE control, receptor editing and anergy in B cells, peripheral tolerance maintained by regulatory T cells and by inhibitory receptors, oral and mucosal tolerance to food antigens and the microbiome, and maternal tolerance of the fetus [S1, high] [S2, high].
- Tolerance BCSO:0076: the frozen pharmacological and physiological sense, reduced response after repeated exposure. The release's own note flags the homonym; the two share a word and nothing else, and a graph reader must not conflate them.
- Self-nonself discrimination BCSO:0749: the classification process. Tolerance is the state that makes the self side of the classification come out negative.
- Defense checkpoint BCSO:0754: one of the mechanisms maintaining peripheral tolerance; the checkpoint caps magnitude while tolerance removes or silences the detector.
- Defense memory BCSO:0757: also acquired and retained, but it enables a stronger response; tolerance enables a weaker one.
- Disease tolerance, meaning reduced damage per unit pathogen burden, is a different concept again and has no class in the release (field 24).

## 4. Necessary conditions
- Non-responsiveness that is specific to particular patterns, not a general suppression of defense (which is Defense deficiency BCSO:0755).
- Acquisition through exposure to those patterns, whether during development or later.
- An active maintaining mechanism: deletion, suppression or inactivation of the reactive detectors. Remove maintenance and reactivity returns, which is the test.

## 5. Required attributes
- `patterns_tolerated`, `mechanism` (deletion, anergy, suppression, receptor editing, ignorance), `compartment` (central, peripheral), `stability`, `breaking_conditions`, `time` (A02).

## 6. Connections
- is_a System quality (parent, upper level).
- inhibits (BCSOR:111) BCSO:0765 Self-directed defense: intact tolerance prevents the effectors from engaging own components, which is the definition's own consequence.
- mediated by (BCSOR:026) BCSO:0754 Defense checkpoint: peripheral tolerance depends in part on PD-1 and CTLA-4 signalling and on regulatory cells [S2, high].
- gates (BCSOR:115) BCSO:0750 Adaptive defense: the detector set available to the adaptive arm is only what passed tolerance, so tolerance is the check each candidate detector must pass.
- has quality (BCSOR:117) BCSO:0375 Diagnostic specificity: tolerance is the specificity side of the discrimination's operating point, which is how the sensitivity-specificity trade-off of BCSO:0749 is anchored.
- perturbed by (BCSOR:019) BCSO:0756 Defense evasion: molecular mimicry exploits tolerance rather than defeating discrimination, which is the mechanistic difference between hiding and being tolerated.
- precedes (BCSOR:044) BCSO:0752 Clonal selection: negative selection acts before and alongside the amplification of matching clones.

## 7. Domain profile bindings
Not warranted: tolerance is a maintained state inferred from the absence of a response, and no clinical terminology codes its presence; only its failures are coded as autoimmune diseases.

## 8. Physiological exemplar
Thymic negative selection is the exemplar: developing T cells that bind self-peptide-MHC complexes too strongly in the thymus are deleted, and AIRE-driven expression of peripheral tissue antigens in medullary thymic epithelium extends the range of self that is presented there; loss-of-function mutations in AIRE cause autoimmune polyendocrinopathy with candidiasis and ectodermal dystrophy, in which multiple endocrine organs are attacked, which is the clearest human demonstration that the state is actively built [S1, high] [S3, high]. Oral tolerance gives the inducible instance: early introduction of peanut in high-risk infants reduced peanut allergy substantially in the LEAP trial, which is deliberate induction of specific non-responsiveness [S4, high].

## 9. Failure and pathophysiology
Tolerance fails by genetic defects in its maintaining machinery (AIRE, FOXP3 in IPEX, CTLA-4 haploinsufficiency), by molecular mimicry presenting a self-like pattern in an inflammatory context, by exposure of previously sequestered antigen after injury, and by deliberate pharmacological removal in checkpoint blockade [S1, high] [S2, high]. Failure can also be excessive: tolerance of a tumour's antigens, or of a chronic pathogen, is tolerance working against the system's interest [S2, high]. The reasoning error is treating tolerance as the default and autoimmunity as the anomaly: tolerance is maintained at a cost, and anything that lowers the maintenance (infection, injury, drug) raises autoimmune risk predictably (A12) [authoring judgment].

## 10. Observables and measurement
Tolerance is observed as the absence of a response, which makes it hard to measure directly: regulatory T-cell frequency and function, antigen-specific proliferation and cytokine assays, graft survival without immunosuppression in transplantation tolerance studies, and challenge testing in food allergy (oral food challenge being the reference standard) [S4, high] [S5, moderate]. An absent response is not evidence of tolerance unless the detectors are shown to be present and capable, which is the standing measurement trap (A03, A12) [authoring judgment].

## 11. Temporal behaviour
Central tolerance is established during development and continues while the thymus functions, declining with thymic involution. Peripheral tolerance is maintained continuously and lost within weeks when its mechanisms are blocked: immune-related adverse events appear weeks to months after checkpoint blockade begins [S2, high]. Induced tolerance to food antigens requires sustained exposure and is lost on prolonged avoidance [S4, high].

## 12. Clinical reasoning use
Question: is this system tolerant of this pattern, and is that tolerance being maintained, removed or exploited? It explains why checkpoint inhibitors cause autoimmunity by design, why avoidance can entrench rather than resolve food allergy, why transplantation needs lifelong immunosuppression in the absence of induced tolerance, and why a tumour can grow under an intact immune system [S2, high] [S4, high].

## 13. Intervention and pharmacological evidence
Early antigen introduction induces tolerance: in the LEAP trial, early peanut consumption in high-risk infants reduced peanut allergy at age 5 from about 17 percent to about 3 percent in the group without baseline sensitization [Evidence: RCT] [S4, high]. Oral immunotherapy raises the reaction threshold in peanut allergy and is licensed for that purpose, though sustained unresponsiveness after stopping is inconsistent [Evidence: RCT] [S6, moderate]. Antigen-specific tolerance induction in autoimmune disease and transplantation remains investigational, so clinical practice uses non-specific immunosuppression instead, which is the cost of lacking the specific tool [Evidence: expert consensus] [S5, moderate]. Checkpoint blockade removes tolerance deliberately and predictably [Evidence: RCT] [S2, high].

## 14. Non-biological realization
Negative-selection allowlisting: a detector set built by discarding every candidate that matches known-good internal states, so that the system cannot fire on its own legitimate traffic; Forrest and colleagues built exactly this for a computer, and the allowlist must be maintained as "self" changes or legitimate new behaviour is attacked [S7, high]. Mapping kind: functional, close to structural for the negative-selection algorithm; TM0. The counterpart carries acquisition from exposure to self, specificity, active maintenance and the staleness failure that corresponds to exposure of sequestered antigen.

## 15. Mathematical representation
Tolerance as a sustained suppression of the self-reactive detector population N_self: dN_self/dt = sigma − (d_del + d_sup + d_anergy)·N_self, where sigma is the generation rate of new self-reactive detectors; tolerance holds while the removal terms exceed sigma, and the state is an equilibrium, not an absence. Its strength can be read as the margin m = (d_del + d_sup + d_anergy)/sigma, and any intervention that lowers a removal term lowers m proportionally, which is why checkpoint blockade's autoimmune cost is dose-related rather than idiosyncratic.

## 16. Parameters and ranges
- peanut allergy at age 5 with early introduction, in infants without baseline sensitization | p_LEAP_intro | about 0.03 | fraction | [S4, high]
- peanut allergy at age 5 with avoidance, in infants without baseline sensitization | p_LEAP_avoid | about 0.17 | fraction | [S4, high]
- time from checkpoint blockade to onset of immune-related adverse events | t_irAE | weeks to months | weeks | [S2, high]
- tolerance margin relating detector removal to detector generation | m_tol | above 1 means tolerance holds | dimensionless | [authoring judgment]

## 17. Computational realization
A `SelfTolerance` state record `{patterns_tolerated, mechanism, compartment, stability, breaking_conditions, time}`. RT05 refuses to infer tolerance from an absent response without evidence that capable detectors exist, and refuses to conflate this class with Tolerance BCSO:0076 in any profile that uses both; RT09 treats a planned removal of tolerance as a governed action with declared monitoring (A32); RT11 watches the declared breaking conditions (intercurrent infection, injury exposing sequestered antigen, checkpoint blockade) and raises reassessment when one occurs. [authoring judgment]

## 18. Predicate roles
No predicate names Self-tolerance in its source basis. Its integrity is a precondition the P007 ActionAdmissible check should read before an action that removes it, and its loss is a declared reason for P017 ReassessmentRequired in a patient on checkpoint blockade [authoring judgment].

## 19. Executable check
`validate_self_tolerance(t)` refuses an instance with no patterns named, refuses one with no maintaining mechanism, refuses tolerance inferred from an absent response where detector presence was not established, and refuses an instance whose mechanism is a general reduction of defense capacity rather than pattern-specific non-responsiveness.

## 20. Falsifier
If blocking every named maintaining mechanism left the system still non-responsive to the tolerated patterns, the non-responsiveness is not maintained tolerance but absence of the detectors, and the class does not apply to that case (A30). The converse standing evidence is that blocking peripheral mechanisms reliably produces autoimmunity in animals and in patients [S2, high] [S3, high].

## 21. Competency questions
- Which patterns is this system tolerant of, and by which mechanism?
- Is the tolerance being maintained, removed, or exploited by a threat?
- What would it cost to break it deliberately, and what to induce it?

## 22. Axiom bindings
- A02 State-time binding: tolerance is a maintained equilibrium with a time index, not a permanent attribute.
- A12 Uncertainty explicitness: an absent response is not evidence of tolerance.
- A30 Counterexample obligation: the record states the observation that would show the state is absence rather than tolerance.
- A32 Safety priority: deliberately removing tolerance is a governed, safety-relevant action.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; self-tolerance and autoimmunity chapters; edition and page to confirm.
- S2: Sharpe AH and Pauken KE, 2018, The diverse functions of the PD1 inhibitory pathway, Nature Reviews Immunology 18(3):153 to 167.
- S3: Anderson MS et al., 2002, Projection of an immunological self shadow within the thymus by the aire protein, Science 298(5597):1395 to 1401.
- S4: Du Toit G et al., 2015, Randomized trial of peanut consumption in infants at risk for peanut allergy (LEAP), New England Journal of Medicine 372(9):803 to 813.
- S5: Sakaguchi S, Yamaguchi T, Nomura T and Ono M, 2008, Regulatory T cells and immune tolerance, Cell 133(5):775 to 787.
- S6: PALISADE Group of Clinical Investigators, 2018, AR101 oral immunotherapy for peanut allergy, New England Journal of Medicine 379(21):1991 to 2001.
- S7: Forrest S, Perelson AS, Allen L and Cherukuri R, 1994, Self-nonself discrimination in a computer, Proceedings of the 1994 IEEE Symposium on Research in Security and Privacy, 202 to 212.

## 24. Known gaps and limitations
Release finding: the label collides with the frozen Tolerance BCSO:0076, and the release's own why_needed acknowledges it; the two are unrelated and a profile that uses both needs a hard disambiguation rule, which the release does not supply. A third sense, disease tolerance (reduced damage per unit pathogen burden), has no class at all, and it is the sense in which "tolerance" is used in the sepsis and infection literature this module draws on. The definition says "particular patterns, especially self", which makes food and microbiome tolerance instances of a class named Self-tolerance, so the label is narrower than the definition. BCSOR:018 constrained by is one-way and points from the constrained party, so the constraint tolerance imposes on the adaptive arm had to be written as BCSOR:115 gates instead, which is about actions rather than about which detectors may exist.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
