---
id: BCSO:0762
label: Regeneration
module: M25
parent: BCSO:0747
constraints: A02, A22, A47, A53
predicates: none
links:
  - BCSOR:016 BCSO:0763 | draws on reserve: regeneration mobilizes progenitor and stem populations
  - BCSOR:111 BCSO:0767 | inhibits: regeneration displaces substitutive repair where it succeeds
  - BCSOR:025 BCSO:0157 | contributes to: restored original architecture contributes to functional recovery
  - BCSOR:026 BCSO:0728 | mediated by: replacement components are produced by differentiation
  - BCSOR:018 BCSO:0751 | constrained by: persistent defense activation limits regeneration and favours scar
  - BCSOR:111 BCSO:0161 | inhibits: successful regeneration prevents the residual deficit substitution would leave
---
# BCSO:0762 Regeneration

## 1. Identity
ID BCSO:0762, label Regeneration, module M25 Defense, Immunity & Repair, parent BCSO:0747 Repair (RC-3.0 draft addition, Tier 2).
Definition: "Repair that replaces lost components with new ones of the same type, restoring original architecture and function."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, and one of the two modes named in the parent's definition. Parent Repair BCSO:0747 fits exactly. [authoring judgment]

## 3. Scope and distinctions
Instances: epidermal re-epithelialization, hepatocyte regeneration after partial hepatectomy, renal tubular epithelial regeneration after acute tubular injury, erythropoietic restoration of red cell mass after blood loss, peripheral nerve axonal regrowth, bone healing with restored lamellar structure [S1, high] [S2, high].
- Substitutive repair BCSO:0767 (sibling): restores continuity with different material; the test is whether the replacement is of the same type and restores the original architecture.
- Repair BCSO:0747 (parent): the genus; an instance that cannot be assigned a mode is recorded as repair with mode unknown.
- Regenerative reserve BCSO:0763: the progenitor pool regeneration draws on; the reserve can be adequate while regeneration fails for other reasons (scaffold loss, persistent inflammation).
- Remodeling BCSO:0764: reorganizes existing architecture into a different one; regeneration restores the original.
- Recovery process BCSO:0157: function-level restoration. Regeneration is the only repair mode that makes the two coincide, which is why the definition can claim both architecture and function (A47 still requires them to be asserted separately).

## 4. Necessary conditions
- Loss of components, replaced by new ones of the same type.
- Restoration of the original architecture, not merely of mass; nodular regeneration in cirrhosis replaces hepatocytes without restoring lobular architecture and is therefore not regeneration in this sense [S3, high].
- Available progenitors or capacity for proliferation of the surviving cells of that type.

## 5. Required attributes
- `component_type`, `source` (resident progenitor, dedifferentiation, proliferation of surviving cells), `architecture_restored` with its evidence, `extent`, `duration`, `scale` (A53), `time` (A02).

## 6. Connections
- is_a BCSO:0747 Repair (parent).
- draws on reserve (BCSOR:016) BCSO:0763 Regenerative reserve: progenitor and stem populations are mobilized and may be depleted.
- inhibits (BCSOR:111) BCSO:0767 Substitutive repair: where regeneration succeeds, scar does not form; the two modes compete for the same injury.
- contributes to (BCSOR:025) BCSO:0157 Recovery process: restored architecture contributes to functional recovery without being identical to it (A47).
- mediated by (BCSOR:026) BCSO:0728 Differentiation: replacement components acquire the specialized function of the lost type.
- constrained by (BCSOR:018) BCSO:0751 Chronic defense activation: regeneration under unresolved inflammation tends to fibrosis instead [S3, high].
- inhibits (BCSOR:111) BCSO:0161 Residual deficit: successful regeneration prevents the deficit that substitution leaves.

## 7. Domain profile bindings
Not warranted: healing is coded clinically by site and outcome, and no terminology distinguishes regeneration from substitution, which is the attribute that matters here.

