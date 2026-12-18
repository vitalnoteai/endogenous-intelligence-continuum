---
id: BCSO:0837
label: Replication attempt
module: M27
parent: BCSO:0817
constraints: A13, A30, A35, A40
predicates: none
links:
  - BCSOR:112 BCSO:0812 | tests: whether the knowledge claim stated by a prior finding recurs with new data
  - BCSOR:044 BCSO:0817 | follows: the original study whose inquiry is repeated, with the same or varied methods
  - BCSOR:075 BCSO:0100 | has result: the replication result, an evidence item for or against the original claim
  - BCSOR:034 BCSO:0818 | updates belief in: success or failure moves the epistemic status of the claim up or down
  - BCSOR:105 BCSO:0813 | triggers: a failed or successful replication triggers a knowledge update of the claim
---
# BCSO:0837 Replication attempt

## 1. Identity
ID BCSO:0837, label Replication attempt, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0817 Study (RC-3.0 draft, Tier 2).
Definition: "A study that repeats an inquiry with new data, and the same or varied methods, to test whether a prior finding recurs."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process (a study) individuated by its relation to a prior study and finding. Parent Study fits; "attempt" rightly leaves the outcome open. [authoring judgment]

## 3. Scope and distinctions
Instances: ProCESS, ARISE and ProMISe, three multicentre trials that tested whether early goal-directed therapy for septic shock reproduced the mortality reduction of the single-centre Rivers trial; NICE-SUGAR testing the single-centre Leuven intensive insulin result; the Reproducibility Project: Psychology; a separate team re-running a benchmark with a new seed and new test data.
- Study BCSO:0817: the parent; a replication is a study defined by its target finding.
- Reanalysis (same data, same or new code; computational reproducibility): not in this class, because the definition requires new data. It checks the analysis, not whether the finding recurs. [S7, high]
- Meta-analysis BCSO:0829 (Tier 2): pools existing studies; a replication generates new data.
- External validation BCSO:0846 (Tier 3): a model-specific kind of repeat evaluation; a replication attempt can be one when the finding is a model's performance.
- Falsification test BCSO:0821 (Tier 2): tests a hypothesis's prediction; a replication tests whether an observed finding recurs.

## 4. Necessary conditions
- An identified prior finding and its study.
- New data (new units or new sample), not reuse of the original data.
- Methods the same as, or deliberately varied from, the original, declared in advance with a criterion for "recurs".
Remove the prior finding and it is an ordinary study; remove new data and it is a reanalysis.

## 5. Required attributes
- Inherited Study attributes, plus `original_study_ref`, `original_finding` (estimate with interval), `replication_type` (direct or close, conceptual or varied), `deviations_from_original[]`, `success_criterion` (prespecified: same direction and significance, estimate within original interval, or combined estimate), `independence` (same or different team), `result` and `verdict`.

## 6. Connections
- is_a BCSO:0817 Study (release parent).
- tests (BCSOR:112) BCSO:0812 Knowledge claim.
- follows (BCSOR:044) BCSO:0817 Study (the original).
- has result (BCSOR:075) BCSO:0100 Evidence item.
- updates belief in (BCSOR:034) BCSO:0818 Epistemic status.
- triggers (BCSOR:105) BCSO:0813 Knowledge update.

## 7. Domain profile bindings
Not warranted: replication attempts are identified by their trial registration and their reference to an original study, and no terminology code identifies the class.

## 8. Physiological exemplar
Rivers et al. reported in 2001 that early goal-directed therapy for severe sepsis and septic shock in one emergency department reduced in-hospital mortality from 46.5 to 30.5 percent [S1, high]. Three multicentre randomized trials in the United States, Australasia and England (ProCESS, ARISE, ProMISe) tested the protocol against contemporary usual care and found no mortality benefit [S2, high] [S3, high] [S4, high]. These were varied replications: usual care had changed, partly because of the original trial, so the comparator differed. [authoring judgment]

## 9. Failure and pathophysiology
Replications fail to be informative when underpowered (a null result then says little), when deviations from the original are undeclared, when the success criterion is chosen after results, and when only successful replications are published. Large replication projects found that many published findings did not recur: in psychology, 36 percent of replications had significant results against 97 percent of originals, with effect sizes about half as large [S5, high]; among highly cited clinical research, initial findings were later contradicted or found stronger than subsequent studies in about a third of cases [S6, high].

## 10. Observables and measurement
Replication success measured by direction and significance, by whether the replication estimate falls within the original's confidence or prediction interval, by the ratio of effect sizes, and by the combined estimate [S5, high] [S7, high].

## 11. Temporal behaviour
Replications follow originals by years (13 years from Rivers to ProCESS) [S1, high] [S2, high]; the gap lets practice absorb an unreplicated finding, which then needs active de-implementation if it fails. [authoring judgment]

