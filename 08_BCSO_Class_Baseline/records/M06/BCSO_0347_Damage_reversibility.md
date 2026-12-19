---
id: BCSO:0347
label: Damage reversibility
module: M06
parent: Quality
constraints: A02, A03, A36, A56
predicates: none
links:
  - BCSOR:117 BCSO:0342 | quality of: reversibility inheres in a damage instance, such as ischaemic myocardium or penumbral brain
  - BCSOR:027 BCSO:0222 | reversibility is moderated by the duration of the stressor; damage passes from reversible to irreversible with time
  - BCSOR:102 BCSO:0098 | indicated by: findings such as membrane rupture, nuclear pyknosis or late gadolinium enhancement mark irreversibility
  - BCSOR:025 BCSO:0161 | irreversible damage contributes to the residual deficit left after recovery
---
# BCSO:0347 Damage reversibility

## 1. Identity
ID BCSO:0347, label Damage reversibility, module M06 Dysfunction & Pathology, release parent Quality (upper level), tier 2.
Release definition (RC-3.0 draft): "Quality of damage indicating whether the component can return to prior structure and function once the stressor is removed, without replacement."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of a quality: it inheres in a damage instance and takes values reversible, irreversible or unknown (or a probability). Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a damage record, the value (reversible, irreversible, probability of reversal), the stressor-removal condition, and the evidence. Myocardium salvageable by reperfusion and ischaemic penumbra in stroke are reversible; infarct core is irreversible.
- Reversibility BCSO:0424: whether an intervention's effects can be undone. Test: bearer is an intervention there, a damage instance here.
- Repair BCSO:0747 and Regeneration BCSO:0762: restoration by replacing components. Test: the definition excludes replacement; damage healed only by regeneration counts as irreversible here.
- Hysteresis BCSO:0286: path dependence of a system. Test: irreversible damage can produce hysteresis, but hysteresis can occur with no damage.
- Damage BCSO:0342 itself: the bearer. The Tier 1 Damage record already carries a `reversibility` attribute; this class gives it a home.

## 4. Necessary conditions
- A bearer damage instance.
- A declared stressor-removal condition (reperfusion, glucose restored, toxin cleared).
- A claim about return to prior structure and function without replacement, with evidence or explicit UNKNOWN.

## 5. Required attributes
- `damage_ref`, `value` (reversible, irreversible, unknown) or `p_reversal`, `stressor_removal_condition`, `time_since_onset` (A02), `evidence[]`, `assessed_at`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0342 Damage.
- moderated by (BCSOR:027) BCSO:0222 Duration: severe myocardial ischaemia becomes irreversible after about 20 to 40 minutes.
- indicated by (BCSOR:102) BCSO:0098 Finding: histological and imaging signs of irreversibility.
- contributes to (BCSOR:025) BCSO:0161 Residual deficit.

## 7. Domain profile bindings
Not warranted: reversibility is a domain-neutral quality; specific markers (late gadolinium enhancement, diffusion-weighted core) belong in imaging and cardiology profiles.

## 8. Physiological exemplar
In severe myocardial ischaemia, contractility fails within about a minute but injury is reversible for roughly 20 to 40 minutes; after that, a wavefront of irreversible necrosis spreads from subendocardium to epicardium over hours [S2, high]. Reversible injury shows cell swelling and fatty change; irreversible injury shows membrane rupture, mitochondrial amorphous densities and nuclear pyknosis, karyorrhexis or karyolysis [S1, high]. Myocardium reperfused in time can remain stunned, contracting poorly for days, then recover fully without replacement: reversible damage with delayed functional return [S3, high].

## 9. Failure and pathophysiology
The usual reasoning error is to read current function as reversibility: stunned or hibernating myocardium looks dead but recovers, while an infarct can be masked by compensation [S3, high]. The opposite error is to treat a time-limited reversible state as permanently reversible and delay restoration, which converts penumbra into core [S4, high]. [authoring judgment]

## 10. Observables and measurement
Myocardium: late gadolinium enhancement on cardiac MRI marks irreversibly damaged tissue; dobutamine response marks viable dysfunctional tissue [S1, moderate]. Brain: CT or MR perfusion mismatch separates penumbra from core [authoring judgment]. Most indicators are probabilistic; reversibility is often known only in retrospect (A03).