## 8. Physiological exemplar
Red cell mass after haemorrhage is the exemplar that fits the running case: erythropoietin rises with tissue hypoxia, the reticulocyte response is detectable in two to three days, and red cell mass is restored over weeks, with the same cell type and the same marrow architecture [S1, high]. Liver gives the organ-level instance: after partial hepatectomy the remnant restores mass over weeks through hepatocyte proliferation [S2, high]. Myocardium gives the contrast: human cardiomyocyte turnover is about 1 percent per year at age 25, falling with age, so an infarct is repaired by scar rather than regenerated [S4, moderate].

## 9. Failure and pathophysiology
Regeneration fails when the progenitor pool is depleted or senescent, when the scaffold or basement membrane is destroyed, when inflammation does not resolve, and in tissues that lack meaningful regenerative capacity at all [S3, high] [S5, moderate]. Its failure mode is substitution, so a failed regeneration is a scar, not an absence. Pathological excess exists too: regeneration under persistent injury with proliferation and genomic stress is a route to neoplasia, which is the cirrhosis-to-hepatocellular-carcinoma pathway [S3, high]. The reasoning error is assuming structural normality implies regeneration: restored mass with disordered architecture is not regeneration and does not restore function [authoring judgment].

## 10. Observables and measurement
Histology for architecture (the reference observation), imaging for mass and structure, reticulocyte count and haemoglobin for red cell regeneration, biochemical function tests for the restored component, and in research carbon-14 dating or lineage tracing for turnover rates [S1, high] [S4, moderate]. Architecture is observable only by imaging or biopsy, so most clinical instances carry an inference rather than an observation (A03 logic) [authoring judgment].

## 11. Temporal behaviour
Days for epithelium (re-epithelialization of a superficial wound in days), two to three days for the reticulocyte response with weeks to restore red cell mass, weeks for liver mass, months for peripheral nerve at roughly 1 mm per day of axonal growth [S1, high] [S2, high] [S6, moderate]. Regeneration is slower than the resolution of the response that preceded it, so the recovery horizon must cover it (A22).