## 12. Clinical reasoning use
Question: has this finding been reproduced in independent data, and if not, how much should practice rest on it? The error from ignoring the class is building protocols and quality measures on single-centre results that later fail to recur, as with early goal-directed therapy [S2, high] [S3, high] [S4, high].

## 13. Intervention and pharmacological evidence
Protocolized early goal-directed therapy did not reduce mortality compared with usual care in three multicentre trials [Evidence: RCT] [S2, high] [S3, high] [S4, high]. The result changed sepsis guidance away from mandating specific CVP and ScvO2 targets. [authoring judgment]

## 14. Non-biological realization
An independent re-run of an experiment or benchmark by a separate agent, with new data or seeds, to test whether a claimed capability or improvement recurs; for example re-evaluating a reported model gain on a fresh test set. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Original estimate θ̂_0 with standard error se_0; replication estimate θ̂_r with se_r on new data D_r, D_r ∩ D_0 = ∅. Prespecified criterion, for example: recurs iff sign(θ̂_r) = sign(θ̂_0) and the 95% interval of θ̂_r excludes the null; alternative: θ̂_r within the prediction interval θ̂_0 ± 1.96·sqrt(se_0² + se_r²) [authoring judgment]. Belief update: posterior on θ given both estimates. [authoring judgment]

## 16. Parameters and ranges
- Rivers trial in-hospital mortality, EGDT vs standard therapy | m_Rivers | 0.305 vs 0.465 | proportion | [S1, high]
- proportion of psychology replications with significant results | p_rep_OSC | 0.36 | proportion | [S5, high]
- proportion of original psychology studies with significant results | p_orig_OSC | 0.97 | proportion | [S5, high]

## 17. Computational realization
A `ReplicationAttempt` subtype of `Study` with a mandatory link to the original study and finding, and a prespecified success criterion. RT05 (semantic validator) refuses a replication whose data overlap the original's or whose criterion is dated after results. Its verdict writes an evidence item and proposes an epistemic-status change that RT06 (event-sourced state store) records with lineage. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0837 in its source basis; replications feed predicates only through the evidence items that P006 later evaluates.

## 19. Executable check
`validate_replication(r)` requires an original study reference, the original estimate, a replication type, declared deviations and a prespecified success criterion. It refuses a replication that reuses the original data (that is a reanalysis), refuses a success criterion fixed after results were known, and refuses a "failed to replicate" verdict from a study with no stated power or precision.

## 20. Falsifier
If replication results were found to carry no information about the truth of original findings, for example if successful and failed replications predicted later evidence equally poorly, the class's role in updating epistemic status would be unfounded.

## 21. Competency questions
- Has this finding been replicated in independent data, and with what result?
- How did the replication differ from the original, and was its success criterion prespecified?
- How should the claim's epistemic status change after the replication?

## 22. Axiom bindings
- A13 Provenance requirement: a replication traces to the original study and finding it tests.
- A30 Counterexample obligation: a failed replication is a counterexample that must be recorded.
- A35 Version provenance: the claim's status before and after the replication is versioned.
- A40 Falsifiability: a replication must be able to fail.

## 23. Source register
- S1: Rivers E et al., 2001, Early goal-directed therapy in the treatment of severe sepsis and septic shock, New England Journal of Medicine 345(19):1368 to 1377.
- S2: ProCESS Investigators (Yealy DM et al.), 2014, A randomized trial of protocol-based care for early septic shock, New England Journal of Medicine 370(18):1683 to 1693.
- S3: ARISE Investigators and ANZICS Clinical Trials Group (Peake SL et al.), 2014, Goal-directed resuscitation for patients with early septic shock, New England Journal of Medicine 371(16):1496 to 1506.
- S4: Mouncey PR et al. (ProMISe Trial Investigators), 2015, Trial of early, goal-directed resuscitation for septic shock, New England Journal of Medicine 372(14):1301 to 1311.
- S5: Open Science Collaboration, 2015, Estimating the reproducibility of psychological science, Science 349(6251):aac4716.
- S6: Ioannidis JPA, 2005, Contradicted and initially stronger effects in highly cited clinical research, JAMA 294(2):218 to 228.
- S7: National Academies of Sciences, Engineering, and Medicine, 2019, Reproducibility and Replicability in Science, National Academies Press.

## 24. Known gaps and limitations
Release finding: definition and parent fit. BCSOR:112 tests lists hypothesis, assumption, mapping or question as range; a knowledge claim is a proposition and fits in spirit but not by the letter. BCSOR:044 follows captures order but not the "replicates" relation between two studies; wanted relation "replicates / replicated by" (study to study). Reanalysis on the same data has no class. External validation BCSO:0846 is Tier 3 (wanted link: BCSOR:118 or subclass relation, Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