## 11. Temporal behaviour
Reversibility is time-dependent and usually decays monotonically under continued stress: the stroke thrombolysis window (alteplase up to 4.5 h from onset in selected patients) is a population estimate of when reversibility is lost [S4, high]. Functional recovery of reversible damage can lag stressor removal by days (stunning) [S3, high].

## 12. Clinical reasoning use
Question: if the stressor is removed now, will this tissue come back? It sets urgency (reperfusion, glucose, decompression) and justifies risky restoration only while damage is reversible. Ignoring it wastes the window or pursues restoration of dead tissue. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Alteplase given 3 to 4.5 h after onset of acute ischaemic stroke improved functional outcome versus placebo, an intervention whose benefit depends on residual reversibility [Evidence: RCT] [S4, high].
- In acute myocardial infarction, reperfusion salvages myocardium in proportion to how early it occurs [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Recoverable versus unrecoverable state corruption: a hung process that a restart fixes versus a corrupted disk block that needs restore from backup or replacement [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
For damage fraction D (Damage BCSO:0342), split D = D_rev + D_irr. Under continued stress, D_irr grows as dD_irr/dt = κ(s, t) · D_rev, so the probability that a damaged unit is still reversible after stress duration τ is p_rev(τ) = exp(−∫_0^τ κ dt). On stressor removal, D_rev → 0 with recovery time constant T_r and D_irr remains unless replaced. The quality value is p_rev for the bearer at assessment time [authoring judgment].

## 16. Parameters and ranges
- duration of severe myocardial ischaemia before irreversible damage begins | t_irrev | about 20 to 40 | min | [S2, high]
- latest onset-to-treatment time for alteplase in selected stroke patients | t_window_tPA | 4.5 | h | [S4, high]
- probability that damage is reversible at assessment | p_rev | 0 to 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `reversibility` value attached to every Damage record, with `p_rev`, `time_since_onset` and evidence. RT11 (monitor) recomputes it as time passes and raises urgency as p_rev falls; RT09 (assurance kernel) refuses a high-risk restoration plan when reversibility is recorded irreversible; RT05 (semantic validator) refuses "irreversible" inferred from current function alone. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Damage reversibility in its source basis; it informs P007 ActionAdmissible only indirectly through the benefit side of restoration.

## 19. Executable check
`check_reversibility(r)` refuses a reversibility value without a bearer damage record, refuses "irreversible" whose only evidence is absent current function, and refuses a reversibility value with no time since onset.

## 20. Falsifier
If tissue recorded irreversibly damaged regained its prior structure and function after stressor removal without replacement of components, the record's assessment method was wrong.

## 21. Competency questions
- Is this damage still reversible if the stressor is removed now?
- How fast is reversibility being lost?
- Is poor current function a sign of irreversibility or of stunning?

## 22. Axiom bindings
- A02 State-time binding: reversibility changes with time since onset.
- A03 Observation-state separation: function and imaging are evidence about reversibility, not reversibility.
- A36 Reversibility awareness: whether damage is reversible changes the threshold for risky restoration.
- A56 Regime awareness: passing to irreversible damage is a regime change that does not undo on stressor removal.

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapters on cell injury and the heart; edition and page to confirm.
- S2: Jennings RB and Reimer KA, 1991, The cell biology of acute myocardial ischemia, Annual Review of Medicine 42:225 to 246.
- S3: Braunwald E and Kloner RA, 1982, The stunned myocardium: prolonged, postischemic ventricular dysfunction, Circulation 66(6):1146 to 1149.
- S4: Hacke W, Kaste M, Bluhmki E et al., 2008, Thrombolysis with alteplase 3 to 4.5 hours after acute ischemic stroke (ECASS III), New England Journal of Medicine 359(13):1317 to 1329.

## 24. Known gaps and limitations
Release finding: the definition is binary ("whether"), but reversibility is graded and time-dependent; a probability attribute is used. "Without replacement" makes regenerated tissue count as irreversible damage, which is correct for the cell but odd for a self-renewing organ (liver, epithelium); profiles should state the scale (A53). No relation "repaired by" or "reversed by" exists (also noted in Damage BCSO:0342). Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