## 12. Clinical reasoning use
Question: will this tissue regenerate or scar, and over what horizon? It sets the prognosis (full recovery versus permanent deficit), it decides whether to wait or to plan for substitution and support, and it tells the clinician what the follow-up obligation is: anaemia to resolve, wound to close, nerve to re-innervate over months [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Clinical support for regeneration is mostly indirect: maintaining perfusion, oxygenation and nutrition, and controlling infection [Evidence: expert consensus] [S2, moderate]. Iron supports erythropoietic regeneration after blood loss, and intravenous iron corrects post-operative anaemia faster than oral iron [Evidence: RCT] [S7, moderate]. Erythropoiesis-stimulating agents raise haemoglobin but increase thrombotic events and are not used routinely after acute blood loss [Evidence: RCT] [S8, moderate]. No agent reliably induces regeneration in human solid organs that lack it, and claims to the contrary are not supported [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Restore from a replica: rebuilding a failed disk from parity so that the restored blocks are byte-identical and the array's layout is unchanged, or retraining an ablated module to its original specification and verifying it against the original test suite [authoring judgment]. Mapping kind: functional, close to identity for the byte-identical case; TM0. The counterpart carries "same type, original architecture" precisely, and it carries the reserve dependency (spare capacity to rebuild into); it does not carry the proliferative and genomic cost that makes biological regeneration a cancer risk.

## 15. Mathematical representation
Component number N toward target N_0 from a progenitor pool R: dN/dt = k·R·(1 − N/N_0), so restoration is first-order with time constant 1/(k·R) and slows as it completes; the recovery fraction at horizon T is 1 − exp(−k·R·T). Mode choice is a race: regeneration dominates when k·R exceeds the substitution rate k_s, which is why depleting R or sustaining inflammation (which raises k_s) switches the outcome to scar.

## 16. Parameters and ranges
- reticulocyte response onset after blood loss | t_retic | 2 to 3 | days | [S1, high]
- axonal regrowth rate in peripheral nerve | v_axon | about 1 | mm/day | [S6, moderate]
- human cardiomyocyte turnover at age 25 | r_CM | about 1 | percent per year | [S4, moderate]
- regeneration time constant governing the race against substitution | tau_regen | tissue-specific | days | [authoring judgment]

## 17. Computational realization
A `Regeneration` process record `{component_type, source, architecture_evidence, extent, duration, scale}`. RT05 refuses a regeneration claim where only mass is documented and architecture is not, and refuses mode "regeneration" for a tissue declared non-regenerative in the profile; RT11 keeps the regeneration horizon open past discharge so the follow-up obligation survives handoff (A24 logic); RT08 schedules supporting actions against the reserve they consume. [authoring judgment]

## 18. Predicate roles
No predicate names Regeneration in its source basis. Completed regeneration is what makes the ResidualDeficitAcceptable conjunct of P009 Recovered true without compensation, and an in-progress regeneration is a declared reason a recovery assertion is premature rather than false [authoring judgment].

## 19. Executable check
`validate_regeneration(x)` refuses an instance with no evidence of restored architecture, refuses one whose replacement components are of a different type, refuses a regeneration claim in a tissue the profile declares non-regenerative, and refuses to close a regeneration process before the declared horizon has elapsed.

## 20. Falsifier
If a tissue's original architecture and its function were both restored while the replacing components were shown to be of a different type, the definition's conjunction would be wrong; conversely, restored mass with disordered architecture and unrestored function, as in cirrhotic nodular regeneration, is the standing case showing that mass alone does not satisfy the class [S3, high].

## 21. Competency questions
- Will this tissue regenerate or substitute, and on what evidence?
- Is the architecture restored, or only the mass?
- Does the reserve suffice, and what happens if this injury recurs?

## 22. Axiom bindings
- A02 State-time binding: extent of regeneration is time indexed.
- A22 Recovery persistence: the regeneration horizon often exceeds the clinical recovery horizon and must be declared.
- A47 Recovery process/state distinction: regeneration is a process, not a recovered state, even when it restores function.
- A53 Scale binding: cell-level turnover does not entail organ-level architectural restoration.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; red blood cells and erythropoiesis chapter; edition and page to confirm.
- S2: Michalopoulos GK and Bhushan B, 2021, Liver regeneration: biological and pathological mechanisms and implications, Nature Reviews Gastroenterology and Hepatology 18(1):40 to 55.
- S3: Wynn TA and Ramalingam TR, 2012, Mechanisms of fibrosis: therapeutic translation for fibrotic disease, Nature Medicine 18(7):1028 to 1040.
- S4: Bergmann O et al., 2009, Evidence for cardiomyocyte renewal in humans, Science 324(5923):98 to 102.
- S5: Gurtner GC, Werner S, Barrandon Y and Longaker MT, 2008, Wound repair and regeneration, Nature 453(7193):314 to 321.
- S6: Sunderland S, 1978, Nerves and Nerve Injuries, 2nd edition, Churchill Livingstone; axonal regeneration rates; edition and page to confirm.
- S7: Froessler B et al., 2016, The important role for intravenous iron in perioperative patient blood management in major abdominal surgery: a randomized controlled trial, Annals of Surgery 264(1):41 to 46.
- S8: Bennett CL et al., 2008, Venous thromboembolism and mortality associated with recombinant erythropoietin and darbepoetin administration for the treatment of cancer-associated anemia, JAMA 299(8):914 to 924.

## 24. Known gaps and limitations
The definition claims both architecture and function are restored, which makes "failed regeneration with restored mass" (cirrhotic nodules, disorganized nerve regrowth with neuroma) fall outside the class with nowhere obvious to go; it is substitutive repair only by default. Nothing in the release lets a record say that regeneration and substitution compete for the same injury, which is the clinically decisive fact and is carried here by an inhibits link and by the race term in field 15. Release finding: Regenerative reserve BCSO:0763's parent is Reserve capacity BCSO:0050, so the draws on reserve link works, but the release gives no relation for depletion of that reserve by this process other than BCSOR:023 depletes, which would overstate a single episode's effect. Wanted link (Tier 3): inhibited by BCSO:0773 Fibrosis.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
